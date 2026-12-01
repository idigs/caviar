# caviar

Automated RPM builds of [pixi](https://pixi.prefix.dev), the conda-ecosystem
package and environment manager from prefix.dev.

This repository holds an RPM spec file and a GitHub Actions workflow. Each
week the workflow checks for a new [pixi release](https://github.com/prefix-dev/pixi/releases).
When it finds one, it updates the spec and pushes it, and a webhook tells
[COPR](https://copr.fedorainfracloud.org) to build a new RPM. As a result,
every pixi release gets a matching RPM within about a week.

## How it works

```mermaid
flowchart LR
    A[prefix-dev/pixi<br/>new release] -->|weekly check| B[update-pixi.yml<br/>bumps pixi.spec]
    B -->|git push| C[idigs/caviar]
    C -->|webhook| D[COPR build]
    D --> E[pixi RPM in<br/>COPR repository]
```

## Installing pixi from COPR

```bash
sudo dnf copr enable <copr-owner>/<copr-project>
sudo dnf install pixi
```

Later pixi releases arrive with a normal `sudo dnf upgrade`.

## What's in this repository

| Path | Purpose |
| --- | --- |
| `pixi.spec` | RPM spec that repackages the upstream prebuilt pixi binary |
| `.github/workflows/update-pixi.yml` | Weekly job that bumps `pixi.spec` to the latest upstream release |

## The package

`pixi.spec` does not compile pixi from source. It downloads the official
statically linked musl build published on the
[pixi releases page](https://github.com/prefix-dev/pixi/releases):

```
https://github.com/prefix-dev/pixi/releases/download/v<version>/pixi-x86_64-unknown-linux-musl.tar.gz
```

and installs the single `pixi` executable to `%{_bindir}/pixi`
(normally `/usr/bin/pixi`).

Some details:

- **x86_64 only** (`ExclusiveArch: x86_64`). Other architectures would need
  their own source tarballs.
- **No runtime dependencies.** The binary is statically linked, so automatic
  dependency generation is turned off (`AutoReqProv: no`), and so are debuginfo
  packages (`debug_package %{nil}`).
- **Smoke test.** The `%check` section runs `pixi --version` on the installed
  binary.
- **License.** pixi is BSD-3-Clause.

## Building the RPM locally

You need a Fedora, RHEL, or compatible system with `rpm-build` and
`rpmdevtools` installed, plus network access to download the source tarball.

```bash
sudo dnf install -y rpm-build rpmdevtools
rpmdev-setuptree

# Download Source0 into ~/rpmbuild/SOURCES
spectool -g -R pixi.spec

# Build binary and source RPMs
rpmbuild -ba pixi.spec
```

The results end up in `~/rpmbuild/RPMS/x86_64/` and `~/rpmbuild/SRPMS/`.
To install:

```bash
sudo dnf install ~/rpmbuild/RPMS/x86_64/pixi-*.rpm
pixi --version
```

To build in a clean chroot with [mock](https://rpm-software-management.github.io/mock/):

```bash
spectool -g pixi.spec
rpmbuild -bs --define "_sourcedir $PWD" --define "_srcrpmdir $PWD" pixi.spec
mock --enable-network -r fedora-rawhide-x86_64 pixi-*.src.rpm
```

## Automatic version updates

The workflow `.github/workflows/update-pixi.yml` ("Check Upstream Pixi
Release") runs **every Sunday at 04:50 UTC**. You can also start it by hand
from the Actions tab (`workflow_dispatch`).

Each run:

1. Asks the GitHub API for the latest release of `prefix-dev/pixi` and
   strips the leading `v` from the tag (for example, `v0.85.0` becomes `0.85.0`).
2. Reads the current `Version:` from `pixi.spec`.
3. If the versions differ, rewrites `Version:`, resets `Release:` to
   `1%{?dist}`, and commits and pushes `Update pixi to <version>` straight to
   the default branch as `github-actions[bot]`.

The workflow needs `contents: write` permission and uses the built-in
`GITHUB_TOKEN`; no extra secrets are required. Two debug steps that list
upstream releases and tags are kept in the file but disabled with `if: false`.

The workflow does not build the RPM itself. The push triggers the COPR
webhook, and COPR does the build.

Because the workflow runs once a week, a new pixi release can take up to
seven days to reach the RPM. To pick it up sooner, run the workflow by hand.

## COPR setup

COPR builds the package from this repository's spec file (SCM source type),
and a GitHub webhook starts a build on every push:

1. In the COPR project, go to **Settings → Integrations** and copy the
   GitHub webhook URL.
2. In this repository, go to **Settings → Webhooks → Add webhook** and paste
   that URL. Set the content type to `application/json` and send *push*
   events only.
3. In the COPR package settings, set the source to this repository's Git
   clone URL and the spec file to `pixi.spec`. Enable network access during
   the build (`Source0` is downloaded from GitHub) and enable
   **Auto-rebuild**.

Choose x86_64 chroots only, because the spec is `ExclusiveArch: x86_64`.

### Troubleshooting

- **No build after a version bump:** look at the delivery log under
  **Settings → Webhooks** in this repository, and check that Auto-rebuild is
  still on in COPR.
- **Build fails in `%prep`:** upstream may have renamed or dropped the
  `pixi-x86_64-unknown-linux-musl.tar.gz` asset for that release.
- **Workflow push rejected:** branch protection on the default branch will
  block `github-actions[bot]`. Allow the bot to push, or switch the workflow
  to opening a pull request.

## Updating by hand

To move to a particular pixi version without waiting for the workflow:

1. Change `Version:` in `pixi.spec` to the release number, without the `v`.
2. Set `Release:` back to `1%{?dist}`.
3. Check that the release ships `pixi-x86_64-unknown-linux-musl.tar.gz`,
   then build locally as described above.

If you change the packaging but not the pixi version, increment `Release:`
(for example, `1%{?dist}` becomes `2%{?dist}`) so the new RPM upgrades
cleanly over the old one.
