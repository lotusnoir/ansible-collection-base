# ansible-apps_fluentbit

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_fluentbit-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_fluentbit)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_fluentbit.svg)](https://github.com/lotusnoir/ansible-apps_fluentbit/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_fluentbit?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_fluentbit)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_fluentbit)](https://galaxy.ansible.com/lotusnoir/apps_fluentbit)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Deploys Fluent Bit as a log forwarder/processor: installs the package from the official Fluent Bit apt/yum repository, templates the main config, parsers and arbitrary conf.d snippets from role variables, tunes the nofile limit, and manages the systemd service.

Adds the official Fluent Bit apt/dnf repository and installs the package when Fluent Bit is not present yet, then manages `fluent-bit.conf`, `parsers.conf`, `conf.d/*.conf`, a systemd override (nofile limit) and the service. A `build` install method exists but does not work.

## Requirements

- community.general collection (pam_limits module) when fluentbit_update_pam_limits is true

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
| `fluentbit_repository` | official URL | Debian family: repository of the packages. |
| `fluentbit_repository_rpm_url` | official URL | RedHat family: repository of the packages. |
| `fluentbit_repository_key` | official URL | Key of the repository. |
| `fluentbit_dl_url` | official URL | Source archive (`fluentbit_install_method: build`). |
| `fluentbit_install_origin` | `internet` | `internet`: download, `local`: copy the file from the controller. |
| `fluentbit_local_files` | see defaults | Source archive on the controller, used when `fluentbit_install_origin` is `local`. Its checksum is not verified. |

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `fluentbit_install_method` | `repo` | Install method: repo (official Fluent Bit apt/yum repository) or build (from-source build — explicitly marked "not working" in defaults/main.yml at the time of writing). |
| `fluentbit_install_force` | `false` | Force install_repo.yml/install_build.yml to run even if the fluent-bit binary already exists. |
| `fluentbit_start_service` | `true` | Start and enable the fluent-bit systemd service after configuration; also gates its restart. |

### Build/src path (not currently working)

| Variable | Default | Description |
|----------|---------|--------------|
| `fluentbit_install_dir` | `/opt/fluent-bit` | Install directory of the build method. |
| `fluentbit_bin_name` | `fluent-bit` | Binary file name of the build method. |
| `fluentbit_version` | `5.2.2` | Version of the build method. **No effect with the repo method**, which installs the version served by the repository. |

### Configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `fluentbit_config_dir` | `/etc/fluent-bit` | Base directory where fluent-bit.conf, parsers.conf and conf.d/*.conf are deployed. |
| `fluentbit_update_pam_limits` | `false` | If true, raises the hard nofile PAM limit (fluentbit_nofile_limit) for both the root domain and the wildcard (*) domain via community.general.pam_limits. |
| `fluentbit_nofile_limit` | `262144` | Value applied to both the LimitNOFILE= systemd override (repo method only) and the PAM hard nofile limit when fluentbit_update_pam_limits is true. |
| `fluentbit_log_dir` | `/var/log/fluentbit` | Directory of the Fluent Bit log file, created by the role (group adm). |
| `fluentbit_loglevel` | `info` | Fluent Bit SERVICE log verbosity. |
| `fluentbit_http_server` | `Off` | Enables Fluent Bit's built-in HTTP monitoring server (On/Off). |
| `fluentbit_http_bind / fluentbit_http_port` | `0.0.0.0` / `9104` | Listen address/port for the HTTP monitoring server when enabled. |
| `fluentbit_buffer_path` | `/var/lib/fluent-bit/storage/` | Filesystem buffering storage path for the SERVICE section. |
| `fluentbit_buffer_sync / _checksum / _mem_limit` | `normal` / `off` / `128M` | Filesystem buffering tuning: fsync behavior, checksum validation, and in-memory buffer limit. |
| `fluentbit_inputs` | `""` | List of [INPUT] sections. Supported keys: name, path, listen, port, mode, storage_type, parser, alias, tag, path_key, db, db_locking, scrape_interval, buffer_chunk_size, buffer_max_size, refresh_interval, ignore_older, mem_buf_limit. **Any other key is ignored**: use fluentbit_extra_confd. |
| `fluentbit_filters` | `""` | List of [FILTER] sections. Supported keys: name, match (both required), alias, record, regex, rules (list of raw lines). **Any other key is ignored**: use fluentbit_extra_confd. |
| `fluentbit_outputs` | `""` | List of [OUTPUT] sections. Supported keys: name, alias, match, match_regex, brokers, topics, timestamp_format, host, port, storage_total_limit_size, retry_limit. **Any other key is ignored**: use fluentbit_extra_confd. |
| `fluentbit_parsers` | `""` | List of [PARSER] sections. Supported keys: name, format (both required), regex, time_key, time_format, time_keep. **Any other key is ignored**: use fluentbit_extra_confd. |
| `fluentbit_extra_confd` | `[]` | List of {name, content} entries, each rendered as-is to conf.d/<name>.conf — used for raw/custom Fluent Bit configuration blocks not expressible through the structured fluentbit_inputs/_filters/_outputs/_parsers variables. |

Internal variables (`vars/main.yml`): `fluentbit_repository`, `fluentbit_repository_key`, `fluentbit_repository_file` (apt repository) and `_fluentbit_service_name`.

### Notes

> The configuration is checked with `fluent-bit --dry-run` before the service is restarted: if it is invalid, the previous files are restored and the role fails.
>
> Fluent Bit is not upgraded by the role once installed: use apt/dnf. `fluentbit_install_force: true` only re-applies the repository configuration.
>
> On hosts installed by a previous version of the role, the apt key trusted for every repository (/etc/apt/trusted.gpg.d/fluentbit.asc) and the RPM repository without signature check are only fixed by a run with `fluentbit_install_force: true`.
>
> fluent-bit.conf and conf.d/*.conf can hold credentials: they are readable by root only (0640) and hidden from `--diff`.
>
> Files removed from fluentbit_extra_confd are not deleted from the host.
>
> Without inputs and outputs (default), Fluent Bit runs but does nothing.
>

## Generated files layout

```text
{{ fluentbit_config_dir }}/fluent-bit.conf
{{ fluentbit_config_dir }}/parsers.conf
{{ fluentbit_config_dir }}/conf.d/<name>.conf   (one per fluentbit_extra_confd entry)
/etc/systemd/system/fluent-bit.service.d/ansible.conf
/etc/apt/keyrings/fluentbit.asc                 (Debian family)
/etc/apt/sources.list.d/fluentbit.list or /etc/yum.repos.d/fluent-bit.repo
/var/cache/ansible/<role_name>   (success run flag, when success_run_flag is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml, success run flag) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart fluent-bit` | Reloads systemd and restarts the service, when fluentbit_start_service is true — notified by configuration and systemd override changes. |

## Examples

Default behavior: install Fluent Bit from the official repository and start the service, with no inputs/outputs/parsers configured yet.

```yaml
---
- hosts: apps_fluentbit
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_fluentbit # or lotusnoir.base.apps_fluentbit
  vars: {}
```

Tail a syslog-style file, tag it, and forward it to a Kafka topic, with a custom syslog parser.

```yaml
---
- hosts: apps_fluentbit
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_fluentbit # or lotusnoir.base.apps_fluentbit
  vars:
    fluentbit_inputs:
      - name: tail
        alias: syslog
        tag: syslog
        path: /var/log/syslog
        db: /var/log/syslog.db
        parser: syslog
    fluentbit_parsers:
      - name: syslog
        format: regex
        regex: '^(?<register_time>[^ ]*) (?<source>[^ ]*) (?<level>[^ ]*) *(?<message>.*)$'
        time_key: time
        time_format: '%Y-%m-%dT%H:%M:%S %z'
        time_keep: "on"
    fluentbit_outputs:
      - name: kafka
        alias: Kafka_syslog
        match: syslog
        brokers: kafka-01.example.com:9092
        topics: syslog_vms
        timestamp_format: iso8601
```

Raise the nofile limit for root/PAM and add a raw custom conf.d snippet tailing PostgreSQL logs.

```yaml
---
- hosts: apps_fluentbit
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_fluentbit # or lotusnoir.base.apps_fluentbit
  vars:
    fluentbit_update_pam_limits: true
    fluentbit_nofile_limit: "262144"
    fluentbit_extra_confd:
      - name: postgresql
        content: |
          [INPUT]
              Name tail
              Path /var/log/postgresql/*.log
              Parser none
              Tag postgres
              Path_Key logfile
              DB /etc/fluent-bit/postgres.db
              DB.locking True
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
