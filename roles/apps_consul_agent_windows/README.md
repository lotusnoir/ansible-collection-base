# ansible-apps_consul_agent_windows

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_consul_agent_windows-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_consul_agent_windows)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_consul_agent_windows.svg)](https://github.com/lotusnoir/ansible-apps_consul_agent_windows/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_consul_agent_windows?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_consul_agent_windows)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_consul_agent_windows)](https://galaxy.ansible.com/lotusnoir/apps_consul_agent_windows)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs a HashiCorp Consul agent on Windows from the official release, deploys its configuration and runs it as a Windows service through NSSM.

Compares the version reported by the installed `consul.exe` with `consul_win_version` and, only when they differ, downloads the release archive, checks its SHA256 and replaces the binary. Then deploys `consul.hcl` and the optional JSON files, and creates and starts the `Consul-service` service with NSSM. A change of the configuration or of the service options restarts the agent.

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
| `consul_win_install_origin` | `internet` | `internet`: download, `local`: copy the file from the controller. |
| `consul_win_local_files` | see defaults | File on the controller, used when `consul_win_install_origin` is `local`. Its checksum is not verified. |

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `consul_win_install_path` | `c:\\consul` | Base directory. |
| `consul_win_configd_path` | `<consul_win_install_path>\consul.d` | Configuration directory, readable by SYSTEM and Administrators only. |
| `consul_win_bin_path` | `<consul_win_install_path>` | Directory of `consul.exe`. |
| `consul_win_version` | `2.1.1` | Release to install. |
| `consul_win_pkg` | `consul_<version>_windows_amd64.zip` | Archive name. |
| `consul_win_zip_url` | HashiCorp release URL | URL of the archive. |
| `consul_win_checksum_url` | `consul_<version>_SHA256SUMS` next to the archive | SHA256 list used to check the archive. Set it to an empty string for a mirror which does not provide this file. |

### Service

| Variable | Default | Description |
|----------|---------|--------------|
| `consul_win_agent_systemd_args` | `""` | Extra arguments of `consul agent`. |

### Configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `consul_win_client_configuration` | `""` | Content of `consul.hcl` (HCL). Required: Consul does not start without at least a `data_dir`. |
| `consul_win_agent_config_d` | `{}` | Extra configuration: each key gives a `<key>.json` file holding its value as JSON. |

### Notes

> Changing the version upgrades (or downgrades) the binary: the service is stopped during the replacement, then started again.
>
> The archive is checked against the SHA256 list published with the release; its signature is not verified.
>
> The service name `Consul-service` is fixed.
>
> A file of an entry removed from `consul_win_agent_config_d` is not deleted.
>
> Any Windows release is accepted (only 2019 is declared), other systems skip the role. The role needs the facts `distribution` and `os_family`.
>
> Not covered by CI: the Molecule scenarios run on Linux, where the role is skipped.
>

## Generated files layout

```text
{{ consul_win_bin_path }}\consul.exe
{{ consul_win_configd_path }}\consul.hcl
{{ consul_win_configd_path }}\<key>.json   (one per consul_win_agent_config_d entry)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart consul` | Restarts `Consul-service` when a configuration file or the service options change. |

## Examples

Client agent declaring one service.

```yaml
---
- hosts: windows
  gather_facts: true
  roles:
    - role: ansible-apps_consul_agent_windows
  vars:
    consul_win_client_configuration: |
      datacenter = "mysite"
      data_dir   = "c:\\consul\\data"
      retry_join = ["10.1.1.1"]
    consul_win_agent_config_d:
      exporter:
        service:
          name: windows-exporter
          port: 9115
```

Install another release.

```yaml
---
- hosts: windows
  gather_facts: true
  roles:
    - role: ansible-apps_consul_agent_windows
  vars:
    consul_win_version: "1.15.4"
    consul_win_client_configuration: |
      data_dir = "c:\\consul\\data"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
