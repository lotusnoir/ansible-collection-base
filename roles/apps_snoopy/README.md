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

Installs and configures Snoopy (a command/syscall logging sniffer, LD_PRELOAD based), either from the distribution's package repository or built from source, templates snoopy.ini, and enables it as an LD_PRELOAD hook via snoopyctl.

Supports Ubuntu (jammy, noble, resolute), Debian (bookworm, bullseye, trixie), Rocky (9, 10), OracleLinux (8, 9, 10) and RedHat (8, 9, 10), validated by the shared check.yml distribution assertion plus an extra asserts.yml guarding that snoopy_install_mode is either repo or src. tasks/install.yml checks for an existing snoopyctl binary (path depends on install mode) and, unless already present (or snoopy_force_install is true), branches on snoopy_install_mode: repo adds the official a2o Snoopy apt repository/signing key on Debian-family hosts (setup-debian.yml) or a yum repository on RedHat/OracleLinux hosts (setup-redhat.yml) then installs the snoopy package; src (src.yml) installs build requirements, downloads and unarchives the source tarball, applies two Ubuntu-26-specific source patches (fixing a _XOPEN_SOURCE redefinition and a strchr const warning), runs configure/make/make install, creates /var/log/snoopy.log, optionally removes the build toolchain packages afterwards, and cleans up the extracted source tree. Regardless of install mode, the role always templates snoopy.ini, then checks /etc/ld.so.preload for libsnoopy and runs snoopyctl enable only if it is not already present.

## Requirements
- community.general collection (make module) only when snoopy_install_mode is src

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `snoopy_install_mode` | `repo` | Install method: repo (distribution package repository) or src (build from source) — enforced by asserts.yml to be exactly one of these two values. |
| `snoopy_force_install` | `false` | Force the install block to run even if snoopyctl is already detected at the expected path. |

### Source install

| Variable | Default | Description |
|----------|---------|--------------|
| `snoopy_version` | `2.5.2` | Snoopy release version to build from source — also hardcoded again in two Ubuntu-26-specific patch task paths in src.yml, so changing this alone will not update those patch targets. |
| `snoopy_url` | `https://github.com/a2o/snoopy/releases/download/snoopy-{{ snoopy_version }}/snoopy-{{ snoopy_version }}.tar.gz` | Download URL of the Snoopy source tarball on GitHub releases. |
| `snoopy_build_dir` | `snoopy-{{ snoopy_version }}` | Name of the directory created by unarchiving the source tarball, used as the build working directory for configure/make. |
| `snoopy_tmp_dir` | `/tmp` | Temporary directory where the source tarball is unarchived and built before cleanup. |
| `snoopy_uninstall_pkg` | `true` | If true, removes the build toolchain packages (gcc, make, wget) after a successful source build — does not affect the repo install mode. |
| `snoopy_configure_options` | `--enable-config-file --sysconfdir=/etc --enable-filtering` | Options passed to Snoopy's ./configure script when building from source. |

### Repo install

| Variable | Default | Description |
|----------|---------|--------------|
| `snoopy_repository_key` | `https://a2o.github.io/snoopy-packages/snoopy-packages-key.pub` | GPG signing key URL for the official a2o Snoopy apt repository (Debian-family only). |
| `snoopy_repository` | `deb https://a2o.github.io/snoopy-packages/repo/{{ ansible_facts.distribution | lower }} {{ ansible_distribution_release }} stable` | Apt repository line added on Debian-family hosts when snoopy_install_mode is repo. |
| `snoopy_repository_file` | `snoopy-stable` | Apt sources list filename used for the Snoopy repository on Debian-family hosts. |

### Options

| Variable | Default | Description |
|----------|---------|--------------|
| `snoopy_ini_options` | "" | Raw extra lines rendered into /etc/snoopy.ini (e.g. output, message_format) — empty by default, meaning Snoopy runs with its built-in defaults. |

_snoopy_exec_path (vars/main.yml): the directory where snoopyctl is expected — /usr/sbin for repo installs or /usr/local/sbin for src installs, computed from snoopy_install_mode, used for the presence check that drives idempotence. _snoopy_cfg_file: fixed at /etc/snoopy.ini regardless of install mode. _snoopy_compile_pkg_install / _snoopy_compile_pkg_uninstall: the build toolchain package lists (gcc, make, procps, socat, gzip, tar, wget installed; gcc, make, wget removed afterwards if snoopy_uninstall_pkg is true) used only for the src install mode. No OS-specific vars/ directory beyond this single unconditional vars/main.yml.

### Notes

> snoopy_install_mode is validated by a dedicated assert task (tasks/asserts.yml) rather than Ansible's argument_specs — an invalid value (anything other than repo or src) fails the play early with a clear assertion error instead of failing deep inside install.yml.
>
> Idempotence is presence-only on the snoopyctl binary path (not a version comparison) combined with snoopy_force_install — bumping snoopy_version alone on a host with Snoopy already installed via src will not trigger a rebuild unless snoopy_force_install is set.
>
> Two source patches are applied unconditionally only when ansible_distribution == Ubuntu and major version >= 26, hardcoded against the snoopy-2.5.2 path specifically (not interpolated from snoopy_version in the replace task's path for the second patch, domain.c) — bumping snoopy_version on Ubuntu 26+ without also updating these hardcoded paths/patches may break the source build.
>
> The repo-mode RedHat/OracleLinux repository setup (setup-redhat.yml) and the src-mode toolchain cleanup both run under retries/until loops for package installs, but the ./configure/make/make install sequence itself has no retry logic and no explicit failure handling beyond Ansible's default task failure.
>
> snoopy_uninstall_pkg removes gcc/make/wget after a source build to reduce the installed footprint — if another role or playbook on the same host also needs these build tools, re-running with snoopy_force_install could repeatedly reinstall/remove them.
>
> The final LD_PRELOAD enable step (snoopyctl enable) is only run if libsnoopy is not already found in /etc/ld.so.preload — both the check and the enable command use failed_when: false/changed_when: false, so a misconfigured or failing snoopyctl invocation would not surface as a task failure.
>
> Requires community.general (make module) only for the src path, plus ansible.builtin elsewhere — not declared as a dependency in meta/main.yml (dependencies: []).
>

## Generated files layout

```
/etc/snoopy.ini
/var/log/snoopy.log   (src install mode only)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, asserts.yml, install.yml) — no granular tags defined in this role. |

## Examples

Default behavior: install Snoopy 2.x from the official a2o apt/yum repository, with default logging configuration.

```yaml
---
- hosts: apps_snoopy
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_snoopy # or lotusnoir.base.apps_snoopy
vars: {}

```

Build Snoopy 2.5.2 from source and configure it to log to a dedicated file with a custom message format.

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
      output = file:/var/log/snoopy.log
      message_format = [%{datetime}] workdir=%{cwd} login=%{login} pid=%{pid}  tty=%{tty} tty_username=%{tty_username} cmdline=%{cmdline}
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
