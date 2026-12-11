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

Installs and configures windows_exporter (Prometheus node_exporter equivalent for Windows) via MSI, either downloaded from the official GitHub release or from a local/pre-staged file, with a broad fixed set of enabled collectors and a configurable listen port.

Declared to support only Windows 2019, like other Windows-only lotusnoir roles (tasks/check.yml is skipped on Windows, so there is no actual runtime OS version validation). tasks/install.yml checks whether windows_exporter_install_dir already exists and, if so, gathers the installed binary's file version via community.windows.win_file_version (for diagnostics/comparison potential — see Notes, it is not currently used to skip reinstallation). It then branches on whether windows_exporter_localmsi_path is empty: if so, it downloads the MSI from windows_exporter_url (with retries) and installs it via msiexec with a long fixed ENABLED_COLLECTORS list, a fixed TEXTFILE_DIR, and the configured LISTEN_PORT; otherwise it copies a local/pre-staged MSI file to the target and installs it the same way. Either path notifies a handler to remove the installer file afterwards.

## Requirements
- community.windows collection (win_file_version module)

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `windows_exporter_version` | `0.22.0` | windows_exporter version used to build windows_exporter_url and the MSI file name referenced by the internet-install msiexec call and the matching handler. |
| `windows_exporter_url` | `https://github.com/prometheus-community/windows_exporter/releases/download/v{{ windows_exporter_version }}/windows_exporter-{{ windows_exporter_version }}-amd64.msi` | Download URL of the official windows_exporter MSI release — hardcoded to the amd64 architecture regardless of the target's actual architecture (win_arch is computed in vars/main.yml but only consumed by the msiexec filename/handler, not by this download URL itself — see Notes). |
| `windows_exporter_localmsi_path` | `""` | If set to a non-empty path, switches the role to the local-install branch: copies this MSI (from the Ansible controller or from the target itself, depending on windows_exporter_msi_remote_src) instead of downloading from windows_exporter_url. |
| `windows_exporter_download_dir` | `C:\Windows\Temp` | Directory on the target where the downloaded/copied MSI is staged before msiexec runs, and from where the installer file is later removed by the handler. |
| `windows_exporter_listen_port` | `9115` | TCP port windows_exporter listens on for Prometheus scraping (LISTEN_PORT msiexec property) — note this differs from node_exporter's conventional 9182 Windows-exporter default port found in some deployments, so scrape configs must match this value explicitly. |
| `windows_exporter_msi_path` | `(undefined)` | Referenced by the local-install branch (win_copy: src) but not declared in defaults/main.yml — must be explicitly set by the caller whenever windows_exporter_localmsi_path is non-empty; likely intended to mirror windows_exporter_localmsi_path itself (see Notes). |
| `windows_exporter_msi_remote_src` | `(undefined)` | Passed as remote_src to the local-install win_copy task, controlling whether windows_exporter_msi_path is read from the Ansible controller (false) or already present on the target (true) — not declared in defaults/main.yml and must be set explicitly when using the local-install path. |

win_arch_map and win_arch (vars/main.yml, unconditional): maps ansible_architecture (32-bit/64-bit) to the amd64/386 suffix used in msiexec's MSI filename and in the installer-removal handlers; windows_exporter_install_dir (vars/main.yml): fixed at C:\Program Files\windows_exporter, used both for the pre-install presence/version check and as the binary path queried for its file version.

### Notes

> tasks/check.yml (the shared distribution-support assertion) is skipped entirely when ansible_os_family == "Windows" — same pattern as other Windows-only lotusnoir roles; the declared Windows 2019 support in meta/main.yml is not actually verified at runtime.
>
> Idempotence is presence-only on the install directory (windows_exporter_install_dir): the role separately gathers the installed binary's file version via win_file_version when already present, but this value (windows_exporter_current_version_output) is never compared against windows_exporter_version or used to branch the install/upgrade logic — it currently has no effect, and re-running the role will always re-execute both the internet-download/local-copy step and the msiexec install step for any host where the install directory already exists but is left unguarded against re-running msiexec (msiexec itself is generally idempotent for an identical installed MSI, but version changes are not explicitly detected/driven by this role).
>
> windows_exporter_url is pinned to amd64 by string interpolation, independent of win_arch (which does correctly map 32-bit/64-bit via win_arch_map) — a 32-bit Windows target would still attempt to download the amd64 MSI from windows_exporter_url, while the msiexec command line and removal handler reference the win_arch-suffixed MSI filename; this mismatch would likely cause the install command to look for a file name that was never actually downloaded under that exact name.
>
> windows_exporter_msi_path and windows_exporter_msi_remote_src are both consumed by the local-install task branch but neither is declared in defaults/main.yml — using windows_exporter_localmsi_path without also explicitly setting these two additional variables will fail with an undefined variable error; this looks like incomplete wiring between windows_exporter_localmsi_path (the documented switch) and the actual variables the local-install block reads.
>
> ENABLED_COLLECTORS is a long fixed string embedded directly in both msiexec invocations (identical in the internet-install and local-install branches) — there is no variable to customize which collectors are enabled; changing the collector list requires editing the task file itself.
>
> No checksum/signature verification is performed on the downloaded MSI from GitHub releases.
>
> Requires community.windows (win_file_version) in addition to ansible.windows — not declared as a dependency in meta/main.yml (dependencies: []).
>

## Generated files layout

```
C:\Program Files\windows_exporter\windows_exporter.exe

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check skipped on Windows, install.yml) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Remove installer package` | Removes the copied local MSI file from windows_exporter_download_dir — notified after a successful local-install msiexec run. |
| `Remove installer msi package` | Removes the downloaded MSI file (windows_exporter-{{ windows_exporter_version }}-{{ win_arch }}.msi) from windows_exporter_download_dir — notified after a successful internet-install msiexec run. |

## Examples

Default behavior: download windows_exporter 0.22.0 from GitHub releases and install it listening on port 9115 with the default broad collector set.

```yaml
---
- hosts: apps_windows_exporter
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_windows_exporter # or lotusnoir.base.apps_windows_exporter
vars: {}

```

Install with a non-default Prometheus scrape port, matching an existing monitoring convention (e.g. 9182).

```yaml
---
- hosts: apps_windows_exporter
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_windows_exporter # or lotusnoir.base.apps_windows_exporter
vars:
    windows_exporter_listen_port: 9182

```

Install from an MSI already staged on the Ansible controller, without internet access from the target (note: windows_exporter_msi_path and windows_exporter_msi_remote_src must both be set explicitly, see Notes).

```yaml
---
- hosts: apps_windows_exporter
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_windows_exporter # or lotusnoir.base.apps_windows_exporter
vars:
    windows_exporter_localmsi_path: "C:\\staging\\windows_exporter-0.22.0-amd64.msi"
    windows_exporter_msi_path: "/opt/offline-packages/windows_exporter-0.22.0-amd64.msi"
    windows_exporter_msi_remote_src: false
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
