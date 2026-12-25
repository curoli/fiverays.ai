#!/usr/bin/env python3
"""Host-owned, fixed SSM entry point. Never execute repository or archive code."""
import ctypes
import fcntl
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import signal
import stat
import subprocess
import sys
import tarfile
import tempfile
from urllib.parse import unquote
from urllib.request import Request, urlopen

# These paths and the installed helper are administered separately from GitHub.
LIVE = Path('/var/www/fiverays')
BACKUPS = Path('/var/www/.fiverays-deploy-backups')
CADDY = Path('/etc/caddy/Caddyfile')
REDIRECTS = Path('/etc/caddy/fiverays-xieqi-redirects.caddy')
CONFIG = Path('/etc/fiverays-deploy.json')
STATE = Path('/var/lib/fiverays-deploy')
REGION = 'eu-central-1'
MAX_ARCHIVE = 64 * 1024 * 1024
MAX_TOTAL = 256 * 1024 * 1024
MAX_FILES = 10000
MAX_DIRS = 2000
MAX_PATH_DEPTH = 10
APPROVED_HOST_GROUPS = {frozenset(("fiverays.ai", "www.fiverays.ai", "fiverays-ai.com", "www.fiverays-ai.com", "fiverays-ai.org", "www.fiverays-ai.org")), frozenset(("fiverays-ai.de", "www.fiverays-ai.de"))}
MAX_MANIFEST = 2 * 1024 * 1024
MAX_REDIRECTS = 200
MAX_REDIRECT_BYTES = 65536
MAX_CADDY_CONFIG = 1024 * 1024
KEEP_BACKUPS = 2
MIN_FREE = 1024 * 1024 * 1024
LANGUAGES = 'ar bn de en es fr hi id ja pt ru tr ur zh'.split()
REQUIRED = {'routes.json', 'redirects.caddy', 'revision.txt'}
REQUIRED_ASSETS = ('/assets/five-rays-ai-logo.svg', '/assets/sanqi/app-icon.svg', '/assets/xieqi/en/02-example-move.jpg')
PATH = re.compile(r'/(?:[A-Za-z0-9._~/-]|%[0-9A-F]{2})*')


def run(args, **kw):
    return subprocess.run(args, check=True, timeout=20, **kw)


