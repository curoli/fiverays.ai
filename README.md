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
