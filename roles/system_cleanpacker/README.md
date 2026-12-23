# ansible-system_cleanpacker

[![Galaxy Role](https://img.shields.io/badge/galaxy-system_cleanpacker-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/system_cleanpacker)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-system_cleanpacker.svg)](https://github.com/lotusnoir/ansible-system_cleanpacker/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-system_cleanpacker?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/system_cleanpacker)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/system_cleanpacker)](https://galaxy.ansible.com/lotusnoir/system_cleanpacker)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Prepares a system image before finalizing a Packer/template build. Each cleanup action is opt-in (disabled by default) and independent from the others: the role only performs what you explicitly enable — logs truncation, SSH host key regeneration, cloud-init reset, disabling conflicting network services, locale pruning, NetworkManager DNS/ connection cleanup, Consul/machine-id reset, package manager hold removal, and legacy `rc.local` removal.

This role does nothing by default — every cleanup step is gated behind its own `cleanpacker_*` boolean and only runs when explicitly enabled. It complements dedicated roles rather than replacing them: use it for cleanup tasks that are either too small to justify their own role, or that only make sense right before sealing a Packer/template image.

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

### Logs

| Variable | Default | Description |
|----------|---------|--------------|
| `cleanpacker_truncate_logs` | `false` | Remove compressed/rotated log files (`*.gz`, `*.xz`, `*log.[0-9]`), files in `/var/log` untouched for more than 10 days, known installer/leftover files and directories (`installer`, `fontconfig.log`, `sysstat`, `salt`, `vmware-imc`, `apparmor`, ...). |

### SSH

| Variable | Default | Description |
|----------|---------|--------------|
| `cleanpacker_rebuild_hostkeys` | `false` | Remove existing SSH host keys and regenerate fresh ones (`ssh-keygen -A` on Ubuntu, deletion + `dpkg-reconfigure openssh-server`/service restart on other distributions) — required so every machine cloned from the resulting image gets a unique host key. |

### Cloud-init

| Variable | Default | Description |
|----------|---------|--------------|
| `cleanpacker_clean_cloudinit` | `false` | Reset cloud-init for re-customization on next boot: restricts the datasource list to `[VMware, NoCloud, ConfigDrive]`, removes installer-generated cloud-init/netplan files (`subiquity-disable-cloudinit-networking.cfg`, `99-installer.cfg`, `00-installer-config.yaml`, `50-cloud-init.yaml`), and runs `cloud-init clean`. |

### Services

| Variable | Default | Description |
|----------|---------|--------------|
| `cleanpacker_disable_services` | `false` | On Ubuntu 22+ only: disable and mask `systemd-networkd-wait-online.service` and `systemd-resolved.service`, which otherwise conflict with `cleanpacker_disable_dns_netmanager` or slow down boot on templated images. |
| `cleanpacker_disable_dns_netmanager` | `false` | If `/etc/NetworkManager/` exists: disable DNS management by NetworkManager (`dns=none` in `90-dns-none.conf`) and remove all stored connection profiles under `/etc/NetworkManager/system-connections/`. |

### Locales

| Variable | Default | Description |
|----------|---------|--------------|
| `cleanpacker_delete_unusedlocales` | `false` | Delete every directory under `/usr/share/locale` not listed in `cleanpacker_locales_keep`. |
| `cleanpacker_locales_keep` | `["en", "fr", "sk"]` | Locale directory names to keep when `cleanpacker_delete_unusedlocales` is enabled. |

### Hypervisor

| Variable | Default | Description |
|----------|---------|--------------|
| `cleanpacker_hypervisor` | `"vmware"` | Target hypervisor, currently unused by any active task (reserved for hypervisor-specific cloud-init customization, see commented-out code in `clean_cloudinit.yml`). |

### Identity reset

| Variable | Default | Description |
|----------|---------|--------------|
| `cleanpacker_clean_machine_id` | `"false"` | Truncate `/etc/machine-id`, remove `/var/lib/dbus/machine-id`, and re-create it as a symlink to `/etc/machine-id` — ensures each clone generates its own unique machine ID on first boot. |
| `cleanpacker_clean_consul_node_id` | `false` | If `/opt/consul/node-id` exists: stop the `consul` service and remove the file, so each clone registers with a fresh Consul node ID. |
| `cleanpacker_change_root_max_age` | `365` | Maximum password age (days) set on the root account. |

### Package manager

| Variable | Default | Description |
|----------|---------|--------------|
| `cleanpacker_clean_repo_hold` | `"false"` | Clear all package version locks: `yum versionlock clear` on RedHat family, `apt-mark unhold` on every currently held package on Debian family. |

### Legacy init

| Variable | Default | Description |
|----------|---------|--------------|
| `cleanpacker_remove_rc_local` | `"false"` | Remove `/etc/rc.d/rc.local` to avoid a systemd generator warning on boot when the file is an empty leftover from the base image. |

`success_run_flag` (not defined by default) is an external/optional variable: when set to `true`, the role writes a timestamp file at `/var/cache/ansible/<role_name>` (Debian/RedHat family only) after a successful run — useful for external tooling (e.g. Packer provisioners) to detect that this role has already completed on the image.

### Notes

> Every `cleanpacker_*` option is independent and disabled by default — enable only what applies to your base image and hypervisor. This role intentionally does not try to guess what needs cleaning.
>
> `cleanpacker_rebuild_hostkeys` and `cleanpacker_clean_machine_id` are the two options you almost always want enabled before sealing a template image — without them, every VM cloned from it will share the same SSH host keys and/or machine ID.
>
> `cleanpacker_disable_services` only acts on Ubuntu 22 and later; it has no effect on other distributions or older Ubuntu releases.
>
> `cleanpacker_hypervisor` is currently a placeholder with no effect on any active task — commented-out VMware-specific cloud-init tasks exist in `clean_cloudinit.yml` for future use.
>

## Generated files layout

```text
/etc/cloud/cloud.cfg.d/90_dpkg.cfg       (if cleanpacker_clean_cloudinit)
/etc/machine-id                          (if cleanpacker_clean_machine_id)
/etc/NetworkManager/conf.d/90-dns-none.conf (if cleanpacker_disable_dns_netmanager)
/var/cache/ansible/<role_name>           (if success_run_flag is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Check tasks, OS variable loading, install dispatcher, and success-run-flag tasks. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Reconfig ssh` | Runs `dpkg-reconfigure openssh-server -u` on Debian family, triggered after SSH host keys are removed (`cleanpacker_rebuild_hostkeys`). |
| `Restart sshd` | Restarts the `sshd` service after host keys have been regenerated. |

## Examples

Minimal recommended set of options before capturing a VM template image, regardless of hypervisor.

```yaml
---
- hosts: system_cleanpacker
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_cleanpacker # or lotusnoir.base.system_cleanpacker
  vars:
    cleanpacker_rebuild_hostkeys: true
    cleanpacker_clean_machine_id: true
    cleanpacker_truncate_logs: true
    cleanpacker_remove_rc_local: true
```

Default run — does nothing, every cleanup step is opt-in.

```yaml
---
- hosts: system_cleanpacker
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_cleanpacker # or lotusnoir.base.system_cleanpacker
```

Full cleanup for a VMware-hosted Ubuntu 22+ template image.

```yaml
---
- hosts: system_cleanpacker
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_cleanpacker # or lotusnoir.base.system_cleanpacker
  vars:
    cleanpacker_hypervisor: "vmware"
    cleanpacker_truncate_logs: true
    cleanpacker_rebuild_hostkeys: true
    cleanpacker_clean_cloudinit: true
    cleanpacker_disable_services: true
    cleanpacker_delete_unusedlocales: true
    cleanpacker_locales_keep: ["en", "fr"]
    cleanpacker_disable_dns_netmanager: true
    cleanpacker_clean_machine_id: true
    cleanpacker_remove_rc_local: true
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
