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

Supports Ubuntu (focal, jammy, noble, resolute), Debian (buster, bullseye, bookworm, trixie) and RedHat/Rocky/OracleLinux (8, 9, 10), validated by the shared check.yml distribution assertion, with OS-specific variables loaded via the usual first-found vars/ lookup. tasks/install.yml checks for an existing fluent-bit binary (path depends on fluentbit_install_method), then branches on fluentbit_install_method: "repo" (install_repo.yml) adds the official Fluent Bit apt repository + signing key on Debian-family hosts (via setup-debian.yml) or a dnf/yum repository on RedHat-family hosts (via setup-redhat.yml, also installing openssl explicitly on RedHat 10+), then patches the systemd unit's LimitNOFILE directly and ensures conf.d exists; "build" (install_build.yml) is a from-source build path explicitly marked as not working in defaults/main.yml's comments. Both paths are skipped entirely if the binary already exists, unless fluentbit_install_force is true. Regardless of method, install.yml optionally raises the PAM hard nofile limit for root and/or all users, templates fluent-bit.conf, any conf.d/<name>.conf snippets from fluentbit_extra_confd, and parsers.conf, then starts/enables the service (with retries) when fluentbit_start_service is true.

## Requirements
- community.general collection (pam_limits module) when fluentbit_update_pam_limits is true

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `fluentbit_install_method` | `repo` | Install method: repo (official Fluent Bit apt/yum repository) or build (from-source build — explicitly marked "not working" in defaults/main.yml at the time of writing). |
| `fluentbit_install_force` | `false` | Force install_repo.yml/install_build.yml to run even if the fluent-bit binary already exists. |
| `fluentbit_start_service` | `true` | Start and enable the fluent-bit systemd service after configuration; also gates both the Start/Restart handlers. |

### Build/src path (not currently working)

| Variable | Default | Description |
|----------|---------|--------------|
| `fluentbit_install_dir` | `/opt/fluent-bit` | Install directory checked for an existing binary when fluentbit_install_method is src/build-style. |
| `fluentbit_bin_name` | `fluent-bit` | Binary file name appended to fluentbit_install_dir for the pre-install existence check. |
| `fluentbit_version` | `4.0.4` | Target Fluent Bit version — used both as the repo-method's reference and (commented out in defaults/main.yml) the build-from-source path's archive version. |

### Configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `fluentbit_config_dir` | `/etc/fluent-bit` | Base directory where fluent-bit.conf, parsers.conf and conf.d/*.conf are deployed. |
| `fluentbit_update_pam_limits` | `false` | If true, raises the hard nofile PAM limit (fluentbit_nofile_limit) for both the root domain and the wildcard (*) domain via community.general.pam_limits. |
| `fluentbit_nofile_limit` | `262144` | Value applied to both the systemd unit's LimitNOFILE= (repo method only) and the PAM hard nofile limit when fluentbit_update_pam_limits is true. |
| `fluentbit_log_dir` | `/var/log/fluentbit` | Log directory referenced in the rendered fluent-bit.conf template. |
| `fluentbit_loglevel` | `info` | Fluent Bit SERVICE log verbosity. |
| `fluentbit_http_server` | `Off` | Enables Fluent Bit's built-in HTTP monitoring server (On/Off). |
| `fluentbit_http_bind / fluentbit_http_port` | `0.0.0.0` / `9104` | Listen address/port for the HTTP monitoring server when enabled. |
| `fluentbit_buffer_path` | `/var/lib/fluent-bit/storage/` | Filesystem buffering storage path for the SERVICE section. |
| `fluentbit_buffer_sync / _checksum / _mem_limit` | `normal` / `off` / `128M` | Filesystem buffering tuning: fsync behavior, checksum validation, and in-memory buffer limit. |
| `fluentbit_inputs` | `""` | List of INPUT block dicts (name, alias, tag, path, parser, and any other Fluent Bit input directive) rendered as-is into fluent-bit.conf — empty by default, meaning no input is configured. |
| `fluentbit_filters` | `""` | List of FILTER block dicts (name, match, rules, ...) rendered into fluent-bit.conf. |
| `fluentbit_outputs` | `""` | List of OUTPUT block dicts (name, match, and output-specific directives such as brokers/topics for kafka) rendered into fluent-bit.conf. |
| `fluentbit_parsers` | `""` | List of PARSER block dicts (name, format, regex, time_key, time_format, time_keep, ...) rendered into parsers.conf. |
| `fluentbit_extra_confd` | `[]` | List of {name, content} entries, each rendered as-is to conf.d/<name>.conf — used for raw/custom Fluent Bit configuration blocks not expressible through the structured fluentbit_inputs/_filters/_outputs/_parsers variables. |

