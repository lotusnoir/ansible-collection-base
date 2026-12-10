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

Deploys conntrack_exporter (Prometheus exporter for Linux conntrack table / netfilter events) by downloading a single static binary release from GitHub (hiveco/conntrack_exporter), installing the OS-specific libnetfilter-conntrack library dependency, and running it as a systemd service.

Supports Ubuntu (focal, jammy, noble, resolute), Debian (buster, bullseye, bookworm, trixie), Rocky/OracleLinux/RedHat (8, 9, 10). Installs the OS-specific libnetfilter-conntrack runtime library (`libnetfilter-conntrack-dev` on Debian-family, `libnetfilter_conntrack` on RedHat-family, via `vars/<os_family>.yml`) unconditionally on every run, then downloads a single static `conntrack_exporter-amd64-linux` binary for `conntrack_exporter_version` from GitHub releases and installs it to `conntrack_exporter_install_dir` — skipped if the binary is already present, unless `conntrack_exporter_force_install` is true (no version comparison: presence alone gates re-download). Deploys a systemd unit and starts/enables the service unconditionally on every run.

## Requirements

none

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Binary install

| Variable | Default | Description |
|----------|---------|--------------|
| `conntrack_exporter_version` | `0.3.1` | Release version downloaded from GitHub (hiveco/conntrack_exporter) — used to build the download URL. |
| `conntrack_exporter_url` | `https://github.com/hiveco/conntrack_exporter/releases/download/v{{ conntrack_exporter_version }}/conntrack_exporter-amd64-linux` | Full download URL for the static binary — amd64 only, no arch detection. |
| `conntrack_exporter_install_dir` | `/usr/local/bin` | Directory where the conntrack_exporter binary is installed/expected, and referenced in the systemd ExecStart line. |
| `conntrack_exporter_force_install` | `false` | If true, forces the download/copy block to run even if the binary is already present at conntrack_exporter_install_dir — there is no version comparison, only a presence check, so this is the only way to force an upgrade. |

### Systemd / exporter options

| Variable | Default | Description |
|----------|---------|--------------|
| `conntrack_exporter_listen_port` | `9318` | --listen-port argument. |
| `conntrack_exporter_bind_address` | `0.0.0.0` | --bind-address argument. |
| `conntrack_exporter_listen_path` | `/metrics` | --listen-path argument, metrics HTTP endpoint path. |
| `conntrack_exporter_ignore_hosts` | `""` | --ignore-hosts argument, passed as-is (empty by default) — hosts/CIDRs to exclude from conntrack event tracking. |
| `conntrack_exporter_log_event` | `false` | If true, adds --log-events --log-events-format {{ conntrack_exporter_log_format }} to the command line, enabling per-connection event logging. |
| `conntrack_exporter_log_format` | `netfilter` | Format used for --log-events-format when conntrack_exporter_log_event is true. |
| `conntrack_exporter_debug` | `false` | If true, adds --debug to the command line. |

__conntrack_exporter_requirements (vars/debian.yml, vars/redhat.yml, internal): OS-family-specific package name for the netfilter-conntrack runtime library, loaded via the first-found OS vars mechanism (`<distribution>-<version>.yml`, `<distribution>-<major_version>.yml`, `<os_family>-<major_version>.yml`, `<distribution>.yml`, `<os_family>.yml`). Not meant to be overridden directly.

### Notes

> Install is gated on binary presence only (stat check), not on conntrack_exporter_version matching an installed version — unlike e.g. consul_agent or aide in this collection, upgrading conntrack_exporter_version alone will not trigger a re-download; conntrack_exporter_force_install must be set to true explicitly.
>
> The download URL (conntrack_exporter_url) is hardcoded to the amd64-linux build with no architecture detection — this role will silently fetch the wrong/non-existent binary on non-amd64 hosts (e.g. arm64) unless conntrack_exporter_url is overridden manually.
>
> The dependency package install (`__conntrack_exporter_requirements`) runs unconditionally on every single play run, with retries (12 attempts, 10s delay) to absorb transient repository/network issues — it is not gated behind the binary-presence check like the download/copy step is.
>
> The systemd unit template and service start/enable (state: started, enabled: true, daemon_reload: true) also run unconditionally on every play run, regardless of whether the binary was just (re)installed or already present — the role is therefore not strictly a no-op on repeated runs at the task-result level, though the systemd/service modules themselves keep it idempotent (no real changes reported when nothing changed).
>
> No GPG/signature/checksum verification is performed on the downloaded GitHub release binary.
>
> conntrack_exporter_ignore_hosts defaults to an empty string but is still always passed as a bare `--ignore-hosts` argument with nothing after it in the systemd ExecStart line — verify this doesn't make the exporter's argument parser choke on an empty value before relying on the default in production.
>
> meta/main.yml has a typo in galaxy_tags ('prometheurs' instead of 'prometheus') — cosmetic only, does not affect role behavior.
>

## Generated files layout

```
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
| `Restart conntrack_exporter` | Restarts the conntrack_exporter service — notified when the systemd unit file is templated/changed. |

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

Pin a specific version and force re-download/reinstall even if a binary is already present (e.g. to roll back or force-refresh after a corrupted install).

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

Exclude a set of hosts/CIDRs from conntrack event tracking.

```yaml
---
- hosts: apps_conntrack_exporter
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_conntrack_exporter # or lotusnoir.base.apps_conntrack_exporter
vars:
    conntrack_exporter_ignore_hosts: "127.0.0.1,10.0.0.0/8"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
