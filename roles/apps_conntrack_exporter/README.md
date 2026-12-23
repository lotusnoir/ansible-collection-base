# ansible-apps_conntrack_exporter

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_conntrack_exporter-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_conntrack_exporter)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_conntrack_exporter.svg)](https://github.com/lotusnoir/ansible-apps_conntrack_exporter/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_conntrack_exporter?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_conntrack_exporter)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_conntrack_exporter)](https://galaxy.ansible.com/lotusnoir/apps_conntrack_exporter)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Deploys conntrack_exporter (Prometheus exporter for Linux conntrack table / netfilter events) by downloading its binary release from GitHub (hiveco/conntrack_exporter), installing the libnetfilter-conntrack library it needs, and running it as a systemd service.

Installs the libnetfilter-conntrack library, then the binary of `conntrack_exporter_version` in `conntrack_exporter_install_dir` if it is missing or of another version, and runs it with systemd.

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
| `conntrack_exporter_install_origin` | `internet` | `internet`: download, `local`: copy the file from the controller. |
| `conntrack_exporter_local_files` | see defaults | Binary on the controller, used when `conntrack_exporter_install_origin` is `local`. Its checksum is not verified. |

### Binary install

| Variable | Default | Description |
|----------|---------|--------------|
| `conntrack_exporter_version` | `0.3.1`, `0.3` on EL8 | Release version downloaded from GitHub (hiveco/conntrack_exporter), compared with the installed one. |
| `conntrack_exporter_url` | `https://github.com/hiveco/conntrack_exporter/releases/download/v{{ conntrack_exporter_version }}/conntrack_exporter-amd64-linux` | Full download URL of the binary. Upstream only publishes amd64. |
| `conntrack_exporter_checksum` | known checksum of the version | `sha256:<hex>` of the binary. Known for 0.3 and 0.3.1, to set for another version or another binary; an empty value disables the check. |
| `conntrack_exporter_install_dir` | `/usr/local/bin` | Directory where the conntrack_exporter binary is installed/expected, and referenced in the systemd ExecStart line. |
| `conntrack_exporter_force_install` | `false` | Download the binary even if the right version is already installed. |

### Systemd / exporter options

| Variable | Default | Description |
|----------|---------|--------------|
| `conntrack_exporter_listen_port` | `9318` | --listen-port argument. |
| `conntrack_exporter_bind_address` | `0.0.0.0` | --bind-address argument. |
| `conntrack_exporter_listen_path` | `/metrics` | Path of the metrics. Needs the version 0.3.1 if it is not `/metrics`. |
| `conntrack_exporter_ignore_hosts` | `""` | --ignore-hosts argument, only passed if not empty: comma-separated list of remote hosts to ignore, written as in the `host` label (`10.0.1.5:3306`). Networks are not supported. |
| `conntrack_exporter_log_event` | `false` | If true, adds --log-events --log-events-format {{ conntrack_exporter_log_format }} to the command line, enabling per-connection event logging. |
| `conntrack_exporter_log_format` | `netfilter` | Format used for --log-events-format when conntrack_exporter_log_event is true. |
| `conntrack_exporter_debug` | `false` | If true, adds --debug to the command line. |

Internal variables: `__conntrack_exporter_requirements` (vars/debian.yml, vars/redhat.yml), the package of the netfilter-conntrack library, and `__conntrack_exporter_checksums` (vars/main.yml), the known checksums.

### Notes

> The binary 0.3.1 needs GLIBCXX_3.4.26, which EL8 does not have: 0.3 is installed there.
>
> Upstream publishes no checksum: those of the role were computed from the GitHub release files.
>
> The service runs as root: reading the conntrack table needs `CAP_NET_ADMIN`.
>
> One time series is created per remote `host:port`: avoid this exporter on servers reached by many clients.
>

## Generated files layout

```text
{{ conntrack_exporter_install_dir }}/conntrack_exporter
/etc/systemd/system/conntrack_exporter.service

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, OS vars loading, install.yml) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart conntrack_exporter` | Restarts the service when its binary or its systemd unit changes. |

## Examples

Default behavior: install conntrack_exporter 0.3.1 on 0.0.0.0:9318/metrics, no event logging.

```yaml
---
- hosts: apps_conntrack_exporter
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_conntrack_exporter # or lotusnoir.base.apps_conntrack_exporter
  vars: {}
```

Download the binary again even if the version is already installed (e.g. corrupted file).

```yaml
---
- hosts: apps_conntrack_exporter
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_conntrack_exporter # or lotusnoir.base.apps_conntrack_exporter
  vars:
    conntrack_exporter_version: "0.3.1"
    conntrack_exporter_force_install: true
```

Enable connection event logging and debug mode, bound to localhost only.

```yaml
---
- hosts: apps_conntrack_exporter
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_conntrack_exporter # or lotusnoir.base.apps_conntrack_exporter
  vars:
    conntrack_exporter_bind_address: "127.0.0.1"
    conntrack_exporter_log_event: true
    conntrack_exporter_log_format: "netfilter"
    conntrack_exporter_debug: true
```

Ignore the connections to some remote hosts.

```yaml
---
- hosts: apps_conntrack_exporter
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_conntrack_exporter # or lotusnoir.base.apps_conntrack_exporter
  vars:
    conntrack_exporter_ignore_hosts: "127.0.0.1:8500,10.0.1.5:3306"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
