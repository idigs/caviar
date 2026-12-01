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

## How it works

The project has three parts, and each one hands off to the next:

1. **A spec file** (`pixi.spec`) describes how to turn a pixi release into
   an RPM. Its `Version:` line is the only thing that changes from one
   release to the next.
2. **A CI workflow** (`.github/workflows/update-pixi.yml`) regularly checks
   whether a new pixi version has been released at
   [prefix-dev/pixi](https://github.com/prefix-dev/pixi/releases). When it
   finds one, it updates the spec file and pushes the change to this
   repository.
3. **A webhook** on this repository fires on that push and tells
   [COPR](https://copr.fedorainfracloud.org), Fedora's community build
   service, to start a new RPM build from the updated spec.

```mermaid
flowchart LR
    A[New pixi release<br/>prefix-dev/pixi] -->|detected by CI workflow| B[pixi.spec updated<br/>in idigs/caviar]
    B -->|webhook| C[COPR builds<br/>new RPM]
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
