# ansible-apps_cloudinit

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_cloudinit-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_cloudinit)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_cloudinit.svg)](https://github.com/lotusnoir/ansible-apps_cloudinit/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_cloudinit?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_cloudinit)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_cloudinit)](https://galaxy.ansible.com/lotusnoir/apps_cloudinit)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs the `cloud-init` package, resets its state so that it runs again on next boot, and optionally manages its configuration (`/etc/cloud/cloud.cfg` and the datasource list).

When `cloudinit_clean` is true (default), the role removes the configuration left by the Ubuntu installer (Ubuntu only), then runs `cloud-init clean -s -l`. It is meant for images and templates, just before sealing them. The configuration is only managed when `cloudinit_manage_cfg` is true.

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

### Install / cleanup

| Variable | Default | Description |
|----------|---------|--------------|
| `cloudinit_clean` | `true` | Reset cloud-init (state, seed and logs) so that it runs again on next boot, and remove the files left by the Ubuntu installer in `/etc/cloud/cloud.cfg.d/`. **Set it to `false` on hosts already in service**, see Notes. |
| `cloudinit_manage_cfg` | `false` | Master switch for configuration management: if false (default), neither cloud.cfg nor 99-datasource_list.cfg are templated at all — the role only installs the package (and optionally cleans state). Set to true to let this role fully own /etc/cloud/cloud.cfg. |

### cloud.cfg content (only applied when cloudinit_manage_cfg: true)

| Variable | Default | Description |
|----------|---------|--------------|
| `cloudinit_disableroot` | `true` | disable_root directive. |
| `cloudinit_preservehostname` | `false` | preserve_hostname directive. |
| `cloudinit_aptpreservesourceslist` | `true` | apt_preserve_sources_list directive. |
| `cloudinit_ssh_deletekeys` | `true` | ssh_deletekeys directive — delete pre-existing host SSH keys on first boot so cloud-init regenerates fresh ones. |
| `cloudinit_ssh_genkeytypes` | `[rsa, ecdsa, ed25519]` | ssh_genkeytypes directive — key types regenerated when ssh_deletekeys is true. |
| `cloudinit_syslog_fix_perms` | `~` (null) | syslog_fix_perms directive, not rendered if set to an empty string. |
| `cloudinit_disable_vmware_customization` | `false` | disable_vmware_customization directive. |
| `cloudinit_cloudinitmodules` | migrator, seed_random, bootcmd, write-files, growpart, resizefs, disk_setup, mounts, set_hostname, update_hostname, update_etc_hosts, ca-certs, rsyslog, users-groups, ssh | cloud_init_modules list (init stage) — override to add/remove/reorder modules run during the init stage. |
| `cloudinit_cloudconfigmodules` | ssh-import-id, locale, set-passwords, grub-dpkg, apt-pipelining, apt-configure, ntp, timezone, disable-ec2-metadata, runcmd | cloud_config_modules list (config stage). |
| `cloudinit_cloudfinalmodules` | package-update-upgrade-install, mcollective, rightscale_userdata, scripts-vendor, scripts-per-once, scripts-per-boot, scripts-per-instance, scripts-user, ssh-authkey-fingerprints, keys-to-console, phone-home, final-message, power-state-change | cloud_final_modules list (final stage). |
| `cloudinit_extra` | `""` | Raw extra YAML content appended verbatim at the end of cloud.cfg, only if non-empty — escape hatch for any directive not otherwise exposed as a variable. |

### 99-datasource_list.cfg (only applied when cloudinit_manage_cfg: true)

| Variable | Default | Description |
|----------|---------|--------------|
| `cloudinit_datasource_list` | `[None]` | Rendered as-is, comma-joined, into `datasource_list: [...]` — the default `None` effectively disables datasource auto-detection entirely; override with real datasource names (e.g. `NoCloud`, `ConfigDrive`, `OpenStack`, `Ec2`, `VMware`) to actually enable cloud-init on the target. |

Internal variables (`vars/<os_family>.yml`): `_package`, and `_clean_file` (files removed on Ubuntu).

### Notes

> With `cloudinit_clean`, a host which has already been configured by cloud-init is seen as a new instance on its next boot: user-data runs again and, with `ssh_deletekeys`, the SSH host keys are regenerated. The reset is done at every run as soon as cloud-init has run again.
>
> The default `cloudinit_datasource_list: [None]` disables datasource detection: with `cloudinit_manage_cfg`, set it to the datasources of the platform (`NoCloud`, `VMware`, `OpenStack`, `Ec2`...).
>
> `write_files` entries with `defer: true` need `write-files-deferred` in `cloudinit_cloudfinalmodules` (not available on Debian 11).
>
> On RedHat family, `cloud.cfg` sets the `rhel` distro and the `cloud-user` default user, Rocky Linux included.
>

## Generated files layout

```text
/etc/cloud/cloud.cfg.d/99-datasource_list.cfg   (only when cloudinit_manage_cfg is true)
/etc/cloud/cloud.cfg                             (only when cloudinit_manage_cfg is true)
/var/cache/ansible/<role_name>                   (success run flag, when success_run_flag is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, OS vars loading, install.yml, success run flag) — no granular tags defined in this role. |

## Examples

Default behavior: install cloud-init and reset its state (cloud-init clean), without touching /etc/cloud/cloud.cfg at all.

```yaml
---
- hosts: apps_cloudinit
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_cloudinit # or lotusnoir.base.apps_cloudinit
  vars: {}
```

Enable full cloud.cfg management and set NoCloud (or another relevant datasource) so a sealed vSphere template re-triggers cloud-init customization on first boot of each clone.

```yaml
---
- hosts: apps_cloudinit
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_cloudinit # or lotusnoir.base.apps_cloudinit
  vars:
    cloudinit_manage_cfg: true
    cloudinit_datasource_list:
      - NoCloud
      - VMware
```

Only install the package, skip the cloud-init clean/reset step entirely (e.g. when cloud-init has already run successfully and must not be reset).

```yaml
---
- hosts: apps_cloudinit
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_cloudinit # or lotusnoir.base.apps_cloudinit
  vars:
    cloudinit_clean: false
```

Restrict the init-stage modules to the strict minimum, disabling network/disk related modules not needed in a given environment.

```yaml
---
- hosts: apps_cloudinit
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_cloudinit # or lotusnoir.base.apps_cloudinit
  vars:
    cloudinit_manage_cfg: true
    cloudinit_cloudinitmodules:
      - migrator
      - write-files
      - set_hostname
      - update_hostname
      - update_etc_hosts
      - ssh
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
