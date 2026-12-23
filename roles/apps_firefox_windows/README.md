# ansible-apps_firefox_windows

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_firefox_windows-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_firefox_windows)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_firefox_windows.svg)](https://github.com/lotusnoir/ansible-apps_firefox_windows/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_firefox_windows?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_firefox_windows)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_firefox_windows)](https://galaxy.ansible.com/lotusnoir/apps_firefox_windows)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs Mozilla Firefox on Windows from the MSI published by Mozilla.

Downloads the MSI given by `firefox_url`, checks its SHA256 and installs it when Firefox is missing or older than the version found in the URL.

## Requirements

- Collections `ansible.windows` and `community.windows`

## Supported platforms

| OS | Versions |
|----|----------|
| Windows | 2019 |

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Source of the files

| Variable | Default | Description |
|----------|---------|--------------|
| `firefox_install_origin` | `internet` | `internet`: download, `local`: copy the file from the controller. |
| `firefox_local_files` | see defaults | File on the controller, used when `firefox_install_origin` is `local`. Its checksum is not verified. |

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `firefox_url` | Firefox 146.0.1, win64, fr | URL of the MSI: version, architecture and locale are all part of it. |

Internal variables (`vars/main.yml`): version, checksum list and file name are deduced from `firefox_url`.

### Notes

> Firefox updates itself: a version newer than the one of `firefox_url` is kept.
>
> The version and the checksum list (`SHA256SUMS`) are deduced from the Mozilla layout `.../releases/<version>/<platform>/<locale>/<file>`. With any other URL the file is not checked, and an installed Firefox is never upgraded.
>
> A mirror using the same layout must also provide `releases/<version>/SHA256SUMS`.
>
> Any Windows release is accepted (only 2019 is declared), other systems skip the role. The role needs the facts `distribution` and `os_family`.
>
> Not covered by CI: the Molecule scenarios run on Linux, where the role is skipped.
>

## Generated files layout

```text
C:\Program Files\Mozilla Firefox\firefox.exe

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml) — no granular tags defined in this role. |

## Examples

Install the default release.

```yaml
---
- hosts: windows
  gather_facts: true
  roles:
    - role: ansible-apps_firefox_windows
```

Install another version and locale.

```yaml
---
- hosts: windows
  gather_facts: true
  roles:
    - role: ansible-apps_firefox_windows
  vars:
    firefox_url: "https://download-installer.cdn.mozilla.net/pub/firefox/releases/145.0/win64/en-US/Firefox%20Setup%20145.0.msi"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
