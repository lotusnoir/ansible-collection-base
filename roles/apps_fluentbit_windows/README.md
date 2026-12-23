# ansible-apps_fluentbit_windows

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_fluentbit_windows-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_fluentbit_windows)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_fluentbit_windows.svg)](https://github.com/lotusnoir/ansible-apps_fluentbit_windows/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_fluentbit_windows?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_fluentbit_windows)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_fluentbit_windows)](https://galaxy.ansible.com/lotusnoir/apps_fluentbit_windows)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs Fluent Bit on Windows from the official installer, deploys its configuration and runs it as a Windows service.

Compares the version reported by the installed `fluent-bit.exe` with `fluentbit_win_version` and, only when they differ, downloads the installer, checks its SHA256 and runs it silently in `C:\fluent-bit`. Then deploys `fluent-bit.conf` and `parsers.conf`, and creates and starts the `fluent-bit` service. A change of the configuration restarts the service.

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
| `fluentbit_win_install_origin` | `internet` | `internet`: download, `local`: copy the file from the controller. |
| `fluentbit_win_local_files` | see defaults | File on the controller, used when `fluentbit_win_install_origin` is `local`. Its checksum is not verified. |

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `fluentbit_win_version` | `5.2.2` | Release to install. |
| `fluentbit_win_url` | `packages.fluentbit.io` URL (win64) | URL of the installer (NSIS `.exe`). |
| `fluentbit_win_checksum_url` | `<fluentbit_win_url>.sha256` | SHA256 file used to check the installer. Set it to an empty string for a mirror which does not provide this file. |

### Configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `fluentbit_log_dir` | `/var/log/fluentbit` | Directory of `fluentbit.log`, created by the role. Without drive letter, it is on the system drive (`C:\var\log\fluentbit`). |
| `fluentbit_loglevel` | `info` | Log level. |
| `fluentbit_http_server` | `Off` | `On` to enable the HTTP server. |
| `fluentbit_http_bind` | `0.0.0.0` | Address of the HTTP server. |
| `fluentbit_http_port` | `9104` | Port of the HTTP server. |
| `fluentbit_buffer_path` | `/tmp` | Directory of the filesystem buffer (`storage.path`), created by Fluent Bit (`C:\tmp`). |
| `fluentbit_buffer_sync` | `normal` | `storage.sync`. |
| `fluentbit_buffer_checksum` | `off` | `storage.checksum`. |
| `fluentbit_buffer_mem_limit` | `128M` | `storage.backlog.mem_limit`. |
| `fluentbit_include_d` | `false` | Include `C:\fluent-bit\conf\conf.d\*.conf`. |
| `fluentbit_inputs` | `""` | List of inputs, supported keys are shown in `defaults/main.yml`. |
| `fluentbit_filters` | `""` | List of filters. |
| `fluentbit_outputs` | `""` | List of outputs. |

### Notes

> Changing the version upgrades (or downgrades) the binary: the service is stopped during the replacement, then started again.
>
> The installer is checked against the SHA256 published next to it.
>
> The variables are those of the Linux role `ansible-apps_fluentbit`, except the `fluentbit_win_*` ones.
>
> Options without a matching key, such as those of the `winevtlog` input (`Channels`...), go in a file of `conf.d` with `fluentbit_include_d: true`. The role does not manage these files.
>
> Any Windows release is accepted (only 2019 is declared), other systems skip the role. The role needs the facts `distribution` and `os_family`.
>
> Not covered by CI: the Molecule scenarios run on Linux, where the role is skipped.
>

## Generated files layout

```text
C:\fluent-bit\bin\fluent-bit.exe
C:\fluent-bit\conf\fluent-bit.conf
C:\fluent-bit\conf\parsers.conf
C:\fluent-bit\conf\conf.d\empty.conf

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart fluent-bit` | Restarts the service when a configuration file or the service command line changes. |

## Examples

Send a log file to a remote Fluent Bit.

```yaml
---
- hosts: windows
  gather_facts: true
  roles:
    - role: ansible-apps_fluentbit_windows
  vars:
    fluentbit_log_dir: 'C:\fluent-bit\logs'
    fluentbit_buffer_path: 'C:\fluent-bit\storage'
    fluentbit_inputs:
      - name: tail
        tag: app
        path: 'C:\app\logs\*.log'
        db: 'C:\fluent-bit\app.db'
    fluentbit_outputs:
      - name: forward
        match: '*'
        host: logs.example.org
        port: 24224
```

Use hand-written files of conf.d.

```yaml
---
- hosts: windows
  gather_facts: true
  roles:
    - role: ansible-apps_fluentbit_windows
  vars:
    fluentbit_include_d: true
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