def sha256(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def safe_url(value):
    return isinstance(value, str) and PATH.fullmatch(value) and '//' not in value and not any(p in ('.', '..') for p in unquote(value).split('/')) and not any(ord(c) < 32 or c == '\\' for c in unquote(value)) and not any(c in value.upper() for c in ('%2F', '%5C', '%00'))


def extract(archive, target):
    seen, total, dirs = set(), 0, set()
    def make_dirs(parts):
        for depth in range(1, len(parts) + 1):
            rel = tuple(parts[:depth])
            if rel not in dirs:
                if len(dirs) >= MAX_DIRS:
                    raise ValueError('too many archive directories')
                target.joinpath(*rel).mkdir(exist_ok=True, mode=0o755)
                dirs.add(rel)
    # Read USTAR headers directly. Reject PAX/GNU extension records before
    # tarfile can expand attacker-controlled metadata; bound every read.
    with gzip.open(archive, 'rb') as stream:
        while True:
            header = stream.read(512)
            if header == bytes(512):
                tail = stream.read(10241)
                if len(tail) < 512 or len(tail) > 10240 or any(tail):
                    raise ValueError('invalid archive terminator')
                break
            if len(header) != 512:
                raise ValueError('truncated archive header')
            member = tarfile.TarInfo.frombuf(header, 'utf-8', 'strict')
            raw = member.name
            p = PurePosixPath(raw)
            if raw != str(p) or p.is_absolute() or any(x in ('.', '..') for x in p.parts) or '\\' in raw or any(ord(c) < 32 for c in raw):
                raise ValueError('unsafe archive path')
            if not p.parts or len(p.parts) > MAX_PATH_DEPTH or len(raw.encode('utf-8')) > 512 or (p.parts[0] != 'site' and raw not in REQUIRED):
                raise ValueError('unexpected archive member')
            if raw in seen or len(seen) >= MAX_FILES:
                raise ValueError('duplicate or excessive archive members')
            seen.add(raw)
            dst = target.joinpath(*p.parts)
            if member.type == tarfile.DIRTYPE and p.parts[0] == 'site' and member.size == 0:
                make_dirs(p.parts)
                continue
            if member.type not in (tarfile.REGTYPE, tarfile.AREGTYPE) or raw == 'site' or member.size < 0:
                raise ValueError('non-regular archive member')
            total += member.size
            if total > MAX_TOTAL or member.size > (MAX_MANIFEST if raw in REQUIRED else MAX_ARCHIVE):
                raise ValueError('archive expansion exceeds limit')
            make_dirs(p.parts[:-1])
            with dst.open('xb') as out:
                remaining = member.size
                while remaining:
                    chunk = stream.read(min(remaining, 1024 * 1024))
                    if not chunk:
                        raise ValueError('truncated archive member')
                    out.write(chunk)
                    remaining -= len(chunk)
            padding = (-member.size) % 512
            if stream.read(padding) != bytes(padding):
                raise ValueError('invalid archive padding')
            dst.chmod(0o644)
    if not REQUIRED.issubset(seen) or not (target / 'site').is_dir():
        raise ValueError('incomplete archive')
    # The stage parent is private; the promoted tree must be readable by Caddy.
    for path in (target / 'site', *(p for p in (target / 'site').rglob('*') if p.is_dir())):
        path.chmod(0o755)


def validate(target, revision):
    if (target / 'revision.txt').stat().st_size != 41 or (target / 'revision.txt').read_text(encoding='ascii') != revision + '\n':
        raise ValueError('revision mismatch')
    if (target / 'routes.json').stat().st_size > MAX_MANIFEST or (target / 'redirects.caddy').stat().st_size > MAX_MANIFEST or (target / 'revision.txt').stat().st_size != 41:
        raise ValueError('metadata size limit')
    manifest = json.loads((target / 'routes.json').read_text())
    if manifest.get('schema') != 1 or not isinstance(manifest.get('routes'), dict):
        raise ValueError('bad route manifest')
    routes = manifest['routes']
    if len(routes) > MAX_FILES or sum(isinstance(r, dict) and r.get('kind') == 'redirect' for r in routes.values()) > MAX_REDIRECTS:
        raise ValueError('route count limit')
    site = target / 'site'
    expected = set()
    redirect_lines = ['# Generated from Ryllis routes; do not edit.']
    for url, route in sorted(routes.items()):
        if not safe_url(url) or not isinstance(route, dict):
            raise ValueError('unsafe route')
        if route.get('kind') == 'redirect':
            to = route.get('to')
            if not safe_url(to) or routes.get(to, {}).get('kind') != 'page':
                raise ValueError('unsafe redirect')
            redirect_lines.append(f'redir "{url}" "{to}{{orig_?query}}" 301')
        elif route.get('kind') in ('page', 'asset'):
            decoded = unquote(url)
            rel = decoded[1:] + ('index.html' if decoded.endswith('/') else '')
            if not rel or rel in expected:
                raise ValueError('duplicate or empty file route')
            expected.add(rel)
            p = site / rel
            if not p.is_file() or p.stat().st_size == 0:
                raise ValueError('missing or empty generated file')
        else:
            raise ValueError('unsupported route kind')
    actual = {p.relative_to(site).as_posix() for p in site.rglob('*') if p.is_file()}
    if actual != expected:
        raise ValueError('unmanifested static files')
    for lang in LANGUAGES:
        prefix = f'/{lang}'
        new = prefix + '/projects/xieqi.html'
        if routes.get(new, {}).get('kind') != 'page' or routes.get(prefix + '/privacy/offline-apps.html', {}).get('kind') != 'page' or routes.get(prefix + '/projects/sanqi.html') != {'kind': 'redirect', 'to': new}:
            raise ValueError('missing localized page or redirect')
    for asset in REQUIRED_ASSETS:
        if routes.get(asset, {}).get('kind') != 'asset':
            raise ValueError(f'missing required health-check asset: {asset}')
    redirects = ('\n'.join(redirect_lines) + '\n').encode()
    if len(redirects) > MAX_REDIRECT_BYTES or (target / 'redirects.caddy').read_bytes() != redirects:
        raise ValueError('redirect include does not match independently rendered safe rules')
    return redirects


def exchange(a, b):
    # Atomic directory exchange on the same filesystem; no missing live root window.
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.renameat2(-100, os.fsencode(a), -100, os.fsencode(b), 2) != 0:
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err))


