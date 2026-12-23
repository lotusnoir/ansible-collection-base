# ansible-apps_blackbox_exporter_windows

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_blackbox_exporter_windows-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_blackbox_exporter_windows)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_blackbox_exporter_windows.svg)](https://github.com/lotusnoir/ansible-apps_blackbox_exporter_windows/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_blackbox_exporter_windows?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_blackbox_exporter_windows)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_blackbox_exporter_windows)](https://galaxy.ansible.com/lotusnoir/apps_blackbox_exporter_windows)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs Prometheus Blackbox Exporter on Windows from the GitHub release, deploys the probe modules configuration and runs it as a Windows service through NSSM.

Compares the version reported by the installed `blackbox_exporter.exe` with `blackbox_exporter_version` and, only when they differ, downloads the release archive, checks its SHA256 and replaces the binary. Then deploys `blackbox.yml` and creates and starts the service with NSSM. A change of the configuration or of the service options restarts the service.

## Requirements

- Collections `ansible.windows` and `community.windows`
- NSSM on the host (`nssm.exe` in the PATH), installed for example by `ansible-apps_nssm_windows`

## Supported platforms

| OS | Versions |
|----|----------|
| Windows | 2019 |

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Source of the files

| Variable | Default | Description |
|----------|---------|--------------|
| `blackbox_exporter_install_origin` | `internet` | `internet`: download, `local`: copy the file from the controller. |
| `blackbox_exporter_local_files` | see defaults | File on the controller, used when `blackbox_exporter_install_origin` is `local`. Its checksum is not verified. |

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `blackbox_exporter_version` | `0.30.0` | Release to install, without the leading `v`. |
| `blackbox_exporter_install_dir` | `C:\blackbox_exporter` | Directory of the binary and of its configuration. |
| `blackbox_exporter_file` | `blackbox_exporter-<version>.windows-amd64.zip` | Archive name; the folder inside the archive must have the same name without `.zip`. |
| `blackbox_exporter_download_url` | GitHub release URL | URL of the archive. |
| `blackbox_exporter_checksum_url` | `sha256sums.txt` next to the archive | SHA256 list used to check the archive. Set it to an empty string for a mirror which does not provide this file. |

### Service

| Variable | Default | Description |
|----------|---------|--------------|
| `blackbox_exporter_service_name` | `blackbox-exporter` | Name of the Windows service. Changing it does not remove the service created with the previous name. |
| `blackbox_exporter_listen_address` | `0.0.0.0:9103` | Address and port of the exporter (`--web.listen-address`). |

### Configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `blackbox_exporter_configuration_modules` | one `http_2xx` module | Probe modules, written as is under `modules:` in `blackbox.yml`. |

### Notes

> Changing the version upgrades (or downgrades) the binary: the service is stopped during the replacement, then started again.
>
> The archive is checked against the SHA256 list published with the release; its signature is not verified.
>
> `blackbox.yml` keeps the inherited permissions: local users can read the credentials written in the modules, if any.
>
> No firewall rule is created for the port.
>
> Any Windows release is accepted (only 2019 is declared), other systems skip the role. The role needs the facts `distribution` and `os_family`.
>
> Not covered by CI: the Molecule scenarios run on Linux, where the role is skipped.
>

## Generated files layout

```text
{{ blackbox_exporter_install_dir }}\blackbox_exporter.exe
{{ blackbox_exporter_install_dir }}\blackbox.yml

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart blackbox exporter` | Restarts the service when `blackbox.yml` or the service options change. |

## Examples

Default installation, listening on port 9103 with one http_2xx module.

```yaml
---
- hosts: windows
  gather_facts: true
  roles:
    - role: ansible-apps_blackbox_exporter_windows
```

Other modules and listen address.

```yaml
---
- hosts: windows
  gather_facts: true
  roles:
    - role: ansible-apps_blackbox_exporter_windows
  vars:
    blackbox_exporter_listen_address: "127.0.0.1:9115"
    blackbox_exporter_configuration_modules:
      http_2xx:
        prober: http
        timeout: 5s
        http:
          method: GET
          valid_status_codes: [200, 301, 302]
      tcp_connect:
        prober: tcp
        timeout: 5s
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
