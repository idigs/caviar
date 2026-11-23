%global debug_package %{nil}

Name:           pixi
Version:        0.84.2
Release:        1%{?dist}
Summary:        Package management made easy

License:        BSD-3-Clause
URL:            https://pixi.prefix.dev
Source0:        https://github.com/prefix-dev/pixi/releases/download/v%{version}/pixi-x86_64-unknown-linux-musl.tar.gz#/pixi-%{version}-x86_64-unknown-linux-musl.tar.gz

ExclusiveArch:  x86_64

# Upstream ships a statically linked musl binary; nothing to build or link against.
AutoReqProv:    no

%description
Pixi is a cross-platform, multi-language package and virtual environment
manager built on the conda ecosystem. It manages dependencies, tasks and
environments per project from a single pixi.toml or pyproject.toml manifest.

This package installs the prebuilt, statically linked upstream binary for
x86_64.

%prep
# The tarball has no leading directory, so create one and unpack into it.
%autosetup -c -n %{name}-%{version}

%build
# Nothing to build: prebuilt binary.

%install
install -Dm0755 pixi %{buildroot}%{_bindir}/pixi

%check
%{buildroot}%{_bindir}/pixi --version

%files
%{_bindir}/pixi
