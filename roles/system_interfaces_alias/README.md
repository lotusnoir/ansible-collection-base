# ansible-system_interfaces_alias

[![Galaxy Role](https://img.shields.io/badge/galaxy-system_interfaces_alias-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/system_interfaces_alias)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-system_interfaces_alias.svg)](https://github.com/lotusnoir/ansible-system_interfaces_alias/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-system_interfaces_alias?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/system_interfaces_alias)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/system_interfaces_alias)](https://galaxy.ansible.com/lotusnoir/system_interfaces_alias)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Configure network interfaces alias (secondary IPs) instead of creating new interfaces, across ifupdown/netplan/NetworkManager backends.

This role configures secondary IP addresses ("aliases") on an existing network interface instead of creating new interfaces. It dispatches to one of three backends depending on the target OS: `ifupdown` on Debian (`/etc/network/interfaces.d/`), `netplan` on Ubuntu, and NetworkManager (`nmcli`) on RedHat/Rocky/OracleLinux.

## Requirements

- community.general collection (nmcli module), required only on RedHat-family targets
- NET_ADMIN capability if the target runs in a container (e.g. molecule docker driver)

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

### Alias configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `interfaces_alias_ips` | `[]` | List of alias IPs to configure. Each entry needs at least `address`; `netmask` defaults to the default route's netmask, `interface` defaults to the default route's interface. |
| `interfaces_alias_ips[].address` | required | IPv4 address to configure as an alias. |
| `interfaces_alias_ips[].netmask` | default route's netmask | Netmask for the alias address. |
| `interfaces_alias_ips[].interface` | default route's interface | Interface to attach the alias to. |

### Framework variable (not in defaults/main.yml)

| Variable | Default | Description |
|----------|---------|--------------|
| `success_run_flag` | _(undefined)_ | If defined and truthy, writes an idempotency timestamp file to `/var/cache/ansible/<role_name>` after a successful run (Debian/RedHat only). Not required for the role to work. |

### Notes

> The role assumes full ownership of the secondary addresses on the interfaces it manages: any secondary address not declared in interfaces_alias_ips may be removed on a subsequent run (NetworkManager backend).
>
> NetworkManager backend: NetworkManager is started and enabled, and must have an active connection on each interface. A DHCP connection stays in DHCP, the aliases are only added to it.
>
> Ubuntu/netplan backend: the generated fragment only declares alias addresses, assuming another netplan file already manages the interface's primary address/DHCP config. Check your existing /etc/netplan/*.yaml before applying.
>

## Generated files layout

```text
/etc/network/interfaces.d/interfaces_alias   # Debian (ifupdown)
/etc/netplan/90-interfaces-alias.yaml        # Ubuntu (netplan)
NetworkManager connection ip4 addresses      # RedHat / Rocky / OracleLinux (nmcli, no file)

```

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart interfaces alias` | ifdown/ifup the alias sub-interface (Debian/ifupdown backend only). |
| `Reapply NetworkManager devices` | Apply the new addresses with `nmcli device reapply`, without cutting the interface (NetworkManager backend only). |

## Examples

Configure two alias IPs, one on the default interface and one on a named interface.

```yaml
---
- hosts: system_interfaces_alias
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_interfaces_alias # or lotusnoir.base.system_interfaces_alias
  vars:
    interfaces_alias_ips:
      - address: 10.64.36.28
        netmask: 255.255.255.0
      - address: 10.65.36.25
        netmask: 255.255.255.0
        interface: "ens224"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
