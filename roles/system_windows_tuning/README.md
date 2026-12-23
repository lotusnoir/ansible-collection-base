# ansible-system_windows_tuning

[![Galaxy Role](https://img.shields.io/badge/galaxy-system_windows_tuning-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/system_windows_tuning)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-system_windows_tuning.svg)](https://github.com/lotusnoir/ansible-system_windows_tuning/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-system_windows_tuning?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/system_windows_tuning)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/system_windows_tuning)](https://galaxy.ansible.com/lotusnoir/system_windows_tuning)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Configure windows host

## Requirements

none

## Supported platforms

| OS | Versions |
|----|----------|
| Windows | 2019 |

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

## Examples

```yaml
---
- hosts: system_windows_tuning
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_windows_tuning # or lotusnoir.base.system_windows_tuning
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
