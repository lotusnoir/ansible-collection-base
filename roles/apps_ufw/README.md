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

Installs and configures UFW (Uncomplicated Firewall): installs the package (adding EPEL on RedHat-family first), templates /etc/default/ufw, applies a declarative list of firewall rules, deploys Docker-aware before/after rules files, and enables the service.

Supports Ubuntu (focal, jammy, noble, resolute), Debian (buster, bullseye, bookworm, trixie) and RedHat/Rocky/OracleLinux (8, 9, 10), validated by the shared check.yml distribution assertion — UFW itself is not natively packaged for RedHat-family, so this role brings its own EPEL bootstrap for those targets. tasks/install.yml optionally imports the EPEL GPG key and installs epel-release on RedHat/Rocky/OracleLinux (when ufw_install_repo is true and EPEL is not already configured), installs kmod on Ubuntu 20 specifically (a known UFW/kmod dependency gap on that release), installs the ufw package, templates /etc/default/ufw from ufw_config (when ufw_manage_config is true), applies RedHat-family-specific systemd/kernel-module fixes (notably kernel-modules-extra and manual netfilter modprobe on major version 10, since UFW's init script relies on iptables kernel modules not loaded by default there) and a force-reload workaround, applies every entry of ufw_rules via community.general.ufw, templates Docker-aware before.rules/after.rules, and finally enables UFW itself when ufw_start_service is true.

## Requirements
- community.general collection (ufw and modprobe modules)

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `ufw_install_repo` | `true` | RedHat-family only: whether to bootstrap the EPEL repository (GPG key + epel-release package) before installing ufw, since UFW is not available in RedHat-family's base repositories. |

### Rules

| Variable | Default | Description |
|----------|---------|--------------|
| `ufw_rules` | `[]` | List of rule dicts passed almost 1:1 to community.general.ufw (comment, default, delete, direction, from_ip, from_port, insert, interface, log, name, proto, route, rule, to_ip, to_port, ...) — every supported ufw module parameter is wired through with | default(omit), so any combination the module itself supports can be expressed. |

### Manage config

| Variable | Default | Description |
|----------|---------|--------------|
| `ufw_start_service` | `true` | Whether to enable UFW itself (community.general.ufw: state: enabled) at the end of install.yml. |
| `ufw_manage_config` | `true` | Whether to template ufw_config into ufw_config_file at all — if false, the role installs/enables UFW and applies rules but leaves /etc/default/ufw untouched. |
| `ufw_config_file` | `/etc/default/ufw` | Destination path for the main UFW defaults file. |
| `ufw_config` | see defaults (dict) | Key/value pairs rendered into /etc/default/ufw: IPV6 (no), DEFAULT_INPUT_POLICY (DROP), DEFAULT_OUTPUT_POLICY (ACCEPT), DEFAULT_FORWARD_POLICY (DROP), DEFAULT_APPLICATION_POLICY (SKIP), MANAGE_BUILTINS (no), IPT_SYSCTL (/etc/ufw/sysctl.conf), IPT_MODULES (empty). |

### Before/after rules

| Variable | Default | Description |
|----------|---------|--------------|
| `ufw_docker` | `false` | Rendered into before.rules.j2/after.rules.j2 to conditionally add Docker-specific NAT/filter chains so UFW and Docker's own iptables manipulation coexist correctly. |
| `ufw_icmp_check_disable` | `false` | Rendered into before.rules.j2 to optionally skip/ignore ICMP checks in the generated ruleset. |
| `ufw_before_rules` | `[]` | Extra raw rule lines inserted into the templated before.rules file. |
| `ufw_before_nat_rules` | `[]` | Extra raw rule lines inserted into the NAT table section of the templated before.rules file. |
| `ufw_after_rules` | `[]` | Extra raw rule lines inserted into the templated after.rules file. |

None — no vars/ directory and no OS-specific variables; all distribution-dependent behavior (EPEL bootstrap, Ubuntu-20 kmod fix, RedHat-10 kernel modules/netfilter workaround) is hardcoded as when-conditions directly in tasks/install.yml rather than expressed through vars/<os>.yml files.

### Notes

> before.rules.j2 and after.rules.j2 are templated and deployed unconditionally on every run (not gated by ufw_manage_config, unlike the main /etc/default/ufw template) — any manual edits to these two files will be overwritten even if ufw_manage_config is set to false.
>
> before.rules.j2/after.rules.j2 deployment does not itself notify any handler — only the main ufw_config_file template (Reload ufw) and the RedHat systemd start/enable step (Restart ufw) do; a change limited to ufw_docker/ufw_before_rules/ufw_after_rules alone may require a manual ufw reload to take effect depending on how those templates are structured.
>
> On RedHat-family major version 10 specifically, the role explicitly installs kernel-modules-extra-{{ ansible_kernel }} and modprobes five netfilter modules (xt_conntrack, xt_state, xt_comment, xt_limit, xt_addrtype) — a workaround for UFW's reliance on iptables-legacy kernel modules not loaded/packaged by default on that release; this is skipped entirely on Ubuntu/Debian and on RedHat-family < 10.
>
> A defined 'Reset ufw' handler (community.general.ufw: state: reset) exists but is not currently notified by any task in this role — only usable if manually triggered via meta: flush_handlers plus some external notify, or left as dead code.
>
> EPEL bootstrap is skipped if /etc/yum.repos.d/epel.repo already exists (stat check) — on a host where EPEL was added by another role/process under a different repo filename, this check would not detect it and could attempt to re-add EPEL redundantly.
>
> Requires community.general (ufw, modprobe) in addition to ansible.builtin — not declared as a dependency in meta/main.yml (dependencies: []).
>

## Generated files layout

```
{{ ufw_config_file }}
/etc/ufw/before.rules
/etc/ufw/after.rules

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Reset ufw` | Resets UFW to its distribution defaults (community.general.ufw: state: reset) — defined but not currently notified by any task in this role. |
| `Reload ufw` | Reloads the UFW ruleset — notified when /etc/default/ufw is templated (only when ufw_manage_config is true). |
| `Restart ufw` | Restarts the ufw systemd service — notified when the service is (re)started/enabled on RedHat-family hosts. |

## Examples

Default behavior: install and enable UFW with DROP input/forward policy and ACCEPT output policy, but with no explicit rule yet (equivalent to default-deny-all-inbound).

```yaml
---
- hosts: apps_ufw
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_ufw # or lotusnoir.base.apps_ufw
vars: {}

```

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
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
