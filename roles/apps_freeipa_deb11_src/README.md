# ansible-apps_freeipa_deb11_src

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_freeipa_deb11_src-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_freeipa_deb11_src)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_freeipa_deb11_src.svg)](https://github.com/lotusnoir/ansible-apps_freeipa_deb11_src/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_freeipa_deb11_src?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_freeipa_deb11_src)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_freeipa_deb11_src)](https://galaxy.ansible.com/lotusnoir/apps_freeipa_deb11_src)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs the FreeIPA client packages on Debian 11, which has no freeipa-client package, from the .deb files bundled with the role.

When one of `freeipa_client_pkgs` is missing, the role installs the dependencies from the Debian repositories, then the FreeIPA 4.9.7 packages bundled in `files/`. It does not enroll the host: see `ansible-apps_freeipa_client`, which also installs these packages.

## Requirements

none

## Supported platforms

| OS | Versions |
|----|----------|
| Debian | bullseye |

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `freeipa_client_pkgs` | `[freeipa-client, freeipa-common, sudo]` | Packages which must be present: the installation is skipped when all of them are. |

Internal variables (`vars/debian-11.yml`): `freeipa_client_pkgs_required` (dependencies) and `freeipa_client_deb_pkgs` (bundled packages, in installation order).

### Notes

> The bundled packages are amd64 only and receive no security update.
>

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role — no granular tags defined in this role. |

## Examples

Install the FreeIPA client packages.

```yaml
---
- hosts: apps_freeipa_deb11_src
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_freeipa_deb11_src # or lotusnoir.base.apps_freeipa_deb11_src
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
