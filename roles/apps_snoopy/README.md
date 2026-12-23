# ansible-apps_snoopy

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_snoopy-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_snoopy)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_snoopy.svg)](https://github.com/lotusnoir/ansible-apps_snoopy/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_snoopy?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_snoopy)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_snoopy)](https://galaxy.ansible.com/lotusnoir/apps_snoopy)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs Snoopy, a library preloaded in every process (`/etc/ld.so.preload`) which logs the commands executed on the host, from packages or from source.

`repo` mode installs the upstream package (Debian 11 and 12, Ubuntu 22.04 and 24.04, EL 8 and 9) or the one of the distribution (Debian 13, Ubuntu 26.04). `src` mode builds the release tarball and is the only one available on EL 10. The role then writes `/etc/snoopy.ini`, checks that the library can be loaded and adds it to `/etc/ld.so.preload`.

## Requirements

none

## Supported platforms

| OS | Versions |
|----|----------|
| Ubuntu | jammy, noble, resolute |
| Debian | bullseye, bookworm, trixie |
| Rocky | 8, 9, 10 |
| OracleLinux | 8, 9, 10 |
| RedHat | 8, 9, 10 |

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Source of the files

| Variable | Default | Description |
|----------|---------|--------------|
| `snoopy_install_origin` | `internet` | `internet`: download, `local`: copy the file from the controller. |
| `snoopy_local_files` | see defaults | Source archive on the controller, used when `snoopy_install_origin` is `local`. Its checksum is not verified. |
| `snoopy_repository_rpm_url` | official URL | RedHat family: repository of the packages. |

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `snoopy_install_mode` | `repo` | `repo` (package) or `src` (build from source). |
| `snoopy_force_install` | `false` | Run the installation even if snoopy is present. |

### Source install

| Variable | Default | Description |
|----------|---------|--------------|
| `snoopy_version` | `2.5.2` | Version to build. Another installed version is replaced. |
| `snoopy_url` | `https://github.com/a2o/snoopy/releases/download/snoopy-{{ snoopy_version }}/snoopy-{{ snoopy_version }}.tar.gz` | URL of the tarball. |
| `snoopy_checksum` | SHA256 of 2.5.2, empty for other versions | Checksum of the tarball (`sha256:...`). Upstream publishes none: set it when changing `snoopy_version`, empty disables the verification. |
| `snoopy_build_dir` | `snoopy-{{ snoopy_version }}` | Name of the directory contained in the tarball. |
| `snoopy_tmp_dir` | `/tmp` | Where the temporary build directory is created. Must allow execution. |
| `snoopy_uninstall_pkg` | `true` | Remove gcc, make and wget after the build. Those already present before the build are kept. |
| `snoopy_configure_options` | `--enable-config-file --sysconfdir=/etc --enable-filtering` | Options of `./configure`. |

### Repo install (Debian family)

| Variable | Default | Description |
|----------|---------|--------------|
| `snoopy_repository` | upstream repository, empty on Debian 13 and Ubuntu 26.04 | Apt repository line. Empty to use the package of the distribution. |
| `snoopy_repository_key` | `https://a2o.github.io/snoopy-packages/snoopy-packages-key.pub` | URL of the signing key, also used for the yum repository. |
| `snoopy_repository_file` | `snoopy-stable` | Name of the apt sources file. |

### Options

| Variable | Default | Description |
|----------|---------|--------------|
| `snoopy_ini_options` | `""` | Content of the `[snoopy]` section of `/etc/snoopy.ini`. By default Snoopy writes to syslog. |

Internal variables (`vars/main.yml`): path of `snoopyctl`, releases served by the upstream apt repository, build packages.

### Notes

> Snoopy writes its logs with the rights of the user who runs the command: with `output = file:`, only users who can write in the file are logged, and `/var/log/snoopy.log` is created writable by root only. Prefer the default output to log every user.
>
> The logs contain full command lines, including passwords given as arguments.
>
> In `repo` mode, an installed package is not upgraded by the role.
>
> Changing `snoopy_install_mode` on a host is refused as long as the library of the other mode is in `/etc/ld.so.preload`: run `snoopyctl disable` and remove the old installation first.
>
> To uninstall, always run `snoopyctl disable` (or remove the line from `/etc/ld.so.preload`) before deleting the library: otherwise every command prints an ld.so error.
>
> Processes already running are logged only once restarted.
>

## Generated files layout

```text
/etc/snoopy.ini
/etc/ld.so.preload
/var/log/snoopy.log                      (src mode)
/etc/apt/sources.list.d/snoopy-stable.list, /etc/apt/trusted.gpg.d/snoopy.asc   (repo mode, upstream repository)
/etc/yum.repos.d/snoopy.repo             (repo mode, EL)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role — no granular tags defined in this role. |

## Examples

Install the package, with the default configuration.

```yaml
---
- hosts: apps_snoopy
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_snoopy # or lotusnoir.base.apps_snoopy
```

Build from source and choose the format of the messages.

```yaml
---
- hosts: apps_snoopy
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_snoopy # or lotusnoir.base.apps_snoopy
  vars:
    snoopy_install_mode: src
    snoopy_ini_options: |
      message_format = "workdir=%{cwd} login=%{login} pid=%{pid} tty=%{tty} cmdline=%{cmdline}"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
