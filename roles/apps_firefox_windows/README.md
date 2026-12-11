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

Installs Mozilla Firefox on Windows: downloads a localized MSI from the official Mozilla CDN, extracts the MSI ProductCode via the Windows Installer COM API, and installs it idempotently through win_package.

Declared to support only Windows 2019 (galaxy_info.platforms). As with other Windows-only Axione/lotusnoir roles, tasks/check.yml (the shared distribution-support assertion) is explicitly skipped when ansible_os_family == "Windows" — there is no actual runtime validation of the target OS. tasks/install.yml first checks whether C:\Program Files\Mozilla Firefox\firefox.exe already exists; if not, it creates a temp directory, downloads the MSI from firefox_url, uses a PowerShell script (WindowsInstaller.Installer COM object) to read the ProductCode property directly from the downloaded MSI's embedded database, installs it via ansible.windows.win_package using that extracted product_id, then removes the temp directory.

## Requirements

none

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `firefox_url` | `https://download-installer.cdn.mozilla.net/pub/firefox/releases/146.0.1/win64/fr/Firefox%20Setup%20146.0.1.msi` | Full download URL of the Firefox MSI installer — version, architecture (win64) and locale (fr) are all baked into this single URL rather than being separate variables; override the whole URL to change version, architecture or locale. |

None — the role has a single variable (firefox_url), no vars/ directory and no OS-specific loading (Windows-only role).

### Notes

> tasks/check.yml (the distribution-support assertion shared with other Axione/lotusnoir roles) is skipped entirely when ansible_os_family == "Windows" (see tasks/main.yml) — there is no actual runtime validation that the target is Windows 2019 specifically.
>
> firefox_url bundles version, architecture and locale into a single hardcoded URL (146.0.1, win64, fr) — there is no firefox_version/firefox_arch/firefox_locale variable; bumping the version or switching locale/architecture requires overriding the entire URL.
>
> Idempotence is presence-only: install.yml only checks whether firefox.exe already exists (win_stat) — it does not compare the installed version against firefox_url's version, so bumping firefox_url on a host where Firefox is already installed will not trigger a reinstall/upgrade.
>
> The ProductCode is extracted dynamically from the downloaded MSI itself via a PowerShell COM call (WindowsInstaller.Installer) rather than being hardcoded — this makes the role resilient to Mozilla changing ProductCodes between releases, as long as firefox_url is updated.
>
> No signature/checksum verification is performed on the downloaded MSI from Mozilla's CDN.
>
> No systemd/Windows service is managed by this role — Firefox is a desktop application, not a background service, so there is no handler and no start/enable step.
>
> Requires ansible.windows (win_stat, win_file, win_get_url, win_shell, win_package) — not declared as a dependency in meta/main.yml (dependencies: []).
>
> molecule/default likely runs on Debian/Linux-family docker images (consistent with sibling Windows-only roles in this namespace), not Windows — CI testing for this role's actual target platform does not appear exercised in that case.
>

## Generated files layout

```
C:\Program Files\Mozilla Firefox\firefox.exe

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check skipped on Windows, OS vars loading, install.yml, success run flag) — no granular tags defined in this role. |

## Examples

Default behavior: install the pinned French win64 Firefox 146.0.1 release from the official Mozilla CDN.

```yaml
---
- hosts: apps_firefox_windows
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_firefox_windows # or lotusnoir.base.apps_firefox_windows
vars: {}

```

Install a different version/locale/architecture by overriding the full download URL.

```yaml
---
- hosts: apps_firefox_windows
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_firefox_windows # or lotusnoir.base.apps_firefox_windows
vars:
    firefox_url: "https://download-installer.cdn.mozilla.net/pub/firefox/releases/145.0/win64/en-US/Firefox%20Setup%20145.0.msi"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
