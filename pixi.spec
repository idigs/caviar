%global debug_package %{nil}

# Fedora and EPEL define these; plain EL builds (no epel-rpm-macros) may not.
%{!?bash_completions_dir:%global bash_completions_dir %{_datadir}/bash-completion/completions}
%{!?zsh_completions_dir:%global zsh_completions_dir %{_datadir}/zsh/site-functions}
%{!?fish_completions_dir:%global fish_completions_dir %{_datadir}/fish/vendor_completions.d}
# No RPM macros exist for these: the system-wide directories each shell searches.
%global elvish_lib_dir %{_datadir}/elvish/lib
%global nushell_autoload_dir %{_datadir}/nushell/vendor/autoload

Name:           pixi
Version:        0.85.0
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

%package bash-completion
Summary:        Bash completion for %{name}
BuildArch:      noarch
Requires:       %{name} = %{version}-%{release}
Supplements:    (%{name} and bash-completion)

%description bash-completion
Bash command-line completion for %{name}.

%package zsh-completion
Summary:        Zsh completion for %{name}
BuildArch:      noarch
Requires:       %{name} = %{version}-%{release}
Supplements:    (%{name} and zsh)

%description zsh-completion
Zsh command-line completion for %{name}.

%package fish-completion
Summary:        Fish completion for %{name}
BuildArch:      noarch
Requires:       %{name} = %{version}-%{release}
Supplements:    (%{name} and fish)

%description fish-completion
Fish command-line completion for %{name}.

%package elvish-completion
Summary:        Elvish completion for %{name}
BuildArch:      noarch
Requires:       %{name} = %{version}-%{release}
Supplements:    (%{name} and elvish)

%description elvish-completion
Elvish command-line completion for %{name}, installed as an Elvish module.
Elvish does not load modules on its own; add this line to rc.elv:

    use pixi

%package nushell-completion
Summary:        Nushell completion for %{name}
BuildArch:      noarch
Requires:       %{name} = %{version}-%{release}
Supplements:    (%{name} and nushell)

%description nushell-completion
Nushell command-line completion for %{name}, installed in Nushell's vendor
autoload directory so it loads automatically at startup.

%prep
# The tarball has no leading directory, so create one and unpack into it.
%autosetup -c -n %{name}-%{version}

%build
# Nothing to compile: prebuilt binary. Generate the completion scripts from
# the binary itself so they always match this version's commands and flags.
mkdir -p completions .home
for shell in bash zsh fish elvish nushell; do
    HOME="$PWD/.home" ./pixi completion --shell "$shell" > "completions/pixi.$shell"
done

%install
install -Dm0755 pixi %{buildroot}%{_bindir}/pixi
install -Dpm 0644 completions/pixi.bash    %{buildroot}%{bash_completions_dir}/pixi
install -Dpm 0644 completions/pixi.zsh     %{buildroot}%{zsh_completions_dir}/_pixi
install -Dpm 0644 completions/pixi.fish    %{buildroot}%{fish_completions_dir}/pixi.fish
install -Dpm 0644 completions/pixi.elvish  %{buildroot}%{elvish_lib_dir}/pixi.elv
install -Dpm 0644 completions/pixi.nushell %{buildroot}%{nushell_autoload_dir}/pixi.nu

%check
%{buildroot}%{_bindir}/pixi --version
# Fail the build if upstream ever drops or breaks a generator.
for f in completions/pixi.*; do
    test -s "$f" || { echo "empty completion script: $f" >&2; exit 1; }
done

%files
%{_bindir}/pixi

%files bash-completion
%{bash_completions_dir}/pixi

%files zsh-completion
# Fedora's and EL10's filesystem package owns the zsh and fish directories;
# older EL9 filesystem builds may not, so co-own them there (harmless if owned).
%if 0%{?rhel} && 0%{?rhel} < 10
%dir %{_datadir}/zsh
%dir %{zsh_completions_dir}
%endif
%{zsh_completions_dir}/_pixi

%files fish-completion
%if 0%{?rhel} && 0%{?rhel} < 10
%dir %{_datadir}/fish
%dir %{fish_completions_dir}
%endif
%{fish_completions_dir}/pixi.fish

%files elvish-completion
%dir %{_datadir}/elvish
%dir %{elvish_lib_dir}
%{elvish_lib_dir}/pixi.elv

%files nushell-completion
%dir %{_datadir}/nushell
%dir %{_datadir}/nushell/vendor
%dir %{nushell_autoload_dir}
%{nushell_autoload_dir}/pixi.nu
