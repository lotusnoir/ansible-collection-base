# ansible-apps_apparmor

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_apparmor-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_apparmor)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_apparmor.svg)](https://github.com/lotusnoir/ansible-apps_apparmor/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_apparmor?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_apparmor)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_apparmor)](https://galaxy.ansible.com/lotusnoir/apps_apparmor)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Install and configures apparmor

## Requirements

none

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

## Examples

```yaml
---
- hosts: apps_apparmor
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_apparmor # or lotusnoir.base.apps_apparmor
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
