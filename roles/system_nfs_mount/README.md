# ansible-system_nfs_mount

[![Galaxy Role](https://img.shields.io/badge/galaxy-system_nfs_mount-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/system_nfs_mount)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-system_nfs_mount.svg)](https://github.com/lotusnoir/ansible-system_nfs_mount/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-system_nfs_mount?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/system_nfs_mount)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/system_nfs_mount)](https://galaxy.ansible.com/lotusnoir/system_nfs_mount)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Install and configure nfs mount points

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

## Examples

```yaml
---
- hosts: system_nfs_mount
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_nfs_mount # or lotusnoir.base.system_nfs_mount
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