fluentbit_repository_key, fluentbit_repository, fluentbit_repository_file and _fluentbit_service_name (vars/main.yml, loaded unconditionally — not OS-specific despite the name): the apt signing key URL, apt repository line (built from ansible_facts.distribution and ansible_distribution_release, Debian-family only — RedHat-family uses a hardcoded yum_repository in setup-redhat.yml instead), its sources.list filename, and the systemd service name (fluent-bit) referenced by all tasks/handlers. _fluentbit_default_version and _fluentbit_release_api_url also live here but are unused by any current task (see Notes).

### Notes

> fluentbit_install_method: build (install_build.yml) is explicitly documented as "not working" directly in defaults/main.yml's inline comment — only repo is a supported/working install method at the time of writing.
>
> _fluentbit_default_version and _fluentbit_release_api_url are defined in vars/main.yml but not referenced by any task in the current repository state — likely leftover scaffolding for a future GitHub-release-based src install, similar to sibling roles (consul_agent, elastic_agent); fluentbit_version itself is also not consumed by install_repo.yml (the repo method installs whatever version the configured repository currently serves, unpinned).
>
> Idempotence on the repo method relies only on a binary-presence stat check (not a version comparison) combined with fluentbit_install_force — once fluent-bit is installed, changing fluentbit_version alone will not trigger an upgrade; apt/dnf's own state: present idempotence is what actually governs re-runs.
>
> The RedHat repo (setup-redhat.yml) is added with gpgcheck: false — no GPG verification of the Fluent Bit RPM repository, unlike the Debian path which does install a signing key (fluentbit_repository_key).
>
> On RedHat major version 10+ specifically, an extra openssl package install is forced — a version-specific workaround for a Fluent Bit RPM dependency gap on that release.
>
> install_repo.yml patches /lib/systemd/system/fluent-bit.service's LimitNOFILE= directly via lineinfile after package install, rather than a systemd drop-in override file — a package upgrade that reinstalls/replaces this unit file could silently revert the patched LimitNOFILE until the next role run.
>
> fluentbit_inputs/_filters/_outputs/_parsers/_extra_confd default to empty string/list — with no further configuration, the role installs and starts Fluent Bit with no inputs/outputs/parsers defined at all, which is a functioning but inert deployment.
>
> Requires community.general (pam_limits) only when fluentbit_update_pam_limits is true, in addition to ansible.builtin — not declared as a dependency in meta/main.yml (dependencies: []).
>

## Generated files layout

```
{{ fluentbit_config_dir }}/fluent-bit.conf
{{ fluentbit_config_dir }}/parsers.conf
{{ fluentbit_config_dir }}/conf.d/<name>.conf   (one per fluentbit_extra_confd entry)
/etc/apt/trusted.gpg.d/fluentbit.asc            (Debian-family, repo method)
/var/cache/ansible/<role_name>   (success run flag, when success_run_flag is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, OS vars loading, install.yml, success run flag) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Stop fluent-bit` | Stops the fluent-bit systemd service — notified before a reconfiguration, ahead of the paired 'Start fluent-bit' handler, whenever fluent-bit.conf, a conf.d/*.conf snippet, or parsers.conf changes. |
| `Start fluent-bit` | Starts the fluent-bit systemd service (with retries), only when fluentbit_start_service is true — notified alongside 'Stop fluent-bit' on configuration changes, effectively producing a restart. |
| `Restart fluent-bit` | Restarts the fluent-bit systemd service, only when fluentbit_start_service is true — defined but not currently notified by any task (Stop+Start is used instead for config changes). |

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
