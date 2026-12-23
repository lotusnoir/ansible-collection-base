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

Installs VMware Tools on Windows virtual machines and configures the network adapters reported to vSphere.

On VMware virtual machines only, installs VMware Tools silently when they are missing (all features except shared folders), then finds the network adapter of the primary subnet and deploys `tools.conf`.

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
| `vmwaretools_install_origin` | `internet` | `internet`: download, `local`: copy the file from the controller. |
| `vmwaretools_local_files` | see defaults | File on the controller, used when `vmwaretools_install_origin` is `local`. Its checksum is not verified. |

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `vmwaretools_download_url` | VMware Tools 11.1.1 (x64) | URL of the installer, see <https://packages.vmware.com/tools/releases/>. |

### Configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `vmwaretools_primary_int_subnet` | `172.` | Text searched in the IPv4 addresses to find the primary adapter. It can match anywhere in the address (`172.` also matches `10.172.0.1`), and the last matching adapter is used. |
| `wmwaretools_config` | `[guestinfo]` with `exclude-nics` and `primary-nics` | Content of `tools.conf`: one key per section, holding its options. Options with an empty value are left out. The name really starts with `wmware`, as in the Linux role. |

The fact `private_interface` holds the name of the adapter found, or an empty string.

### Notes

> Installed VMware Tools are never upgraded: changing `vmwaretools_download_url` has no effect on them.
>
> The installer may need a reboot, which is left to the caller.
>
> The installer is not checked: VMware publishes no checksum next to it.
>
> Nothing is done on a machine which is not a VMware guest. The role needs the facts `virtual` and `interfaces`.
>
> Any Windows release is accepted (only 2019 is declared), other systems skip the role. The role needs the facts `distribution` and `os_family`.
>
> Not covered by CI: the Molecule scenarios run on Linux, where the role is skipped.
>

## Generated files layout

```text
C:\Program Files\VMware\VMware Tools\
C:\ProgramData\VMware\VMware Tools\tools.conf

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart vmwaretools windows` | Restarts the `VMTools` service when `tools.conf` changes. |

## Examples

Install VMware Tools and declare the adapter in 172.x as primary.

```yaml
---
- hosts: windows
  gather_facts: true
  roles:
    - role: ansible-apps_vmwaretools_windows
```

Primary adapter in another subnet.

```yaml
---
- hosts: windows
  gather_facts: true
  roles:
    - role: ansible-apps_vmwaretools_windows
  vars:
    vmwaretools_primary_int_subnet: "10.20."
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