def atomic_write(path, data):
    fd, tmp_name = tempfile.mkstemp(prefix='.fiverays-', dir=path.parent)
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, 'wb') as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        tmp.chmod(0o644)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def require_active_roots():
    url = 'http://127.0.0.1:2019/config/apps/http/servers'
    data = subprocess.check_output(['/usr/bin/curl', '--fail', '--silent', '--show-error', '--noproxy', '*', '--max-time', '3', url], timeout=4)
    if len(data) > MAX_CADDY_CONFIG:
        raise ValueError('unexpectedly large Caddy configuration')
    servers = json.loads(data)
    def handlers(value):
        if isinstance(value, dict):
            if value.get('handler') in ('vars', 'file_server'):
                yield value
            for child in value.values():
                yield from handlers(child)
        elif isinstance(value, list):
            for child in value:
                yield from handlers(child)
    groups = []
    for server in servers.values():
        for route in server.get('routes', []):
            relevant = list(handlers(route))
            vars_roots = [h['root'] for h in relevant if h['handler'] == 'vars' and 'root' in h]
            file_servers = [h for h in relevant if h['handler'] == 'file_server']
            matchers = route.get('match', [])
            if vars_roots or file_servers:
                if not matchers or any(not m.get('host') for m in matchers):
                    raise ValueError('unscoped live document root')
            for matcher in matchers:
                if not matcher.get('host'):
                    continue
                group = frozenset(matcher['host'])
                if group not in APPROVED_HOST_GROUPS or vars_roots != [str(LIVE)] or not file_servers or any(h.get('root', '{http.vars.root}') not in (str(LIVE), '{http.vars.root}') for h in file_servers):
                    raise ValueError('conflicting live Caddy host or root')
                groups.append(group)
    if len(groups) != 2 or set(groups) != APPROVED_HOST_GROUPS:
        raise ValueError('live Caddy document roots do not match approved hosts and path')


def validate_caddy(redirects, approved_sha):
    original = CADDY.read_bytes()
    if hashlib.sha256(original).hexdigest() != approved_sha:
        raise ValueError('Caddyfile changed since administrator approval')
    # The administrator-approved config has exactly these active site-scoped imports
    # and roots. Refuse changed layouts instead of interpreting arbitrary Caddyfile syntax.
    pattern = re.compile(rb'^\s+import[ \t]+' + re.escape(os.fsencode(REDIRECTS)) + rb'[ \t]*(?:#.*)?$')
    site = None
    scopes = []
    root_scopes = []
    for line in original.splitlines():
        if line.startswith(b'#') or not line.strip():
            continue
        if not line.startswith((b' ', b'\t')) and line.rstrip().endswith(b'{'):
            site = frozenset(s.strip() for s in line.decode().rstrip().removesuffix('{').split(','))
        if line.strip() == b'}' and not line.startswith((b' ', b'\t')):
            site = None
        if pattern.fullmatch(line):
            scopes.append(site)
        if line.split() == [b'root', b'*', os.fsencode(LIVE)]:
            root_scopes.append(site)
    if len(scopes) != 2 or set(scopes) != APPROVED_HOST_GROUPS or len(root_scopes) != 2 or set(root_scopes) != APPROVED_HOST_GROUPS:
        raise ValueError('unexpected Caddy import or root layout; administrator review required')
    require_active_roots()
    if redirects == REDIRECTS.read_bytes():
        run(['/usr/bin/caddy', 'validate', '--config', str(CADDY), '--adapter', 'caddyfile'])
        return original
    # Keep candidate Caddyfile in the original directory so relative imports resolve identically.
    with tempfile.NamedTemporaryFile(prefix='.fiverays-candidate-redirects-', dir=CADDY.parent) as inc, tempfile.NamedTemporaryFile(prefix='.fiverays-candidate-config-', dir=CADDY.parent) as cfg:
        inc.write(redirects)
        inc.flush()
        cfg.write(original.replace(os.fsencode(REDIRECTS), os.fsencode(inc.name)))
        cfg.flush()
        adapted = json.loads(subprocess.check_output(['/usr/bin/caddy', 'adapt', '--config', cfg.name, '--adapter', 'caddyfile'], timeout=20))
        if len(json.dumps(adapted['apps']['http']['servers']).encode()) > MAX_CADDY_CONFIG:
            raise ValueError('candidate Caddy configuration exceeds active size budget')
        run(['/usr/bin/caddy', 'validate', '--config', cfg.name, '--adapter', 'caddyfile'])
    return original


