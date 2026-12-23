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

Installs and hardens AppArmor on Debian/Ubuntu: installs the `apparmor` and `apparmor-utils` packages, switches the profiles of `/etc/apparmor.d/` that are in complain mode to enforce mode, and ensures the `apparmor` service is enabled and started.

Only profiles in complain mode are changed: unconfined profiles and profiles disabled on purpose (`/etc/apparmor.d/disable/`) are left as they are. When AppArmor is not enabled in the kernel, or not reachable (containers), the packages are installed and nothing else is changed.

## Requirements

none

## Supported platforms

| OS | Versions |
|----|----------|
| Ubuntu | jammy, noble, resolute |
| Debian | bullseye, bookworm, trixie |

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `apparmor_enforce_exclude` | `[]` | Profiles to leave in complain mode (file names in `/etc/apparmor.d`). |

### Notes

> Enforcing a profile can block an application that was only logged until then: check the journal for `apparmor="ALLOWED"` entries first, and use `apparmor_enforce_exclude` if needed.
>
> Molecule only tests the package installation: AppArmor is not reachable in containers, so the enforce step must be validated on a VM.
>

## Generated files layout

```text
/etc/apparmor.d/<profile>        (complain flag removed)
/var/cache/ansible/<role_name>   (success run flag, when success_run_flag is true, on Debian/RedHat)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml, success run flag) — no granular tags defined in this role. |

## Examples

Default behavior: install apparmor + apparmor-utils, enforce every profile in complain mode, enable and start the apparmor service.

```yaml
---
- hosts: apps_apparmor
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_apparmor # or lotusnoir.base.apps_apparmor
  vars: {}
```

Leave two profiles in complain mode.

```yaml
---
- hosts: apps_apparmor
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_apparmor # or lotusnoir.base.apps_apparmor
  vars:
    apparmor_enforce_exclude:
      - sbuild
      - usr.sbin.dnsmasq
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
