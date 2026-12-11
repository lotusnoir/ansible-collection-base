# ansible-apps_vim

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_vim-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_vim)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_vim.svg)](https://github.com/lotusnoir/ansible-apps_vim/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_vim?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_vim)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_vim)](https://galaxy.ansible.com/lotusnoir/apps_vim)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs vim and templates a managed /etc/vim/vimrc.local (color scheme, Airline statusline theme), with an optional pathogen plugin manager setup that can deploy a curated list of community vim plugins from Git plus fully custom caller-defined plugins.

Supports Ubuntu (focal, jammy, noble, resolute), Debian (buster, bullseye, bookworm, trixie) and RedHat/Rocky/OracleLinux (8, 9, 10), validated by the shared check.yml distribution assertion, with OS-family vars loaded via the standard first-found lookup (vars/debian.yml, vars/redhat.yml). tasks/install.yml checks for an existing /usr/bin/vim binary and installs _vim_packages only if missing (vim on both families), runs RedHat-specific setup when applicable (blockinfile-managed stanza in /etc/vimrc to source /etc/vim/vimrc.local, since RedHat-family vim does not natively read that path the way Debian's vim-tiny/vim packaging does; plus a manual pathogen.vim download when vim_pathogen_install is true, since RedHat has no vim-pathogen package), always templates /etc/vim/vimrc.local, and — only when vim_pathogen_install is true — templates pathogen.vim and airline.vim, creates the pathogen bundle directory, and (only when vim_default_pathogen_plugins_install is true) clones every enabled entry of the OS-specific _pathogen_plugins list via git plus renders each plugin's own per-plugin .vim config template, and does the same again for any entries supplied in vim_custom_pathogen_plugins (loaded unconditionally regardless of vim_default_pathogen_plugins_install). A final task recursively fixes permissions on the bundle tree whenever either plugin source was used. A near-identical standalone tasks/install_pathogen.yml file also exists but is not currently imported/included by main.yml or install.yml (see Notes).

## Requirements

none

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `vim_pathogen_install` | `false` | Master switch enabling the whole pathogen plugin-manager setup: templates pathogen.vim/airline.vim, creates the bundle directory, deploys default and/or custom plugins, and (RedHat only) downloads pathogen.vim itself. |
| `vim_pathogen_dir` | `/usr/share/vim/addons` | Base directory used for the pathogen bundle tree ({{ vim_pathogen_dir }}/bundle) and rendered into pathogen.vim's own plugin search path. |
| `vim_default_pathogen_plugins_install` | `false` | Whether to actually clone and configure the curated OS-specific _pathogen_plugins list (vars/debian.yml or vars/redhat.yml) — vim_pathogen_install alone only prepares pathogen/airline/the bundle directory without deploying any plugin. |
| `vim_custom_pathogen_plugins` | `[]` | List of caller-defined plugin dicts (name, url, enabled, optional config_file) cloned via git and optionally rendered from a caller-supplied Jinja template — deployed independently of vim_default_pathogen_plugins_install, gated only by vim_pathogen_install and each entry's own enabled flag and the list being non-empty. |

### Config

| Variable | Default | Description |
|----------|---------|--------------|
| `vim_color` | `elflord` | Color scheme applied via colo {{ vim_color }} in the rendered vimrc.local (only rendered when vim_color is defined, which it always is by default). |
| `vim_airline_theme` | `luna` | vim-airline statusline theme rendered into airline.vim (g:airline_theme) — only has a visible effect when vim_pathogen_install is true and the vim-airline/vim-airline-themes plugins are actually installed. |

_vim_packages, _vim_package_pathogen and _pathogen_plugins (vars/debian.yml, vars/redhat.yml, loaded via first-found lookup): _vim_packages is just [vim] on both families; _vim_package_pathogen lists pathogen prerequisites to install (Debian pulls prebuilt distro packages for most popular plugins — git, fonts-powerline, powerline, vim-pathogen, vim-addon-manager, vim-airline, vim-airline-themes, vim-fugitive, vim-nox — while RedHat only lists git, relying entirely on git-cloned plugins since RPM packaging for these vim plugins does not exist); _pathogen_plugins is the curated default plugin list (name/url/enabled) cloned when vim_default_pathogen_plugins_install is true — Debian's list covers vim-colors-solarized, nerdtree, vim-gitgutter, vim-floaterm, vim-jinja2-syntax, vim-toml-syntax, vim-mikrotik-syntax and vim-ansible (8 plugins, since airline/fugitive/powerline/devicons are already covered by native Debian packages); RedHat's list repeats the same 8 entries and additionally git-clones powerline, vim-airline-themes, fugitive, vim-devicons and airline itself (13 plugins total) since none of those have an RPM package available.

### Notes

> tasks/install_pathogen.yml is byte-for-byte near-identical to the second half of tasks/install.yml (pathogen.vim/airline.vim templating, bundle directory, default and custom plugin deployment, permission fix) but is not referenced by main.yml, install.yml, or any other task file in the role — it appears to be a leftover/orphaned extraction (perhaps from a prior refactor towards a more modular task layout) rather than an active code path; it can safely be ignored unless something external explicitly includes it.
>
> _vim_package_pathogen (the pathogen prerequisite package list per OS family) is defined in vars/debian.yml and vars/redhat.yml but is never referenced by any task in install.yml itself — only install_pathogen.yml (the orphaned file above) installs it via a stat-gated loop; as a result, on the currently active code path, none of the packages listed in _vim_package_pathogen are actually installed by this role even when vim_pathogen_install is true, which may leave distro-packaged plugin dependencies (e.g. vim-airline, vim-fugitive on Debian) missing unless installed by another means.
>
> RedHat-family's vim-pathogen setup downloads pathogen.vim directly from the tpope/vim-pathogen GitHub raw URL with get_url and no checksum/signature verification, in contrast to Debian-family which can rely on the distro-packaged vim-pathogen (when _vim_package_pathogen were actually installed — see above).
>
> vim_default_pathogen_plugins_install defaults to false even when vim_pathogen_install is true — enabling vim_pathogen_install alone only prepares pathogen/airline config and the (empty) bundle directory; no actual plugin will be cloned until vim_default_pathogen_plugins_install is also explicitly set, or vim_custom_pathogen_plugins is populated.
>
> The git module tasks use clone: 'yes' and update: 'yes' with no version/tag/commit pinning for any of the curated plugins — every converge will attempt to fast-forward each plugin repo to its current upstream HEAD, which is convenient for staying current but means plugin behavior can drift without any corresponding change to this role.
>
> Per-plugin configuration templates (e.g. fugitive.vim.j2, nerdtree.vim.j2, vim-gitgutter.vim.j2, etc.) are only rendered for the curated _pathogen_plugins list (gated by vim_default_pathogen_plugins_install) — custom plugins supplied via vim_custom_pathogen_plugins must each provide their own config_file path pointing at a caller-supplied template, since none of the files under this role's own templates/ directory are implicitly reused for custom entries.
>
> No handlers are defined — none of the templated files (vimrc.local, pathogen.vim, airline.vim, per-plugin .vim configs) trigger any notification; since vim loads these files at each editor startup rather than through a running service, this is consistent with the nature of the role rather than an omission.
>
> Requires only ansible.builtin (package, stat, template, file, git, blockinfile, get_url) — no external collection dependency, and meta/main.yml declares dependencies: [].
>

## Generated files layout

```
/etc/vim/vimrc.local
/etc/vim/pathogen.vim        (only when vim_pathogen_install is true)
/etc/vim/airline.vim         (only when vim_pathogen_install is true)
/etc/vim/<plugin>.vim        (one per enabled plugin with a config template, only when the relevant plugin-install flag is true)
{{ vim_pathogen_dir }}/bundle/<plugin>   (git clones, one per enabled plugin)
/etc/vimrc                   (RedHat-family only, blockinfile-managed stanza)
/usr/share/vim/vimfiles/autoload/pathogen.vim   (RedHat-family only, when vim_pathogen_install is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml, conditional setup-redhat.yml) — no granular tags defined in this role. |

## Examples

Default behavior: install vim and apply a managed vimrc.local with the elflord color scheme — no pathogen plugin manager, no plugins.

```yaml
---
- hosts: apps_vim
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_vim # or lotusnoir.base.apps_vim
vars: {}

```

Enable the pathogen plugin manager and deploy the full curated default plugin set (solarized colors, nerdtree, gitgutter, floaterm, syntax plugins, ansible-vim, etc.) with a custom Airline theme.

```yaml
---
- hosts: apps_vim
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_vim # or lotusnoir.base.apps_vim
vars:
    vim_pathogen_install: true
    vim_default_pathogen_plugins_install: true
    vim_color: "desert"
    vim_airline_theme: "powerlineish"

```

Enable pathogen but skip the curated default plugin list, deploying only a single organization-specific plugin with its own configuration template.

```yaml
---
- hosts: apps_vim
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_vim # or lotusnoir.base.apps_vim
vars:
    vim_pathogen_install: true
    vim_default_pathogen_plugins_install: false
    vim_custom_pathogen_plugins:
      - name: "my-corp-vim-plugin"
        url: "https://git.example.org/tools/my-corp-vim-plugin.git"
        enabled: true
        config_file: "my-corp-vim-plugin.vim.j2"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
