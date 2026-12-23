# ansible-system_upgrade

[![Galaxy Role](https://img.shields.io/badge/galaxy-system_upgrade-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/system_upgrade)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-system_upgrade.svg)](https://github.com/lotusnoir/ansible-system_upgrade/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-system_upgrade?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/system_upgrade)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/system_upgrade)](https://galaxy.ansible.com/lotusnoir/system_upgrade)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Upgrades system packages on Debian/Ubuntu (apt) and RedHat/Rocky/OracleLinux (dnf) family hosts, with package hold/unhold support, optional cleanup of unneeded packages, and optional automatic reboot when required. With default variables, this role changes nothing on the system (upgrade_simulation: true) — it only reports what would be upgraded.

Supports Ubuntu (focal, jammy, noble, resolute), Debian (buster, bullseye, bookworm, trixie) and RedHat/Rocky/OracleLinux (8, 9, 10). Install logic is split by package manager, dispatched from install.yml: setup-debian.yml (apt) and setup-redhat.yml (dnf/yum). Both files follow the same flow: (1) detect and optionally resolve stuck package-manager processes, (2) apply hold/unhold policy, (3) list pending upgrades and optionally pause for confirmation, (4) apply the upgrade unless upgrade_simulation is true, (5) optional cleanup of unneeded packages, (6) optional reboot with wait-for-host-back, triggered whenever a reboot is actually required (reboot-required file on Debian, needs-restarting -r on RedHat) — regardless of upgrade_reboot_confirmation, the role never leaves a rebooted host unmonitored.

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

### Upgrade behavior

| Variable | Default | Description |
|----------|---------|--------------|
| `upgrade_simulation` | `true` | If true, only lists pending upgrades without applying them — the role changes nothing on the system. Set to false to actually perform the upgrade. |
| `upgrade_pkgs_confirmation` | `false` | If true, pauses and asks for interactive confirmation before applying the upgrade (after the pending-updates list is shown). |
| `upgrade_clean` | `false` | If true, removes unneeded packages after upgrading: apt autoremove on Debian/Ubuntu, package-cleanup --leaves (excluding upgrade_hold_pkg) plus yum clean all on RedHat family. |

### Package hold policy

| Variable | Default | Description |
|----------|---------|--------------|
| `upgrade_hold_pkg` | `[]` | List of package name patterns to protect from upgrade — apt-mark hold on Debian/Ubuntu, yum versionlock on RedHat family. Also excluded from leaf-package removal when upgrade_clean is true (RedHat). |
| `upgrade_unhold_pkg` | `[]` | List of package name patterns to release from a previous hold, so they get upgraded again. |

### Reboot behavior

| Variable | Default | Description |
|----------|---------|--------------|
| `upgrade_autoreboot` | `false` | Debian family only. If true, reboots the host when /var/run/reboot-required exists and waits for it to come back. The role never reboots RedHat hosts. |
| `upgrade_reboot_confirmation` | `false` | If true, pauses and asks for interactive confirmation before rebooting (only relevant when upgrade_autoreboot is true and a reboot is actually required). |

### RedHat kernels

| Variable | Default | Description |
|----------|---------|--------------|
| `upgrade_yum_max_kernels` | `2` | RedHat family only. Sets installonly_limit in /etc/yum.conf — maximum number of kernel versions kept installed. Only configures the threshold; does not itself trigger removal of old kernels beyond what dnf/yum apply automatically based on this setting. |

required_package (vars/debian.yml, vars/debian-11.yml, vars/redhat.yml, internal): package(s) needed by the role's own tooling — bsdmainutils / bsdextrautils (column, for Debian ≤ 10/11 output formatting — removed in the current fix, see Notes) and python3-dnf-plugin-versionlock + yum-utils (RedHat family, required for yum versionlock and package-cleanup). Not meant to be overridden directly; override the underlying vars file if a different package name applies to a target.

### Notes

> upgrade_simulation defaults to true and prevents the package upgrade itself. It is not a full dry run: hold/unhold policy, helper packages, stuck APT process killing and upgrade_clean are still applied.
>
> WARNING, Debian family: every run, simulation included, starts by killing (pkill -9) apt/dpkg processes when one is detected. This can interrupt a legitimate transaction and corrupt dpkg's state.
>
> RedHat family has no reboot detection: upgrade_autoreboot and upgrade_reboot_confirmation have no effect, and upgrade_pkgs_confirmation is not implemented either.
>
> RedHat family: the upgrade always runs with nobest: true, so dependency conflicts may be silently resolved with older package versions.
>
> RedHat family: upgrade_clean removes every package listed by package-cleanup --leaves, held packages included.
>
> All package installations/upgrades retry up to 12 times with a 10s delay to absorb transient repository/lock issues.
>
> This role intentionally has no handlers and no persistent generated_files: its effect is a one-time system upgrade action, not a maintained configuration state — nothing is re-asserted idempotently across runs beyond the hold/unhold policy and the kernel-count threshold (RedHat).
>

## Generated files layout

```text
(none — this role performs actions, not persistent file configuration)
Exceptions: /etc/yum.conf (installonly_limit line, RedHat family)
            /var/cache/ansible/<role_name> (success run flag, when success_run_flag is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role — no granular tags exposed yet. |

## Examples

Default behavior: report pending upgrades without changing anything (upgrade_simulation: true).

```yaml
---
- hosts: system_upgrade
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_upgrade # or lotusnoir.base.system_upgrade
  vars: {}
```

Apply all pending upgrades, clean up afterwards, and reboot automatically without any interactive prompt if required — suitable for a scheduled/unattended maintenance window.

```yaml
---
- hosts: system_upgrade
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_upgrade # or lotusnoir.base.system_upgrade
  vars:
    upgrade_simulation: false
    upgrade_pkgs_confirmation: false
    upgrade_reboot_confirmation: false
    upgrade_autoreboot: true
    upgrade_clean: true
```

Apply upgrades but ask for confirmation before upgrading and before rebooting, while protecting critical packages from being upgraded.

```yaml
---
- hosts: system_upgrade
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_upgrade # or lotusnoir.base.system_upgrade
  vars:
    upgrade_simulation: false
    upgrade_pkgs_confirmation: true
    upgrade_reboot_confirmation: true
    upgrade_autoreboot: true
    upgrade_hold_pkg:
      - openssl*
      - openssh*
```

Release a previously held package so it gets upgraded again on the next run.

```yaml
---
- hosts: system_upgrade
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_upgrade # or lotusnoir.base.system_upgrade
  vars:
    upgrade_simulation: false
    upgrade_unhold_pkg:
      - dbus
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
