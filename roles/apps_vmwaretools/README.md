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

Installs and configures open-vm-tools on Linux VMware guests: installs the OS-appropriate package, auto-detects the primary network interface by matching a subnet pattern against discovered facts, and templates tools.conf — all gated behind a runtime check that the host is actually running under VMware.

Supports Ubuntu (focal, jammy, noble, resolute), Debian (buster, bullseye, bookworm, trixie) and RedHat/Rocky/OracleLinux (8, 9, 10), validated by the shared check.yml distribution assertion. The entire install block (tasks/install.yml) is itself gated by ansible_virtualization_type == "VMware" — on a non-VMware host, the role becomes a no-op after the OS check. When running on VMware, it installs _vmwaretools_pkg (open-vm-tools, same package name across all supported OS families), auto-detects private_interface by scanning ansible_interfaces for one whose IPv4 address contains vmwaretools_primary_int_subnet, creates /etc/vmware-tools/, and templates tools.conf from wmwaretools_config (note the variable's own typo — missing the leading 'v' — kept as-is for backward compatibility) only if it is defined and non-empty.

## Requirements

none

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `vmwaretools_primary_int_subnet` | `172.` | Substring matched against each discovered interface's IPv4 address to auto-select the guestinfo primary-nics value — a simple string containment check, not a proper CIDR match (see Notes). |
| `wmwaretools_config` | see defaults (nested dict) | Rendered as-is into /etc/vmware-tools/tools.conf — ships with [guestinfo] (exclude-nics: docker*,br-*,veth*,lo*; primary-nics: {{ private_interface }}; disable-ipv6: true) and [logging] (log.level: warning; vmsvc.level: error; maxCacheEntries: 2048) sections by default; note the variable name itself is missing the leading 'v' of 'vmwaretools' (kept for backward compatibility across existing inventories). |

_vmwaretools_pkg and _vmwaretools_svc_name (vars/main.yml + vars/<os_family>.yml, loaded via the standard first-found lookup): _vmwaretools_pkg is open-vm-tools unconditionally (vars/main.yml, identical on every supported OS); _vmwaretools_svc_name differs by OS family and is used only by the Restart open-vm-tools handler — open-vm-tools on Debian-family, vmtoolsd on RedHat-family (vars/redhat.yml, also matched against OracleLinux via the first-found path for RedHat-family distributions).

### Notes

> wmwaretools_config (and its sibling vmwaretools_primary_int_subnet) is misspelled relative to the role's own name/prefix (missing the leading 'v') — this is consistent across both the Linux and Windows variants of this tools role, so it is a stable (if unusual) public interface rather than a transient bug; renaming it would be a breaking change for existing inventories.
>
> Primary interface detection (vmwaretools_primary_int_subnet) is a plain substring match against each interface's IPv4 address string, not a proper CIDR/netmask comparison — a subnet pattern of "172." will match any address starting with that string (e.g. 172.16.x.x as well as 172.200.x.x), which is broad by design but can over-match on hosts with multiple 172.* ranges serving different purposes.
>
> private_interface is only set as a fact when a match is found (the set_fact task's when guards both ansible_<if>.ipv4 being defined and the subnet substring match) — if no interface matches vmwaretools_primary_int_subnet, private_interface remains undefined and the guestinfo.primary-nics line in the rendered tools.conf will fail to resolve the Jinja reference, likely causing a template error rather than a silent fallback.
>
> The whole install.yml block short-circuits on ansible_virtualization_type == "VMware" — running this role against a non-VMware host (e.g. in a mixed inventory) is safe and simply does nothing, useful for applying the role broadly across a fleet without per-host conditionals in the playbook itself.
>
> tools.conf is only templated (and the Restart open-vm-tools handler only notified) when wmwaretools_config is defined and non-empty — supplying an empty dict/override effectively disables any custom tools.conf management while the package itself is still installed.
>
> Requires only ansible.builtin (package, set_fact, file, template) — no external collection dependency, and meta/main.yml declares dependencies: [].
>

## Generated files layout

```
/etc/vmware-tools/tools.conf   (only when wmwaretools_config is set and ansible_virtualization_type == VMware)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart open-vm-tools` | Restarts the OS-appropriate open-vm-tools service (open-vm-tools on Debian-family, vmtoolsd on RedHat-family, per _vmwaretools_svc_name) — notified when tools.conf is templated. |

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