class PromotionRolledBack(RuntimeError):
    pass


def current_main(revision):
    url = 'https://api.github.com/repos/curoli/fiverays.ai/git/ref/heads/main'
    with urlopen(Request(url, headers={'User-Agent': 'FiveRaysWebsiteDeploy', 'Accept': 'application/vnd.github+json'}), timeout=8) as response:
        if response.geturl() != url or response.status != 200:
            raise ValueError('unexpected GitHub revision response')
        data = response.read(8193)
    if len(data) > 8192 or json.loads(data)['object']['sha'] != revision:
        raise ValueError('main advanced; refusing stale deployment')


def prune_backups(keep=KEEP_BACKUPS):
    good = []
    for path in BACKUPS.iterdir():
        if not re.fullmatch('[0-9]{1,20}-[0-9]{1,6}', path.name) or path.is_symlink() or not path.is_dir() or path.stat().st_uid != 0:
            raise ValueError('unrecognized backup directory; administrator review required')
        if not (path / 'backup-ok').is_file():
            raise ValueError('unfinished deployment stage: administrator review required')
        good.append(path)
    good.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    for old in good[keep:]:
        shutil.rmtree(old)


def promote(target, redirects, original, health):
    if CADDY.read_bytes() != original:
        raise ValueError('Caddy configuration changed during validation')
    candidate = target / 'site'
    previous = REDIRECTS.read_bytes()
    (target / 'previous-redirects.caddy').write_bytes(previous)
    swapped = False
    changed = False
    try:
        signals = {signal.SIGALRM, signal.SIGTERM, signal.SIGHUP}
        oldmask = signal.pthread_sigmask(signal.SIG_BLOCK, signals)
        try:
            exchange(candidate, LIVE)
            swapped = True
        finally:
            signal.pthread_sigmask(signal.SIG_SETMASK, oldmask)
        if previous != redirects:
            changed = True
            atomic_write(REDIRECTS, redirects)
            run(['/usr/bin/caddy', 'validate', '--config', str(CADDY), '--adapter', 'caddyfile'])
            run(['/usr/bin/systemctl', 'reload', 'caddy'])
        health(LIVE, loopback=True)
        # The commit boundary belongs inside the rollback handler.
        signal.alarm(0)
        (target / 'backup-ok').touch()
    except BaseException as exc:
        # Stop the internal timer to reserve the rest of the SSM window for rollback.
        signal.alarm(0)
        # Preserve rollback files even if rollback itself fails.
        try:
            if swapped:
                exchange(candidate, LIVE)
        finally:
            if changed:
                atomic_write(REDIRECTS, previous)
                run(['/usr/bin/systemctl', 'reload', 'caddy'])
        raise PromotionRolledBack(str(exc)) from exc


