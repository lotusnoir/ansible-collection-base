# ansible-apps_cloudbase-init_windows

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_cloudbase-init_windows-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_cloudbase-init_windows)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_cloudbase-init_windows.svg)](https://github.com/lotusnoir/ansible-apps_cloudbase-init_windows/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_cloudbase-init_windows?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_cloudbase-init_windows)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_cloudbase-init_windows)](https://galaxy.ansible.com/lotusnoir/apps_cloudbase-init_windows)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs Cloudbase-Init (the cloud-init equivalent for Windows) from the official MSI and enables its service for the next boot.

Downloads the Cloudbase-Init MSI from GitHub, checks its SHA256 and installs it silently with the service running as LocalSystem, unless the `cloudbase-init` service already exists. The service is enabled but not started: it configures the instance at the next boot.

## Requirements

- Collection `ansible.windows`

## Supported platforms

| OS | Versions |
|----|----------|
| Windows | 2019 |

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Source of the files

| Variable | Default | Description |
|----------|---------|--------------|
| `cloudbase_init_install_origin` | `internet` | `internet`: download, `local`: copy the file from the controller. |
| `cloudbase_init_local_files` | see defaults | File on the controller, used when `cloudbase_init_install_origin` is `local`. Its checksum is not verified. |

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `cloudbase_init_version` | `1.1.9` | Release to install, used to build the URL. |
| `cloudbase_init_url` | GitHub release URL (x64) | URL of the MSI. |
| `cloudbase_init_checksum` | SHA256 of the 1.1.9 x64 MSI, else empty | SHA256 of the MSI, to set together with another version or URL. Not checked when empty. |
| `cloudbase_init_logging_serial_port` | `COM1` | Serial port receiving the logs (`LOGGINGSERIALPORTNAME`). |

### Notes

> The service runs its plugins (hostname, password, user data, reboot...) when it starts, then stops. The role never starts it, so that playing it again on a running instance changes nothing.
>
> An installed version is never upgraded.
>
> `cloudbase-init.conf` and Sysprep are not managed: the defaults of the installer are used.
>
> Any Windows release is accepted (only 2019 is declared), other systems skip the role. The role needs the facts `distribution` and `os_family`.
>
> Not covered by CI: there is no Windows image, and Molecule refuses the `-` of the role name.
>

## Generated files layout

```text
C:\Program Files\Cloudbase Solutions\Cloudbase-Init\

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml) — no granular tags defined in this role. |

## Examples

Install the default release in a template.

```yaml
---
- hosts: windows
  gather_facts: true
  roles:
    - role: ansible-apps_cloudbase-init_windows
```

Install another release.

```yaml
---
- hosts: windows
  gather_facts: true
  roles:
    - role: ansible-apps_cloudbase-init_windows
  vars:
    cloudbase_init_version: "1.1.8"
    cloudbase_init_checksum: "0e7fa42e0cbc0ce7657f85730b0c6cc7afc4087a3639df0ff51a721a0be19bd5"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
