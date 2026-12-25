# fiverays.ai
The [Ryllis](https://github.com/curoli/ryllis) sources for the new fiverays.ai website.

The [Five Rays AI logo](src/assets/five-rays-ai-logo.svg) is available as a standalone SVG.
Ryllis publishes this file at `/assets/five-rays-ai-logo.svg` for the masthead and favicon.
Build and preview with a Ryllis version that supports the `assets` setting.

## Build and preview Xieqi URLs

Use Ryllis at commit
[`f4a8187`](https://github.com/curoli/ryllis/commit/f4a81876bd996ac2c0fbbd8f4590e2fdff7bb3ed)
or later on `main` for the `redirects` setting and route manifest. From this
repository, with that `ryllis` binary on PATH:

```sh
ryllis --config src/ryllis.toml check
ryllis --config src/ryllis.toml build --output /path/to/new/staged-site
ryllis --config src/ryllis.toml routes > /path/to/staged-routes.json
python3 deploy/redirects-to-caddy.py < /path/to/staged-routes.json > /path/to/staged-redirects.caddy
```

The generated include contains the 14 permanent redirects for the former
localized Sanqi page. Each goes directly to Xieqi in the same language.
The existing unprefixed path is not a legacy page and is not included.
Existing Sanqi asset files remain available. The new screenshots in
`src/assets/xieqi/` are web-size copies of the Xieqi iPhone simulator captures.

For production, retain the current site and Caddy config as rollback copies.
Import the generated file **inside the existing fiverays.ai site block**,
before any catch-all serving or rewriting rules if they are wrapped in a
`route` block. Validate the complete Caddy configuration before reloading.
Make the new paths available before enabling the redirects; after the reload,
check that every old URL returns one 301 with the same-language destination,
and that each destination returns 200. Neither the builder nor the converter
modifies a running server.

## Localized news and community pages

Store news articles at `src/<language>/news/YYYY/MM/DD-slug.md` with a
localized level-one headline. Add the headline to the localized `headlines`
maps on the homepage and news index; dates and weekdays are computed from the
path and the newest article appears first automatically. When adding a community
page, use matching paths in all 14 language directories. The build verifies the
news headlines, dates and links as well as the localized Xieqi beta entry points.

## Automated build and dry run

GitHub Actions runs **Website build and dry run** for pull requests, pushes to
`main`, or a manual dispatch. The workflow downloads the published Ryllis 0.1.0
Linux x86_64 release, verifies its pinned SHA-256, builds in an isolated output
folder, validates the manifest against generated files and the 14 real localized
Xieqi and privacy pages, and retains the output and exact source revision as a
short-lived artifact. It has read-only repository permissions and no AWS access.
It does not publish or reload Caddy. A separate restricted production workflow
and EC2 configuration will be required for deployment.

To run the same checks locally from a clean committed tree with the verified binary:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s deploy -p 'test_*.py'
bash deploy/build-release.sh /absolute/path/to/ryllis /absolute/path/to/new-output-directory
```

## Manually triggered deployment to EC2

Production is a separate `website-deploy.yml` workflow. Use **Run workflow**
with branch `main`, the exact reviewed main commit SHA, and `verify` (default)
first. No automatic production deploy on pushes or pull requests. `deploy`
promotes a verified archive only after the explicit manual dispatch. The
build job has no AWS permissions; a separate main-only protected `production`
job verifies the archive SHA-256, assumes a short-lived AWS role via OIDC and
transfers the artifact. The production environment needs `DEPLOY_BUCKET`,
`DEPLOY_INSTANCE`, `DEPLOY_DOCUMENT=FiveRaysWebsiteDeploy`, and
`DEPLOY_ROLE_ARN` variables. Do not put long-lived keys or AWS account secrets
in the repository.

One-time administrator setup (performed outside the workflow):

- Private S3 Standard bucket in `eu-central-1`, block all public access,
  server-side AES256 encryption, bucket-owner-enforced ownership, HTTPS only,
  one-day expiry of build and report objects. No other data in this bucket.
- GitHub OIDC provider with `sts.amazonaws.com` audience and **exact** immutable
  repository/environment/workflow/ref/event subject from GitHub's OIDC customization API (`repo`, `context`, `workflow_ref`, `ref`, `event_name`). Only `.github/workflows/website-deploy.yml@refs/heads/main` from a manual `workflow_dispatch` may assume this role. Restrict the environment to the exact `main` branch, no tags. The operator manually dispatches the reviewed PR's merged commit, rather than automatically deploying every push.
  The GitHub role may only PutObject in `builds/`, GetObject in `reports/`, and
  SendCommand with the exact custom SSM document and exact EC2 instance ARNs.
  The instance profile gets GetObject in `builds/` and PutObject in `reports/`
  only. Receipts contain only run ID, source revision, digest, mode and success
  or failure. No broad SSM log-read, shell or IAM administrative permission.
- Install Python 3.11+ and distribution `python3-boto3` on the existing host.
  Install `deploy/host-deploy.py` and `deploy/check-live.py` (as `check_live.py`)
  root-owned and non-writable by ordinary users under
  `/usr/local/lib/fiverays-deploy/`. Create root-only `/var/lib/fiverays-deploy/`
  and `/etc/fiverays-deploy.json` containing `bucket` and the exact instance
  STS assumed-role session ARN prefix (`arn:aws:sts::<account>:assumed-role/<role-name>/`, including the trailing slash; key `instance_role_arn_prefix`), plus `caddyfile_sha256`, the administrator-verified SHA-256 of the current Caddyfile. Install `deploy/ssm-document.json`
  as a private **Command** document named `FiveRaysWebsiteDeploy`, version 1.
  The document passes strictly validated parameters via SSM environment-variable
  interpolation and invokes only the installed fixed entrypoint. Never update
  those host-owned files automatically from a website commit. Review changes
  to the deployment machinery separately before an administrator installs them.
- Host layout assumes `/var/www/fiverays` is the Caddy static root and the
  root-owned `/etc/caddy/fiverays-xieqi-redirects.caddy` has two imports in
  `/etc/caddy/Caddyfile`. The fixed helper verifies the exact approved host groups and both active Caddy document roots through the local read-only admin API. A changed Caddyfile fingerprint or mismatched layout aborts until an administrator reviews it.

On the host, archive size, SHA-256, exact revision, USTAR entries, manifest
coverage and independently rendered literal redirects are validated. No archive
scripts are executed and no credentials are put in the website tree. `verify`
validates the candidate and complete Caddy configuration without changing the
live root or redirect include. `deploy` serializes access with a lock, exchanges
static directories atomically on the same filesystem, reloads Caddy only if
the redirect include changes, and checks exact HTTPS responses from the local
server. On a failed promotion it restores the prior directory and include.
The last job's previous site and include are retained under the root-only
`/var/www/.fiverays-deploy-backups/<run-id>-<attempt>/` directory; an administrator
can inspect and restore them under the same lock if necessary. The host keeps two previous generated backups; an unfinished stage blocks further deployments until an administrator inspects it. An internal deadline reserves time for rollback before SSM terminates the command. A separate no-AWS-permission GitHub job checks all
14 public Xieqi/privacy pages, redirects (including queries), and representative
assets. If that external check fails, investigate before attempting another
deployment. The success receipt is not a substitute for the public check.