def main():
    def interrupted(signum, frame):
        raise RuntimeError(f'deployment interrupted by signal {signum}')
    signal.signal(signal.SIGTERM, interrupted)
    signal.signal(signal.SIGHUP, interrupted)
    signal.signal(signal.SIGALRM, interrupted)
    signal.alarm(200)
    os.umask(0o077)
    if os.geteuid() != 0:
        raise RuntimeError('host deployment must run as root')
    revision = os.environ.get('SSM_Revision', '')
    digest = os.environ.get('SSM_Digest', '')
    mode = os.environ.get('SSM_Mode', '')
    job = os.environ.get('SSM_Job', '')
    if not re.fullmatch('[a-f0-9]{40}', revision) or not re.fullmatch('[a-f0-9]{64}', digest) or mode not in ('verify', 'deploy') or not re.fullmatch('[0-9]{1,20}-[0-9]{1,6}', job):
        raise ValueError('invalid fixed document parameters')
    config = json.loads(CONFIG.read_text())
    bucket = config['bucket']
    if not re.fullmatch('[a-z0-9][a-z0-9-]{2,62}', bucket):
        raise ValueError('bad installed configuration')
    import boto3
    from botocore.config import Config
    # Use the instance profile; do not inherit an interactive user's credentials.
    for key in ('AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'AWS_SESSION_TOKEN', 'AWS_PROFILE', 'AWS_DEFAULT_PROFILE', 'AWS_WEB_IDENTITY_TOKEN_FILE', 'AWS_ROLE_ARN', 'AWS_CONTAINER_CREDENTIALS_RELATIVE_URI', 'AWS_CONTAINER_CREDENTIALS_FULL_URI', 'AWS_ENDPOINT_URL', 'AWS_ENDPOINT_URL_S3', 'AWS_ENDPOINT_URL_STS'):
        os.environ.pop(key, None)
    os.environ['AWS_CONFIG_FILE'] = '/dev/null'
    os.environ['AWS_SHARED_CREDENTIALS_FILE'] = '/dev/null'
    session = boto3.Session(region_name=REGION)
    client_config = Config(connect_timeout=5, read_timeout=20, retries={'max_attempts': 3})
    sts = session.client('sts', config=client_config)
    if not sts.get_caller_identity()['Arn'].startswith(config['instance_role_arn_prefix']):
        raise ValueError('unexpected AWS caller identity')
    s3 = session.client('s3', config=client_config)
    key = f'builds/{revision}/{digest}.tar.gz'
    # The caller cannot select a bucket, output location, executable, or filesystem path.
    receipt = {'revision': revision, 'digest': digest, 'mode': mode, 'job': job, 'status': 'failed'}
    try:
        if STATE.is_symlink() or STATE.stat().st_uid != 0 or stat.S_IMODE(STATE.stat().st_mode) != 0o700:
            raise ValueError('unsafe deployment state directory')
        with (STATE / 'deploy.lock').open('w') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            if LIVE.is_symlink() or not LIVE.is_dir() or REDIRECTS.is_symlink() or not REDIRECTS.is_file():
                raise ValueError('unexpected live path layout')
            BACKUPS.mkdir(mode=0o700, exist_ok=True)
            if BACKUPS.is_symlink() or BACKUPS.stat().st_uid != 0 or stat.S_IMODE(BACKUPS.stat().st_mode) != 0o700:
                raise ValueError('unsafe backup root')
            prune_backups()
            if shutil.disk_usage(BACKUPS).free < MIN_FREE + MAX_TOTAL + MAX_ARCHIVE:
                raise ValueError('inadequate free disk space')
            stage = BACKUPS / job
            stage.mkdir(mode=0o700)
            keep = False
            try:
                archive = stage / 'website.tar.gz'
                meta = s3.head_object(Bucket=bucket, Key=key)
                if not 0 < meta['ContentLength'] <= MAX_ARCHIVE:
                    raise ValueError('archive size limit')
                response = s3.get_object(Bucket=bucket, Key=key, IfMatch=meta['ETag'])
                count = 0
                body = response['Body']
                try:
                    with archive.open('xb') as out:
                        for chunk in body.iter_chunks(1024 * 1024):
                            count += len(chunk)
                            if count > MAX_ARCHIVE:
                                raise ValueError('download exceeds archive size limit')
                            out.write(chunk)
                finally:
                    body.close()
                if count != meta['ContentLength']:
                    raise ValueError('download size mismatch')
                if sha256(archive) != digest:
                    raise ValueError('archive checksum mismatch')
                extract(archive, stage)
                archive.unlink()
                redirects = validate(stage, revision)
                original = validate_caddy(redirects, config['caddyfile_sha256'])
                if mode == 'deploy':
                    # Preserve both previous website and redirect include for administrator rollback.
                    current_main(revision)
                    keep = True
                    sys.path.insert(0, '/usr/local/lib/fiverays-deploy')
                    from check_live import check
                    try:
                        promote(stage, redirects, original, check)
                    except PromotionRolledBack:
                        keep = False
                        raise
                    # Deployment already passed health checks. If pruning fails,
                    # leave backups intact and refuse new runs until it succeeds.
                    try:
                        prune_backups()
                    except OSError as cleanup_error:
                        print(f'Backup pruning needs administrator attention: {cleanup_error}', file=sys.stderr)
            finally:
                if not keep:
                    shutil.rmtree(stage)
            receipt['status'] = 'success'
            print(f'{mode} complete for {revision}')
    except Exception as exc:
        receipt['status'] = 'failed'
        # Details stay in the administrator's SSM log, not the public Actions log.
        print(f'Deploy failed: {exc}', file=sys.stderr)
    finally:
        signal.alarm(0)
        s3.put_object(Bucket=bucket, Key=f'reports/{job}.json', Body=(json.dumps(receipt) + '\n').encode(), ServerSideEncryption='AES256', ContentType='application/json')
    return 0 if receipt['status'] == 'success' else 1


if __name__ == '__main__':
    sys.exit(main())
