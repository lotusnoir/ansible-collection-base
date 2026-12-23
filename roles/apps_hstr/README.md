# ansible-apps_hstr

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_hstr-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_hstr)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_hstr.svg)](https://github.com/lotusnoir/ansible-apps_hstr/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_hstr?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_hstr)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_hstr)](https://galaxy.ansible.com/lotusnoir/apps_hstr)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs hstr (an interactive search in the shell history) and optionally adds its bash configuration to the .bashrc of root, of existing users and of future users.

The configuration added to `.bashrc` is the one printed by the installed version of hstr (`hstr --show-configuration`): `hh` alias, history settings and `Ctrl-r` binding. No `.bashrc` is modified by default.

## Requirements

- EPEL repository on Rocky Linux and Oracle Linux (see `ansible-system_repo_epel`)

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

### Bash configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `hstr_enable_skel` | `false` | Configure `/etc/skel/.bashrc`, copied to the home of users created afterwards. |
| `hstr_enable_user_root` | `false` | Configure `/root/.bashrc`. |
| `hstr_enable_users_all` | `false` | Configure every existing `/home/<directory>/.bashrc`. |
| `hstr_enable_users_list` | `[]` | Names of users to configure. Their home directory is read from the passwd database, `.bashrc` is created if missing. An unknown user is an error. |

### Notes

> Only bash is configured, whatever the login shell of the user is.
>
> Existing `.bashrc` files keep their owner and mode; only the block between the `ANSIBLE MANAGED BLOCK: hstr config` markers is managed. Setting a variable back to `false` does not remove the block.
>
> With hstr 2 (Debian 11, Ubuntu 22.04), selecting a command does not work on kernels >= 6.2 where TIOCSTI is disabled; hstr 3 has a specific configuration for these kernels.
>

## Generated files layout

```text
/etc/skel/.bashrc          (block, when hstr_enable_skel is true)
/root/.bashrc              (block, when hstr_enable_user_root is true)
/home/<directory>/.bashrc  (block, when hstr_enable_users_all is true)
<home>/.bashrc             (block, per user in hstr_enable_users_list)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role — no granular tags defined in this role. |

## Examples

Install hstr without touching any `.bashrc`.

```yaml
---
- hosts: apps_hstr
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_hstr # or lotusnoir.base.apps_hstr
```

Configure root and two users.

```yaml
---
- hosts: apps_hstr
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_hstr # or lotusnoir.base.apps_hstr
  vars:
    hstr_enable_user_root: true
    hstr_enable_users_list: [alice, bob]
```

Configure root, all users of /home and future users.

```yaml
---
- hosts: apps_hstr
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_hstr # or lotusnoir.base.apps_hstr
  vars:
    hstr_enable_skel: true
    hstr_enable_user_root: true
    hstr_enable_users_all: true
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
