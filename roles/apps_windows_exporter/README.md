# ansible-apps_windows_exporter

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_windows_exporter-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_windows_exporter)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_windows_exporter.svg)](https://github.com/lotusnoir/ansible-apps_windows_exporter/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_windows_exporter?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_windows_exporter)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_windows_exporter)](https://galaxy.ansible.com/lotusnoir/apps_windows_exporter)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs windows_exporter (Prometheus exporter for Windows) from its MSI, downloaded from GitHub or given as a file.

Compares the installed version and the options of the `windows_exporter` service with the variables and, only when they differ, gets the MSI, checks its SHA256 and installs it. The MSI creates the service and a firewall rule for the port.

## Requirements

- Collection `ansible.windows`

## Supported platforms

| OS | Versions |
|----|----------|
| Windows | 2019 |

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `windows_exporter_version` | `0.32.2` | Release to install. Also needed with a local package, to compare it with the installed one. |
| `windows_exporter_url` | GitHub release URL (amd64) | URL of the MSI. |
| `windows_exporter_checksum_url` | `sha256sums.txt` next to the MSI | SHA256 list used to check the MSI. Set it to an empty string for a mirror which does not provide this file. |
| `windows_exporter_localmsi_path` | `""` | Path of an MSI to use instead of the download. |
| `windows_exporter_msi_path` | `<windows_exporter_localmsi_path>` | Path really copied, kept for compatibility. |
| `windows_exporter_msi_remote_src` | `false` | `false`: the MSI is on the Ansible controller; `true`: it is already on the Windows host. |
| `windows_exporter_download_dir` | `C:\Windows\Temp` | Directory in which a temporary folder is created for the MSI. |

### Service

| Variable | Default | Description |
|----------|---------|--------------|
| `windows_exporter_listen_port` | `9115` | Port of the exporter. |
| `windows_exporter_enabled_collectors` | 25 collectors, see `defaults/main.yml` | Comma separated list of collectors. The service does not start with an unknown one: since 0.31, `logon` is replaced by `terminal_services`, `netframework_clr*` by `netframework`, and `cs` no longer exists. |

Internal variables (`vars/main.yml`): comparison of the installed version and options with the wanted ones.

### Notes

> Changing only the port or the collectors removes then reinstalls the package, because the MSI ignores new options on an installed version.
>
> The MSI refuses to replace a newer version: the role then fails.
>
> The directory of the `textfile` collector is set to `C:\custom_metrics`, but the `textfile` collector is not in the default list: these metrics are not exported until it is added.
>
> A local package is not checked.
>
> Any Windows release is accepted (only 2019 is declared), other systems skip the role. The role needs the facts `distribution` and `os_family`.
>
> Not covered by CI: the Molecule scenarios run on Linux, where the role is skipped.
>

## Generated files layout

```text
C:\Program Files\windows_exporter\windows_exporter.exe

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml) — no granular tags defined in this role. |

## Examples

Install the default release on port 9115.

```yaml
---
- hosts: windows
  gather_facts: true
  roles:
    - role: ansible-apps_windows_exporter
```

Use the usual port of windows_exporter.

```yaml
---
- hosts: windows
  gather_facts: true
  roles:
    - role: ansible-apps_windows_exporter
  vars:
    windows_exporter_listen_port: 9182
```

Install from an MSI stored on the Ansible controller.

```yaml
---
- hosts: windows
  gather_facts: true
  roles:
    - role: ansible-apps_windows_exporter
  vars:
    windows_exporter_localmsi_path: "/opt/packages/windows_exporter-0.32.2-amd64.msi"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
