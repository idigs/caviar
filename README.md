# caviar

RPM builds of [pixi](https://pixi.prefix.dev) that follow upstream
releases automatically.

This repository holds an RPM spec file and a CI workflow. The workflow
checks whether a new pixi version has been released at
[prefix-dev/pixi](https://github.com/prefix-dev/pixi/releases). When it
finds a new version, it updates the spec file, which triggers this
repository's webhook and tells [COPR](https://copr.fedorainfracloud.org) to
start a new RPM build. As a result, every pixi release gets a matching RPM
within a reasonable timeframe.

```mermaid
flowchart LR
    A[New pixi release<br/>prefix-dev/pixi] -->|detected by CI workflow| B[pixi.spec updated<br/>in idigs/caviar]
    B -->|webhook| C[COPR builds<br/>new RPM]
```

## Contents

| Path | Purpose |
| --- | --- |
| `pixi.spec` | RPM spec that packages the upstream pixi binary |
| `.github/workflows/update-pixi.yml` | CI workflow that detects new pixi releases and updates `pixi.spec` |

## The spec file

`pixi.spec` repackages the official prebuilt, statically linked x86_64
binary from the pixi release page
(`pixi-x86_64-unknown-linux-musl.tar.gz`) and installs it as
`/usr/bin/pixi`. Because nothing is compiled, the package has no runtime
dependencies, and the build only checks that `pixi --version` runs.

## The CI workflow

`update-pixi.yml` runs every Sunday at 04:50 UTC. You can also start it by
hand from the Actions tab. Each run:

1. Looks up the latest pixi release tag on GitHub (for example, `v0.85.0`).
2. Compares it with the `Version:` in `pixi.spec`.
3. If a new version is found, sets `Version:` to it, resets `Release:` to
   `1%{?dist}`, and commits and pushes the change.

That push triggers the webhook, and COPR builds the RPM for the new version.
