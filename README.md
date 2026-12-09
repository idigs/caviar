# caviar

A workflow to automatically repack [pixi](https://pixi.prefix.dev) binary releases using Fedora COPR.

## Installing

The RPMs are published in the [`idigs/caviar`](https://copr.fedorainfracloud.org/coprs/idigs/caviar/)
COPR repository. On Fedora, or on an EPEL-enabled RHEL-compatible system:

```bash
sudo dnf copr enable idigs/caviar
sudo dnf install pixi
```

## How it works

1. **Scheduled detection.** A GitHub Actions workflow in this repository
   (`.github/workflows/upstream.yml`) regularly checks
   [prefix-dev/pixi](https://github.com/prefix-dev/pixi/releases) for a new
   release.
2. **Spec bump.** When a new version appears, the workflow updates the
   `Version:` line in `pixi.spec`, commits and pushes the change to `main`,
   and tags that commit with the package version (for example, `0.86.0-1`).
3. **Webhook trigger.** Creating the tag triggers a webhook which notifies
   [COPR](https://copr.fedorainfracloud.org), Fedora's community build
   service (`copr-fe.aws.fedoraproject.org`). The webhook fires only when a
   branch or tag is created, so ordinary pushes to `main` don't start a
   build.
4. **RPM build.** COPR clones this repository, downloads the upstream
   release tarball named in the spec, and builds a new, updated RPM.

<br>

![Pipeline: a new pixi release is found by a scheduled check, pixi.spec is bumped and tagged on main, a GitHub webhook starts a COPR auto-rebuild in idigs/caviar, and COPR builds updated RPMs for Fedora and EPEL](images/pipeline.svg)

<br>

## The spec file

`pixi.spec` doesn't compile pixi. It just repackages the official prebuilt,
statically linked x86_64 binary (`pixi-x86_64-unknown-linux-musl.tar.gz`)
and installs it as `/usr/bin/pixi`. This keeps the package simple and close
to what upstream ships:

- **The binary is upstream's own build**, so the RPM behaves the same as a
  pixi installed any other way.
- **There are no runtime dependencies**, because the binary is statically
  linked, so it installs cleanly on a wide range of systems.
- **The build is a quick check**, not a compile: it just confirms that
  `pixi --version` runs.

The trade-off is that the package is x86_64 only, since that is the build
the spec downloads.

## The CI workflows

`upstream.yml` runs every Sunday at 04:50 UTC. If you want a new release
picked up straight away, you can also start it by hand from the Actions tab.
Each run:

1. Looks up the latest pixi release tag on GitHub (for example, `v0.85.0`).
2. Compares it with the `Version:` in `pixi.spec`.
3. If a new version is found, sets `Version:` to it, resets `Release:` to
   `1%{?dist}`, and commits and pushes the change as `Update pixi to <version>`.
4. Tags that commit `<version>-1` and pushes the tag.

If nothing has changed upstream, the run does nothing. When there is a new
version, the tag triggers the webhook and COPR builds the RPM, so the whole
process runs without anyone stepping in.

### Keeping the schedule alive

GitHub automatically disables scheduled workflows in a public repository
after **60 days without repository activity**. In practice this rarely
matters here: pixi usually releases every one to three weeks, and each
release produces a version-bump commit that resets the 60-day clock.

If upstream goes quiet for more than two months, though, the weekly check
will stop running. To start it again, open the **Actions** tab, select
**Check Upstream Pixi Release**, and click **Enable workflow**. A manual
run from the same page is a good way to catch up on anything missed.

### Packaging changes

When `pixi.spec` changes but the pixi version doesn't, the RPM needs a
higher `Release:` (for example, `0.86.0-1` becomes `0.86.0-2`). Otherwise
dnf treats the rebuilt package as the one already installed. `upstream.yml`
resets `Release:` to 1 whenever it picks up a new pixi version.

Merging a spec change doesn't build anything by itself. When you're ready
to ship it, open the **Actions** tab, select **Bump RPM Repack Release
Number**, and use **Run workflow** on `main`. The workflow raises `Release:`
by one, pushes the commit, and tags it (for example, `0.86.0-2`). The tag
starts the COPR build. You can also use it to rebuild the current pixi
version without changing anything, for example after a change in COPR's
build chroots.
