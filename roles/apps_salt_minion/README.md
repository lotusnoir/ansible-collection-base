# ansible-apps_salt_minion

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_salt_minion-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_salt_minion)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_salt_minion.svg)](https://github.com/lotusnoir/ansible-apps_salt_minion/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_salt_minion?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_salt_minion)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_salt_minion)](https://galaxy.ansible.com/lotusnoir/apps_salt_minion)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs the Salt minion from the official Salt Project repository (apt/dnf) or with the official bootstrap script, optionally manages `/etc/salt/minion`, and starts and enables the service.

The minion is installed when `/usr/bin/salt-minion` does not exist, or with `salt_minion_force_install`. Its configuration file is only managed when `salt_minion_confighost` is true.

## Requirements

- With `salt_master_update_keys: true`: Ansible must be able to run commands on the Salt master (`salt_master_ip`), with enough rights for `salt-key`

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
| `salt_minion_repo_deb_url` | official URL | Debian family: repository of the packages. |
| `salt_minion_repo_rpm_url` | official URL | RedHat family: repository of the packages. |
| `salt_minion_repo_key_url` | official URL | Key of the repository. |
| `salt_minion_bootstrap_url` | official URL | Bootstrap script. |
| `salt_minion_bootstrap_options` | `""` | Arguments of the bootstrap script, to use a mirror for example. |
| `salt_minion_install_origin` | `internet` | `internet`: download, `local`: copy the file from the controller. |
| `salt_minion_local_files` | see defaults | Source archive on the controller, used when `salt_minion_install_origin` is `local`. Its checksum is not verified. |
| `salt_minion_bootstrap_local_files` | see defaults | Bootstrap script on the controller, used when `salt_minion_install_origin` is `local`. |

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `salt_minion_install_method` | `repo` | `repo` (Salt Project repository, latest version) or `bootstrap` (official script, `salt_minion_version`). `src` exists but does not work. |
| `salt_minion_force_install` | `false` | Run the installation even if the minion is present. With `bootstrap`, the package is removed first and `salt_minion_version` installed. |
| `salt_minion_pkg_name` | `salt-minion` | Package name. |
| `salt_minion_version` | `3008.7` | Version installed by `bootstrap` (3006 or later). **No effect with `repo`.** |
| `salt_minion_temp_dir` | `/tmp` | Parent of the temporary directory used by `bootstrap`. |
| `salt_minion_packages / salt_minion_tgz / salt_minion_tgz_url` | see defaults/main.yml | Only used by the `src` method. |

### Key management on the master

| Variable | Default | Description |
|----------|---------|--------------|
| `salt_master_ip` | `10.1.2.3` | Salt master: used by the default `salt_minion_config`, and as delegation host when `salt_master_update_keys` is true. |
| `salt_master_update_keys` | `false` | When the minion is installed: delete the key named after the host on the master, then accept the new one. |

### Configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `salt_minion_confighost` | `false` | Replace `/etc/salt/minion` with `salt_minion_config`. |
| `salt_minion_config` | `master: <salt_master_ip>`, `id: <hostname>` | Content of `/etc/salt/minion`. No effect if `salt_minion_confighost` is false. |

Internal variables (`vars/`): bootstrap script URL, minion path, owner and group of `/opt/saltstack/salt` (`salt`, or `root` on Ubuntu 24).

### Notes

> With the default variables, the minion keeps the packaged configuration: it looks for a master named `salt`. Set `salt_minion_confighost: true` to configure it.
>
> `salt_master_update_keys` handles the key named after the short hostname: the minion must use it as `id`, as the default `salt_minion_config` does.
>
> With `bootstrap`, `/etc/salt/minion_id` is a link to `/etc/hostname`. With `repo`, it is left to Salt, which generates it from the FQDN.
>
> An installed minion is never upgraded with `repo`: use apt/dnf.
>
> On hosts installed by a previous version of the role, the apt key has a `.pgp` extension that recent apt versions refuse (Ubuntu 26): run once with `salt_minion_force_install: true` to fix it.
>
> The bootstrap script is checked against the SHA256 file published with its release.
>

## Generated files layout

```text
/etc/salt/minion                         (when salt_minion_confighost is true)
/etc/salt/minion_id                      (bootstrap method, link to /etc/hostname)
/etc/apt/keyrings/salt-archive-2023.asc  (repo method, Debian family)
/etc/apt/sources.list.d/salt.list or /etc/yum.repos.d/salt.repo   (repo method)
/var/cache/ansible/<role_name>           (success run flag, when success_run_flag is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart salt-minion` | Restarts the service — notified by a bootstrap installation and by configuration changes. |

## Examples

Install the latest minion from the repository and configure it.

```yaml
---
- hosts: apps_salt_minion
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_salt_minion # or lotusnoir.base.apps_salt_minion
  vars:
    salt_minion_confighost: true
    salt_master_ip: 10.0.0.10
```

Install a given version with the bootstrap script.

```yaml
---
- hosts: apps_salt_minion
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_salt_minion # or lotusnoir.base.apps_salt_minion
  vars:
    salt_minion_install_method: bootstrap
    salt_minion_version: "3006.9"
    salt_minion_confighost: true
    salt_minion_config: |
      master: 10.0.0.10
      id: my-minion
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
