# ansible-apps_nssm_windows

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_nssm_windows-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_nssm_windows)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_nssm_windows.svg)](https://github.com/lotusnoir/ansible-apps_nssm_windows/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_nssm_windows?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_nssm_windows)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_nssm_windows)](https://galaxy.ansible.com/lotusnoir/apps_nssm_windows)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs NSSM (Non-Sucking Service Manager) on Windows, a tool wrapping any executable as a Windows service.

Downloads the NSSM archive, checks its SHA1 and copies the win64 `nssm.exe` in `C:\Windows\System32`, when it is missing or older than `nssm_version`.

## Requirements

- Collections `ansible.windows` and `community.windows`

## Supported platforms

| OS | Versions |
|----|----------|
| Windows | 2019 |

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Source of the files

| Variable | Default | Description |
|----------|---------|--------------|
| `nssm_install_origin` | `internet` | `internet`: download, `local`: copy the file from the controller. |
| `nssm_local_files` | see defaults | File on the controller, used when `nssm_install_origin` is `local`. Its checksum is not verified. |

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `nssm_version` | `2.24` | Version to install. |
| `nssm_pkg_name` | `nssm-<version>.zip` | Archive name. |
| `nssm_zip_url` | `https://nssm.cc/release/<nssm_pkg_name>` | URL of the archive. Pre-releases are under `https://nssm.cc/ci/`. |
| `nssm_checksum` | SHA1 of the 2.24 archive, else empty | SHA1 published on <https://nssm.cc/download>, to set together with another version. Not checked when empty. |

### Notes

> An upgrade does not stop the services using NSSM: the running `nssm.exe` is renamed to `nssm.exe.<date>.old`, and each service uses the new one at its next start. The `.old` file is left in place.
>
> A newer version already installed is kept.
>
> No service is created by this role.
>
> Any Windows release is accepted (only 2019 is declared), other systems skip the role. The role needs the facts `distribution` and `os_family`.
>
> Not covered by CI: the Molecule scenarios run on Linux, where the role is skipped.
>

## Generated files layout

```text
C:\Windows\System32\nssm.exe

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml) — no granular tags defined in this role. |

## Examples

Install NSSM 2.24.

```yaml
---
- hosts: windows
  gather_facts: true
  roles:
    - role: ansible-apps_nssm_windows
```

Install the pre-release recommended for Windows 10 and Server 2016 or later.

```yaml
---
- hosts: windows
  gather_facts: true
  roles:
    - role: ansible-apps_nssm_windows
  vars:
    nssm_version: "2.24-101-g897c7ad"
    nssm_zip_url: "https://nssm.cc/ci/nssm-2.24-101-g897c7ad.zip"
    nssm_checksum: "ca2f6782a05af85facf9b620e047b01271edd11d"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
