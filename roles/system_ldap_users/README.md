# ansible-system_ldap_users

[![Galaxy Role](https://img.shields.io/badge/galaxy-system_ldap_users-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/system_ldap_users)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-system_ldap_users.svg)](https://github.com/lotusnoir/ansible-system_ldap_users/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-system_ldap_users?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/system_ldap_users)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/system_ldap_users)](https://galaxy.ansible.com/lotusnoir/system_ldap_users)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Configure users auth from ldap sshkey extract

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
- hosts: system_ldap_users
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_ldap_users # or lotusnoir.base.system_ldap_users
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
