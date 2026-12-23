# ansible-system_sudoers

[![Galaxy Role](https://img.shields.io/badge/galaxy-system_sudoers-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/system_sudoers)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-system_sudoers.svg)](https://github.com/lotusnoir/ansible-system_sudoers/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-system_sudoers?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/system_sudoers)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/system_sudoers)](https://galaxy.ansible.com/lotusnoir/system_sudoers)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Configures sudoers access and configuration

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
- hosts: system_sudoers
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_sudoers # or lotusnoir.base.system_sudoers
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
