# caviar

RPM builds of [pixi](https://pixi.prefix.dev) that follow upstream
releases automatically.

## Why this exists

pixi is a fast, cross-platform package and environment manager built on
the conda ecosystem. Upstream distributes it as a standalone binary, usually
installed with a `curl | bash` script into your home directory. That works
well on a personal machine. On Fedora, RHEL and similar systems, though,
many people want software to come through the system package manager, so
it can be installed with `dnf`, upgraded alongside everything else, and
managed the same way on every machine.

The difficulty is keeping up. pixi releases often, and a hand-maintained
RPM soon falls behind. This project removes the manual step: a small amount
of automation notices each new pixi release and gets a matching RPM built,
with nobody needing to remember to do it.

## Installing

The RPMs are published in the [`idigs/caviar`](https://copr.fedorainfracloud.org/coprs/idigs/caviar/)
COPR repository. On Fedora, or on an EPEL-enabled RHEL-compatible system:

```bash
sudo dnf copr enable idigs/caviar
sudo dnf install pixi
```

From then on, new pixi releases arrive with your usual `sudo dnf upgrade`.

## How it works

The flow runs end to end without anyone stepping in. Each stage hands off to
the next:

1. **Scheduled detection.** A GitHub Actions workflow in this repository
   (`.github/workflows/update-pixi.yml`) regularly checks
   [prefix-dev/pixi](https://github.com/prefix-dev/pixi/releases) for a new
   release.
2. **Spec bump.** When a new version appears, the workflow updates the
   `Version:` line in `pixi.spec`, then commits and pushes the change to
   `main`.
3. **Webhook trigger.** That push fires this repository's GitHub webhook,
   which notifies [COPR](https://copr.fedorainfracloud.org), Fedora's
   community build service (`copr-fe.aws.fedoraproject.org`).
4. **RPM build.** Auto-rebuild is turned on for the `pixi` package in the
   `idigs/caviar` COPR project. COPR clones this repository, downloads the
   upstream release tarball named in the spec, and builds the updated RPM
   for each of the project's configured Fedora and EPEL chroots.

```mermaid
flowchart LR
    A[New pixi release<br/>prefix-dev/pixi] -->|scheduled check| B[pixi.spec bumped<br/>and pushed to main]
    B -->|GitHub webhook| C[COPR auto-rebuild<br/>idigs/caviar]
    C --> D[Updated RPMs for<br/>Fedora and EPEL]
```

As a result, every pixi release gets a matching RPM within a reasonable
timeframe, and the history of this repository shows exactly when each
version was picked up.

## The spec file

`pixi.spec` doesn't compile pixi. It repackages the official prebuilt,
statically linked x86_64 binary from the pixi release page
(`pixi-x86_64-unknown-linux-musl.tar.gz`) and installs it as
`/usr/bin/pixi`. This keeps the package simple and close to what upstream
ships:

- **The binary is upstream's own build**, so the RPM behaves the same as a
  pixi installed any other way.
- **There are no runtime dependencies**, because the binary is statically
  linked, so it installs cleanly on a wide range of systems.
- **The build is a quick check**, not a compile: it just confirms that
  `pixi --version` runs.

The trade-off is that the package is x86_64 only, since that is the build
the spec downloads.

## The CI workflow

`update-pixi.yml` runs every Sunday at 04:50 UTC. If you want a new release
picked up straight away, you can also start it by hand from the Actions tab.
Each run:

1. Looks up the latest pixi release tag on GitHub (for example, `v0.85.0`).
2. Compares it with the `Version:` in `pixi.spec`.
3. If a new version is found, sets `Version:` to it, resets `Release:` to
   `1%{?dist}`, and commits and pushes the change as `Update pixi to <version>`.

If nothing has changed upstream, the run does nothing. When there is a new
version, the push triggers the webhook and COPR builds the RPM, so the
whole process runs without anyone stepping in.

### Keeping the schedule alive

GitHub automatically disables scheduled workflows in a public repository
after **60 days without repository activity**. In practice this rarely
matters here: pixi usually releases every one to three weeks, and each
release produces a version-bump commit that resets the 60-day clock.

If upstream goes quiet for more than two months, though, the weekly check
will stop running. To start it again, open the **Actions** tab, select
**Check Upstream Pixi Release**, and click **Enable workflow**. A manual
run from the same page is a good way to catch up on anything missed.
