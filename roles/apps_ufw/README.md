# ansible-apps_ufw

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_ufw-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_ufw)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_ufw.svg)](https://github.com/lotusnoir/ansible-apps_ufw/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_ufw?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_ufw)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_ufw)](https://galaxy.ansible.com/lotusnoir/apps_ufw)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs UFW (Uncomplicated Firewall), from EPEL on RedHat family, configures it (`/etc/default/ufw`, `before.rules`, `after.rules`), applies a list of rules and enables the firewall.

The rules are applied before the firewall is enabled. **An SSH rule must be in `ufw_rules`**: without any rule, the role fails instead of enabling a firewall which would block every incoming connection.

## Requirements

- `community.general` collection (`ufw` and `modprobe` modules). On EL8 hosts (Python 3.6), use a version which still supports it: 12.x does not.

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

### Source of the files

| Variable | Default | Description |
|----------|---------|--------------|
| `ufw_epel_release_url` | official URL | RedHat family: epel-release package, URL or path on the host. |
| `ufw_epel_key_url` | official URL | RedHat family: key of EPEL. |

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `ufw_install_repo` | `true` | RedHat-family only: whether to bootstrap the EPEL repository (GPG key + epel-release package) before installing ufw, since UFW is not available in RedHat-family's base repositories. |

### Rules

| Variable | Default | Description |
|----------|---------|--------------|
| `ufw_rules` | `[]` | List of rule dicts passed almost 1:1 to community.general.ufw (comment, delete, direction, from_ip, from_port, insert, interface, log, name, proto, route, rule, to_ip, to_port, ...) — every supported ufw module parameter is wired through with \| default(omit), so any combination the module itself supports can be expressed. |

### Manage config

| Variable | Default | Description |
|----------|---------|--------------|
| `ufw_start_service` | `true` | Enable the firewall once the rules are applied. |
| `ufw_manage_config` | `true` | Whether to template ufw_config into ufw_config_file at all — if false, the role installs/enables UFW and applies rules but leaves /etc/default/ufw untouched. |
| `ufw_config_file` | `/etc/default/ufw` | Destination path for the main UFW defaults file. |
| `ufw_config` | see defaults (dict) | Content of /etc/default/ufw: IPV6 (no), DEFAULT_INPUT_POLICY (DROP), DEFAULT_OUTPUT_POLICY (ACCEPT), DEFAULT_FORWARD_POLICY (DROP), DEFAULT_APPLICATION_POLICY (SKIP), MANAGE_BUILTINS (no), IPT_SYSCTL (/etc/ufw/sysctl.conf), IPT_MODULES (empty). |

### Before/after rules

| Variable | Default | Description |
|----------|---------|--------------|
| `ufw_docker` | `false` | Filter the published ports of Docker with the `ufw route` rules (`DOCKER-USER` chain in `after.rules`): connections coming from outside of the private networks are then blocked unless allowed. |
| `ufw_icmp_check_disable` | `false` | Accept every ICMP type, and no longer drop packets of an invalid state. |
| `ufw_before_rules` | `[]` | Extra raw rule lines inserted into the templated before.rules file. |
| `ufw_before_nat_rules` | `[]` | Extra raw rule lines inserted into the NAT table section of the templated before.rules file. |
| `ufw_after_rules` | `[]` | Extra raw rule lines inserted into the templated after.rules file. |

### Notes

> With `IPV6: "no"` (default), UFW blocks all IPv6 traffic, except on the loopback: on a host reached over IPv6, set it to `"yes"` first.
>
> A rule removed from `ufw_rules` is not removed from the host: keep it with `delete: true`.
>
> Set the default policies with `ufw_config`, not with a `default` entry in `ufw_rules`: both write to `/etc/default/ufw`.
>
> `before.rules` and `after.rules` are always managed, even when `ufw_manage_config` is false. `before6.rules` and `after6.rules` are not.
>
> On RedHat family, starting `ufw.service` stops `firewalld` (systemd conflict), but the role does not disable it: disable it to avoid a conflict at boot.
>
> On RedHat and Rocky 10, `kernel-modules-extra` is installed for the running kernel, and the netfilter modules are loaded (skipped in containers).
>
> In check mode, the configuration is skipped as long as the package is not installed.
>

## Generated files layout

```text
{{ ufw_config_file }}
/etc/ufw/before.rules
/etc/ufw/after.rules

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Reload ufw` | Reloads the firewall when `/etc/default/ufw`, `before.rules` or `after.rules` changes. |
| `Restart ufw` | Restarts the ufw systemd service — notified when the service is (re)started/enabled on RedHat-family hosts. |

## Examples

Allow SSH from anywhere and all traffic from localhost, keep the rest denied by default.

```yaml
---
- hosts: apps_ufw
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_ufw # or lotusnoir.base.apps_ufw
  vars:
    ufw_rules:
      - { from_ip: "127.0.0.1/8", rule: allow, comment: "Allow localhost" }
      - { from_ip: "0.0.0.0/0", to_port: 22, proto: "tcp", rule: "allow", comment: "bastion / ssh" }
```

Enable Docker-compatible before/after rules so UFW coexists correctly with Docker's own iptables chains.

```yaml
---
- hosts: apps_ufw
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_ufw # or lotusnoir.base.apps_ufw
  vars:
    ufw_docker: true
    ufw_rules:
      - { from_ip: "0.0.0.0/0", to_port: 22, proto: "tcp", rule: "allow", comment: "ssh" }
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
