# ansible-apps_vmwaretools

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_vmwaretools-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_vmwaretools)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_vmwaretools.svg)](https://github.com/lotusnoir/ansible-apps_vmwaretools/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_vmwaretools?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_vmwaretools)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_vmwaretools)](https://galaxy.ansible.com/lotusnoir/apps_vmwaretools)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs open-vm-tools on Linux VMware guests, configures it (`/etc/vmware-tools/tools.conf`) with the primary network interface found from its IP address, and enables the service.

The role does nothing on hosts which are not VMware guests (`ansible_virtualization_type`): it can be applied to a mixed inventory.

## Requirements

none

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

### Configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `vmwaretools_primary_int_subnet` | `172.` | Beginning (or regex) of the IPv4 address of the primary interface. The first matching interface, in alphabetical order, is stored in `private_interface`; `lo`, `docker*`, `br-*` and `veth*` are ignored. |
| `wmwaretools_config` | see `defaults/main.yml` | Content of `tools.conf`: one dictionary per section. Empty values are not rendered. Set it to `{}` to leave the file unmanaged. The name is misspelled (`wm` instead of `vm`), and kept for compatibility. |

Internal variables: `_vmwaretools_pkg` (`vars/main.yml`) and `_vmwaretools_svc_name` (`vars/<os_family>.yml`: `open-vm-tools` on Debian family, `vmtoolsd` on RedHat family).

### Notes

> When no interface matches `vmwaretools_primary_int_subnet`, `private_interface` keeps the value given in the inventory, if any; otherwise `primary-nics` is not rendered and open-vm-tools uses its own order.
>
> `disable-ipv6` (`guestinfo`) and `log.level` (`logging`), set by default, are not in the options documented by open-vm-tools: the level of the daemon is `vmtoolsd.level`.
>
> Molecule simulates a VMware guest and replaces the daemon by a placeholder: the package, the configuration and the service unit are tested, not the dialogue with the hypervisor.
>

## Generated files layout

```text
/etc/vmware-tools/tools.conf   (when wmwaretools_config is not empty)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart open-vm-tools` | Restarts open-vm-tools when tools.conf changes. |

## Examples

Default behavior: install open-vm-tools, auto-detect the 172.x primary interface, and apply default guestinfo/logging settings — a no-op on non-VMware hosts.

```yaml
---
- hosts: apps_vmwaretools
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_vmwaretools # or lotusnoir.base.apps_vmwaretools
  vars: {}
```

Match the management network on a different subnet and exclude additional virtual interfaces from guestinfo reporting.

```yaml
---
- hosts: apps_vmwaretools
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_vmwaretools # or lotusnoir.base.apps_vmwaretools
  vars:
    vmwaretools_primary_int_subnet: "10.20."
    wmwaretools_config:
      guestinfo:
        exclude-nics: "docker*,br-*,veth*,lo*,tun*"
        primary-nics: "{{ private_interface }}"
        disable-ipv6: true
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
