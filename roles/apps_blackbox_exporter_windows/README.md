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

Installs and configures Prometheus Blackbox Exporter on Windows: downloads a release zip from GitHub, installs the binary under a dedicated directory, deploys the `blackbox.yml` probe modules configuration, and registers/starts it as a Windows service via NSSM.

Declared to support only Windows 2019 (galaxy_info.platforms), and tasks/install.yml hard-asserts `ansible_facts.os_family == "Windows"` before doing anything. Downloads the release zip for `blackbox_exporter_version` from the official GitHub releases (`prometheus/blackbox_exporter`), extracts `blackbox_exporter.exe` into `blackbox_exporter_install_dir`, deploys `blackbox.yml` (probe modules, rendered from `blackbox_exporter_configuration_modules` via `to_nice_yaml`), and creates/starts a Windows service through NSSM (`community.windows.win_nssm`), pointing at the config file and `blackbox_exporter_listen_address`.

## Requirements

none

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `blackbox_exporter_version` | `0.27.0` | Release version downloaded from GitHub — used to build both the archive file name and the download URL. |
| `blackbox_exporter_install_dir` | `C:\blackbox_exporter` | Directory where the zip is downloaded/extracted and where blackbox_exporter.exe and blackbox.yml end up. |
| `blackbox_exporter_file` | `blackbox_exporter-{{ blackbox_exporter_version }}.windows-amd64.zip` | Release archive file name, derived from blackbox_exporter_version — override directly for a non-standard naming. |
| `blackbox_exporter_download_url` | GitHub release URL for the given blackbox_exporter_version/blackbox_exporter_file | Full download URL for the release zip. |

### Service

| Variable | Default | Description |
|----------|---------|--------------|
| `blackbox_exporter_service_name` | `blackbox-exporter` | Name used by the 'Restart blackbox exporter' handler (ansible.windows.win_service) — note the NSSM service creation task hardcodes the literal name `blackbox-exporter` instead of reusing this variable (see Notes). |
| `blackbox_exporter_listen_address` | `0.0.0.0:9103` | Address:port passed to the exporter via --web.listen-address, through the NSSM service arguments. |

### Configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `blackbox_exporter_configuration_modules` | a single `http_2xx` module (prober http, 5s timeout, GET, no restricted valid_status_codes) — see defaults/main.yml | Dict of probe module definitions, rendered as-is (to_nice_yaml) under the `modules:` key of blackbox.yml — add/override keys to declare additional probe modules (tcp, icmp, dns, grpc...). |

None — all OS-specific behavior is resolved through the first-found OS vars files in `vars/` (`<distribution>-<version>.yml`, `<distribution>-<major_version>.yml`, `<os_family>-<major_version>.yml`, `<distribution>.yml`, `<os_family>.yml`), loaded only if a matching file exists — though in practice this role only supports Windows and has no vars/ directory in the current repository state.

### Notes

> tasks/check.yml (the distribution-support assertion shared with other Axione/lotusnoir roles) is explicitly skipped when ansible_os_family == "Windows" (see tasks/main.yml) — Windows support validation relies solely on the hard assert in install.yml, not on galaxy_info.platforms.
>
> No re-run/idempotence guard on the install itself: every run re-downloads the zip, re-extracts it, and re-copies the .exe, regardless of whether blackbox_exporter_version already matches what's installed — unlike other Axione roles (e.g. consul_agent, aide) there is no stat/version check or *_install_force variable here.
>
> The NSSM service creation task hardcodes the service name 'blackbox-exporter' directly instead of referencing blackbox_exporter_service_name — changing blackbox_exporter_service_name only affects the 'Restart blackbox exporter' handler's target, not the actual service name created by win_nssm. Keep this variable at its default to avoid a mismatch.
>
> No signature/checksum verification is performed on the downloaded GitHub release zip.
>
> molecule/default and molecule/all both run on Debian/Linux-family docker images (lotusnoir/ansible_molecule_test_images), not Windows — CI testing for this role's actual target platform (Windows 2019) does not appear exercised by the current molecule scenarios in this repository state.
>
> Requires the `community.windows` collection (win_unzip, win_nssm) and `ansible.windows` (win_file, win_get_url, win_copy, win_template, win_service) in addition to ansible.builtin — not declared as a dependency in meta/main.yml (dependencies: []).
>

## Generated files layout

```
{{ blackbox_exporter_install_dir }}\blackbox_exporter.exe
{{ blackbox_exporter_install_dir }}\blackbox.yml
/var/cache/ansible/<role_name>   (success run flag, when success_run_flag is true — Debian/RedHat control path only, not applicable on the Windows target itself)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (OS vars loading, install.yml, success run flag) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart blackbox exporter` | Restarts the blackbox-exporter Windows service (ansible.windows.win_service) — notified when blackbox.yml is templated/changed. |

## Examples

Default behavior: install Blackbox Exporter 0.27.0 with a single http_2xx probe module, listening on 0.0.0.0:9103.

```yaml
---
- hosts: apps_blackbox_exporter_windows
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_blackbox_exporter_windows # or lotusnoir.base.apps_blackbox_exporter_windows
vars: {}

```

Override the probe modules with http_2xx (custom status codes) and a tcp_connect module, and bind on a specific address/port.

```yaml
---
- hosts: apps_blackbox_exporter_windows
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_blackbox_exporter_windows # or lotusnoir.base.apps_blackbox_exporter_windows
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

Pin a specific Blackbox Exporter release instead of the role default.

```yaml
---
- hosts: apps_blackbox_exporter_windows
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_blackbox_exporter_windows # or lotusnoir.base.apps_blackbox_exporter_windows
vars:
    blackbox_exporter_version: "0.25.0"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
