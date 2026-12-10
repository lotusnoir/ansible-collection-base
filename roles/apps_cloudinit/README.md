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

Installs the `cloud-init` package (apt/dnf) and optionally manages its main configuration (`/etc/cloud/cloud.cfg`, `99-datasource_list.cfg`), including which cloud-init stage modules run, default-user/system_info settings per distribution, and removal of OS-shipped `/etc/cloud/cloud.cfg.d/*` overrides (e.g. the Ubuntu installer's subiquity-disable-cloudinit-network.cfg) that would otherwise prevent cloud-init from running on next boot.

Supports Ubuntu (focal, jammy, noble, resolute), Debian (buster, bullseye, bookworm, trixie), Rocky/OracleLinux (8, 9, 10) and RedHat (10). Installs the `cloud-init` package via the OS package manager (tasks/install.yml). When `cloudinit_clean` is true (default), removes a short, OS-specific list of pre-shipped `/etc/cloud/cloud.cfg.d/*.cfg` override files (defined per OS in `vars/debian.yml` / `vars/redhat.yml`) — notably the file disabling cloud-init networking left by the Ubuntu subiquity installer — then runs `cloud-init clean -s -l` to reset cloud-init's state so it re-runs its datasource detection and all stages on next boot. Configuration file management (`cloud.cfg`, `99-datasource_list.cfg`) only happens when `cloudinit_manage_cfg` is explicitly set to true; both templates are otherwise never deployed.

## Requirements

none

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Install / cleanup

| Variable | Default | Description |
|----------|---------|--------------|
| `cloudinit_clean` | `true` | If true, runs tasks/clean.yml after installing the package: removes the OS-specific list of pre-shipped cloud.cfg.d override files (_clean_file in vars/<os>.yml, Ubuntu-only file removal plus the shared ones), then runs `cloud-init clean -s -l` to force cloud-init to re-run on next boot. |
| `cloudinit_manage_cfg` | `false` | Master switch for configuration management: if false (default), neither cloud.cfg nor 99-datasource_list.cfg are templated at all — the role only installs the package (and optionally cleans state). Set to true to let this role fully own /etc/cloud/cloud.cfg. |

### cloud.cfg content (only applied when cloudinit_manage_cfg: true)

| Variable | Default | Description |
|----------|---------|--------------|
| `cloudinit_disableroot` | `true` | disable_root directive. |
| `cloudinit_preservehostname` | `false` | preserve_hostname directive. |
| `cloudinit_aptpreservesourceslist` | `true` | apt_preserve_sources_list directive. |
| `cloudinit_ssh_deletekeys` | `true` | ssh_deletekeys directive — delete pre-existing host SSH keys on first boot so cloud-init regenerates fresh ones. |
| `cloudinit_ssh_genkeytypes` | `[rsa, ecdsa, ed25519]` | ssh_genkeytypes directive — key types regenerated when ssh_deletekeys is true. |
| `cloudinit_syslog_fix_perms` | `~` (null/empty) | syslog_fix_perms directive, only emitted in cloud.cfg if non-empty. |
| `cloudinit_disable_vmware_customization` | `false` | disable_vmware_customization directive. |
| `cloudinit_cloudinitmodules` | migrator, seed_random, bootcmd, write-files, growpart, resizefs, disk_setup, mounts, set_hostname, update_hostname, update_etc_hosts, ca-certs, rsyslog, users-groups, ssh | cloud_init_modules list (init stage) — override to add/remove/reorder modules run during the init stage. |
| `cloudinit_cloudconfigmodules` | emit_upstart, ssh-import-id, locale, set-passwords, grub-dpkg, apt-pipelining, apt-configure, ntp, timezone, disable-ec2-metadata, runcmd | cloud_config_modules list (config stage). |
| `cloudinit_cloudfinalmodules` | package-update-upgrade-install, mcollective, rightscale_userdata, scripts-vendor, scripts-per-once, scripts-per-boot, scripts-per-instance, scripts-user, ssh-authkey-fingerprints, keys-to-console, phone-home, final-message, power-state-change | cloud_final_modules list (final stage) — note the directive is emitted under a malformed key `cloud_concloud_final_modulesfig_modules` in the current template (see Notes). |
| `cloudinit_extra` | `""` | Raw extra YAML content appended verbatim at the end of cloud.cfg, only if non-empty — escape hatch for any directive not otherwise exposed as a variable. |

### 99-datasource_list.cfg (only applied when cloudinit_manage_cfg: true)

| Variable | Default | Description |
|----------|---------|--------------|
| `cloudinit_datasource_list` | `[None]` | Rendered as-is, comma-joined, into `datasource_list: [...]` — the default `None` effectively disables datasource auto-detection entirely; override with real datasource names (e.g. `NoCloud`, `ConfigDrive`, `OpenStack`, `Ec2`, `VMware`) to actually enable cloud-init on the target. |

_package and _clean_file (vars/debian.yml, vars/redhat.yml, internal): OS-specific package name (always `cloud-init` currently) and list of pre-shipped cloud.cfg.d override files to remove when cloudinit_clean is true, loaded via the first-found OS vars mechanism (`<distribution>-<version>.yml`, `<distribution>-<major_version>.yml`, `<os_family>-<major_version>.yml`, `<distribution>.yml`, `<os_family>.yml`). Not meant to be overridden directly.

### Notes

> With cloudinit_manage_cfg left at its default (false), this role is effectively install + state-reset only: cloud.cfg and datasource_list settings above have no effect at all until cloudinit_manage_cfg is explicitly set to true.
>
> The default cloudinit_datasource_list: [None] disables cloud-init datasource detection — even with cloudinit_manage_cfg: true, cloud-init will not actually do anything useful on the next boot unless this is overridden with real datasource name(s) matching the target platform (e.g. NoCloud for a vSphere/Packer-built template, OpenStack, Ec2...).
>
> templates/cloud.cfg.j2 has a cosmetic bug: the cloud_final_modules directive is emitted as the key `cloud_concloud_final_modulesfig_modules` instead of `cloud_final_modules` (apparent leftover from a find/replace) — with cloudinit_manage_cfg: true, the final-stage module list is effectively not recognized by cloud-init under its expected key.
>
> tasks/clean.yml's file-removal loop over _clean_file is gated `when: ansible_distribution == "Ubuntu"` even though vars/redhat.yml also defines its own _clean_file list — in the current tasks/clean.yml, the RedHat-specific cleanup files are loaded into _clean_file but never actually removed on RedHat-family hosts (only the unconditional `cloud-init clean -s -l` command runs there).
>
> `cloud-init clean -s -l` runs unconditionally (changed_when: false) every time cloudinit_clean is true — this resets cloud-init's per-instance semaphores/logs on every play run, not just on first install; harmless but means cloud-init will re-run its stages again on the next boot after every playbook run, not only after the initial install.
>
> No idempotence/version check on the package install itself beyond the package module's own `state: present` behavior — no equivalent of other Axione/lotusnoir roles' *_install_force or pre-existence stat check, since this is a plain repository package install.
>
> This role is a good fit to run just before template/image sealing (vSphere templates, Packer builds, cloud images) so that the next clone/boot re-triggers cloud-init's datasource detection and user-data processing — matches its usage alongside your vSphere template + hardening workflow.
>

## Generated files layout

```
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
