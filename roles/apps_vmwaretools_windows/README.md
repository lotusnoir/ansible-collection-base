# ansible-apps_vmwaretools_windows

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_vmwaretools_windows-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_vmwaretools_windows)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_vmwaretools_windows.svg)](https://github.com/lotusnoir/ansible-apps_vmwaretools_windows/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_vmwaretools_windows?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_vmwaretools_windows)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_vmwaretools_windows)](https://galaxy.ansible.com/lotusnoir/apps_vmwaretools_windows)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs and configures VMware Tools on Windows VMware guests: downloads and silently installs the official VMware Tools exe if not already present, then auto-detects the primary network adapter by subnet match and templates tools.conf.

Declared to support only Windows 2019, like other Windows-only lotusnoir roles (tasks/check.yml is skipped on Windows, so there is no actual runtime OS version validation). tasks/install.yml checks whether vmtoolsd.exe already exists under Program Files and also captures its reported version via --version (for diagnostics only — see Notes), and if not installed, downloads a hardcoded VMware Tools release exe directly from packages.vmware.com and runs it silently (/S /v "/qn REBOOT=R ADDLOCAL=ALL REMOVE=Hgfs" — installing everything except the Hgfs/shared-folders feature). It then always imports configure.yml, which — only when ansible_virtualization_type == "VMware" — auto-detects private_interface by matching vmwaretools_primary_int_subnet against each Windows network adapter's IPv4 address and templates tools.conf under ProgramData.

## Requirements

none

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Install (currently unused placeholders)

| Variable | Default | Description |
|----------|---------|--------------|
| `(none active)` | n/a | defaults/main.yml contains three commented-out variables (wmwaretools_version, wmwaretools_package_name, wmwaretools_download_url) hinting at a planned configurable-version download mechanism modeled after windows_exporter — none of them are active; the actual install task uses a single fully hardcoded URL and filename instead (see Notes). |

### Configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `vmwaretools_primary_int_subnet` | `172.` | Substring matched against each Windows network adapter's IPv4 address to auto-select the guestinfo primary-nics value — same simple string-containment logic as the Linux sibling role. |
| `wmwaretools_config` | see defaults (nested dict) | Rendered as-is into tools.conf — ships with [guestinfo] only by default (exclude-nics: docker*,br-*,veth*,lo*,vEthernet* — note the extra vEthernet* pattern specific to the Windows/Hyper-V-adjacent virtual adapters compared to the Linux role; primary-nics: {{ private_interface }}); note the variable name is missing the leading 'v' of 'vmwaretools', consistent with the Linux sibling role. |

None — no vars/ directory; the only internal state is the private_interface fact computed at runtime inside configure.yml.

### Notes

> tasks/check.yml (the shared distribution-support assertion) is skipped entirely when ansible_os_family == "Windows" (same pattern as other Windows-only lotusnoir roles) — there is no actual runtime validation that the target is Windows 2019 specifically.
>
> The download URL and installer filename (VMware-tools-11.1.1-16303738-x86_64.exe) are fully hardcoded in tasks/install.yml rather than built from a version variable — the three commented-out defaults (wmwaretools_version/_package_name/_download_url) suggest an intended but never-wired-up configurable mechanism; bumping the VMware Tools version currently requires editing the task file itself, not overriding a variable.
>
> Idempotence is presence-only: the role only checks whether vmtoolsd.exe exists — it separately queries the installed version via --version (_vmwaretools_version_check) but this result is captured and never compared against anything or used to decide whether to reinstall; it appears to be diagnostic/debug output left in place rather than active logic.
>
> No checksum/signature verification is performed on the downloaded exe from packages.vmware.com.
>
> The silent-install arguments explicitly exclude the Hgfs feature (REMOVE=Hgfs) — host/guest shared folders are deliberately not installed; this is a design choice, not an omission, consistent with typical server-oriented VMware Tools deployments.
>
> configure.yml's interface-detection task uses item.connection_name directly as private_interface — unlike the Linux role, which derives the interface device name from the matched ansible_<if> fact key — reflecting Windows network adapters being addressed by connection name rather than a device/interface name.
>
> wmwaretools_config/vmwaretools_primary_int_subnet share the same naming quirk (missing leading 'v') as the Linux sibling role — kept for consistency/backward compatibility across both role variants rather than a one-off typo.
>
> tools.conf is only templated (and the Restart vmwaretools windows handler only notified) when wmwaretools_config is defined and non-empty, and only when ansible_virtualization_type == VMware — on a non-VMware Windows host, configure.yml's block is skipped entirely after VMware Tools has already been installed by install.yml.
>
> No external collection dependency beyond ansible.windows — meta/main.yml declares dependencies: [].
>

## Generated files layout

```
C:\Program Files\VMware\VMware Tools\vmtoolsd.exe
C:\ProgramData\VMware\VMware Tools\tools.conf   (only when wmwaretools_config is set and ansible_virtualization_type == VMware)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check skipped on Windows, install.yml, configure.yml) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart vmwaretools windows` | Restarts the VMTools Windows service — notified when tools.conf is templated; skipped entirely in check mode (when: not ansible_check_mode). |

## Examples

Default behavior: install the pinned VMware Tools 11.1.1 release, auto-detect the 172.x primary adapter, and apply default guestinfo settings — configure.yml is a no-op on non-VMware hosts.

```yaml
---
- hosts: apps_vmwaretools_windows
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_vmwaretools_windows # or lotusnoir.base.apps_vmwaretools_windows
vars: {}

```

Match the management network on a different subnet pattern for guestinfo primary-nics detection.

```yaml
---
- hosts: apps_vmwaretools_windows
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_vmwaretools_windows # or lotusnoir.base.apps_vmwaretools_windows
vars:
    vmwaretools_primary_int_subnet: "10.20."
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
