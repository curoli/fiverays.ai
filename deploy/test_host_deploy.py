import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('host_deploy', Path(__file__).with_name('host-deploy.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
REVISION = 'a' * 40


class HostValidation(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.release = self.root / 'release'
        self.release.mkdir()
        self.routes = {}
        for lang in m.LANGUAGES:
            xieqi = f'/{lang}/projects/xieqi.html'
            privacy = f'/{lang}/privacy/offline-apps.html'
            self.routes[f'/{lang}/projects/sanqi.html'] = {'kind': 'redirect', 'to': xieqi}
            for url in (xieqi, privacy):
                self.routes[url] = {'kind': 'page'}
                path = self.release / 'site' / url[1:]
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b'page')
        for url in m.REQUIRED_ASSETS:
            self.routes[url] = {'kind': 'asset'}
            path = self.release / 'site' / url[1:]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'asset')
        (self.release / 'revision.txt').write_text(REVISION + '\n')
        (self.release / 'routes.json').write_text(json.dumps({'schema': 1, 'routes': self.routes}))
        (self.release / 'redirects.caddy').write_text('# Generated from Ryllis routes; do not edit.\n' + ''.join(f'redir "{src}" "{route["to"]}{{orig_?query}}" 301\n' for src, route in sorted(self.routes.items()) if route['kind'] == 'redirect'))

    def test_artifact_roundtrip(self):
        archive = self.root / 'site.tar.gz'
        with tarfile.open(archive, 'w:gz', format=tarfile.USTAR_FORMAT) as f:
            for rel in ('site', 'routes.json', 'redirects.caddy', 'revision.txt'):
                f.add(self.release / rel, arcname=rel)
        stage = self.root / 'stage'
        stage.mkdir()
        m.extract(archive, stage)
        self.assertEqual(m.validate(stage, REVISION), (self.release / 'redirects.caddy').read_bytes())

    def test_invalid_tar_members(self):
        for name, kind in [('site/../../escape', tarfile.REGTYPE), ('/absolute', tarfile.REGTYPE), ('site/link', tarfile.SYMTYPE), ('script.py', tarfile.REGTYPE), ('site/pipe', tarfile.FIFOTYPE), ('site/' + 'a/' * 12 + 'b', tarfile.REGTYPE)]:
            with self.subTest(name=name):
                archive = self.root / 'bad.tar.gz'
                member = tarfile.TarInfo(name)
                member.type = kind
                with tarfile.open(archive, 'w:gz', format=tarfile.USTAR_FORMAT) as f:
                    f.addfile(member)
                stage = self.root / 'bad-stage'
                stage.mkdir(exist_ok=True)
                with self.assertRaises(ValueError):
                    m.extract(archive, stage)
                self.assertFalse((self.root / 'escape').exists())

    def test_unmanifested_file(self):
        (self.release / 'site' / 'extra').write_text('unexpected')
        with self.assertRaises(ValueError):
            m.validate(self.release, REVISION)

    def test_missing_health_asset(self):
        url = m.REQUIRED_ASSETS[-1]
        (self.release / 'site' / url[1:]).unlink()
        del self.routes[url]
        (self.release / 'routes.json').write_text(json.dumps({'schema': 1, 'routes': self.routes}))
        with self.assertRaises(ValueError):
            m.validate(self.release, REVISION)

    def test_active_root_matchers_and_overrides(self):
        routes = [{'match': [{'host': sorted(group)}], 'handle': [{'handler': 'vars', 'root': str(m.LIVE)}, {'handler': 'file_server'}]} for group in m.APPROVED_HOST_GROUPS]
        active = {'https': {'routes': routes}}
        with patch.object(m.subprocess, 'check_output', side_effect=lambda *a, **k: json.dumps(active).encode()):
            m.require_active_roots()
            routes[0]['match'].append({'path': ['/*']})
            with self.assertRaises(ValueError):
                m.require_active_roots()
            routes[0]['match'].pop()
            routes[0]['handle'][1]['root'] = '/other'
            with self.assertRaises(ValueError):
                m.require_active_roots()

    def test_commented_import_fails(self):
        include = self.root / 'redirects.caddy'
        include.write_bytes(b'old')
        caddy = self.root / 'Caddyfile'
        caddy.write_text(f'fiverays.ai {{\n  import {include}\n}}\nother.example {{\n  # import {include}\n}}\n')
        with patch.object(m, 'CADDY', caddy), patch.object(m, 'REDIRECTS', include), patch.object(m, 'run') as command:
            with self.assertRaises(ValueError):
                m.validate_caddy(b'old', hashlib.sha256(caddy.read_bytes()).hexdigest())
            command.assert_not_called()

    def test_wrong_commit(self):
        with self.assertRaises(ValueError):
            m.validate(self.release, 'b' * 40)

    def test_redirect_injection(self):
        with (self.release / 'redirects.caddy').open('a') as f:
            f.write('reverse_proxy localhost:1234\n')
        with self.assertRaises(ValueError):
            m.validate(self.release, REVISION)

    def test_atomic_promotion_and_rollback(self):
        live = self.root / 'live'
        live.mkdir()
        (live / 'previous').write_text('old')
        include = self.root / 'redirects.caddy'
        include.write_bytes(b'old')
        caddy = self.root / 'Caddyfile'
        caddy.write_bytes(b'unchanged config')
        new = (self.release / 'redirects.caddy').read_bytes()
        with patch.object(m, 'LIVE', live), patch.object(m, 'CADDY', caddy), patch.object(m, 'REDIRECTS', include), patch.object(m, 'run') as command:
            def fail(*args, **kw):
                self.assertFalse((live / 'previous').exists())
                self.assertEqual(include.read_bytes(), new)
                raise ValueError('health check fails')
            with self.assertRaises(m.PromotionRolledBack):
                m.promote(self.release, new, caddy.read_bytes(), fail)
            self.assertEqual((live / 'previous').read_text(), 'old')
            self.assertEqual(include.read_bytes(), b'old')
            self.assertEqual(command.call_count, 3)  # validate, reload, rollback reload
            command.reset_mock()
            m.promote(self.release, b'old', caddy.read_bytes(), lambda *a, **k: None)
            self.assertFalse((live / 'previous').exists())
            self.assertEqual((self.release / 'site' / 'previous').read_text(), 'old')
            command.assert_not_called()  # unchanged redirects never reload Caddy
