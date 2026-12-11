# ansible-apps_nssm_windows

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_nssm_windows-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_nssm_windows)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_nssm_windows.svg)](https://github.com/lotusnoir/ansible-apps_nssm_windows/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_nssm_windows?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_nssm_windows)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_nssm_windows)](https://galaxy.ansible.com/lotusnoir/apps_nssm_windows)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs NSSM (Non-Sucking Service Manager) on Windows: downloads the official release zip, unarchives it, and copies the win64 nssm.exe binary into 'C:\\Windows\\System32' so it is available system-wide as a tool to wrap arbitrary executables as Windows services.

Declared to support only Windows 2019, like other Windows-only lotusnoir roles (tasks/check.yml is skipped on Windows, so there is no actual runtime OS validation). tasks/install.yml checks whether C:\Windows\System32\nssm.exe already exists; if not, it creates a temporary directory (win_tempfile), downloads the NSSM release zip from nssm_zip_url (with retries), unarchives it with community.windows.win_unzip, copies the win64\nssm.exe binary from the extracted nssm-<version> folder into System32, and always cleans up the temporary directory afterwards regardless of success/failure.

## Requirements
- community.windows collection (win_unzip module)

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `nssm_version` | `2.24` | NSSM version to download and install — only the win64 binary from the archive is used, the win32 one is ignored. |
| `nssm_pkg_name` | `nssm-{{ nssm_version }}.zip` | Archive file name downloaded from nssm.cc, derived from nssm_version. |
| `nssm_zip_url` | `https://nssm.cc/release/{{ nssm_pkg_name }}` | Full download URL of the NSSM release archive on the official nssm.cc site. |

None — no vars/ directory and no OS-specific loading; the role targets only Windows and has no conditional variable set.

### Notes

> tasks/check.yml (the distribution assertion shared across Axione/lotusnoir roles) is skipped when ansible_os_family == "Windows" (see other Windows roles' pattern) — the declared Windows 2019 support in meta/main.yml is not actually verified at runtime.
>
> Idempotence is presence-only: the role only checks whether nssm.exe already exists in System32 — it does not compare the installed binary's version against nssm_version, so bumping nssm_version on a host where NSSM is already present will not trigger a re-download/replace.
>
> No checksum/signature verification is performed on the downloaded zip from nssm.cc.
>
> Only the win64 binary is deployed (hardcoded path nssm-{{ nssm_version }}\win64\nssm.exe) — there is no architecture variable and no win32 fallback for 32-bit Windows targets.
>
> Requires community.windows (win_unzip) in addition to ansible.windows — not declared as a dependency in meta/main.yml (dependencies: []).
>
> The always: block unconditionally removes the temporary directory even when the "already installed" check short-circuits the whole block — harmless since win_tempfile/win_file absent on a non-existent path is a no-op, but worth noting it always executes.
>
> No systemd/Windows service is created or managed by this role itself — NSSM is installed purely as a system-wide tool; using it to wrap another application as a service is left entirely to other roles/playbooks (e.g. consul_agent_windows uses a service named Consul-service via NSSM).
>

## Generated files layout

```
C:\Windows\System32\nssm.exe

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check skipped on Windows, install.yml) — no granular tags defined in this role. |

## Examples

Default behavior: install the pinned NSSM 2.24 win64 binary system-wide.

```yaml
---
- hosts: apps_nssm_windows
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_nssm_windows # or lotusnoir.base.apps_nssm_windows
vars: {}

```

Install a different NSSM release.

```yaml
---
- hosts: apps_nssm_windows
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_nssm_windows # or lotusnoir.base.apps_nssm_windows
vars:
    nssm_version: "2.24-101-g897c7ad"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
