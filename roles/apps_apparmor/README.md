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

Installs and hardens AppArmor on Debian/Ubuntu: installs the `apparmor` and `apparmor-utils` packages, switches any non-unconfined profile under `/etc/apparmor.d/` from complain to enforce mode, and ensures the `apparmor` service is enabled and started.

tasks/check.yml loads galaxy_info from meta/main.yml and hard-asserts (with a rescue that ends the host) that ansible_facts.distribution/distribution_release/distribution_major_version match galaxy_info.platforms — same shared pattern as the other Axione/lotusnoir roles, not Windows-specific here (Debian/Ubuntu only). tasks/install.yml then installs `apparmor` and `apparmor-utils` via ansible.builtin.apt, runs `aa-status --complaining` to count profiles currently in complain mode, and — only if at least one profile is complaining — runs `aa-enforce` on every profile file under `/etc/apparmor.d/` (maxdepth 1) whose content does not declare the `unconfined` flag, switching it to enforce mode. Finally it enables and starts the `apparmor` systemd service (only when `aa-status` succeeded, i.e. the kernel module is actually loaded/usable).

## Requirements

none

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

None — defaults/main.yml is empty (no role-specific variables declared), and there is no vars/ directory: the role behavior is fixed (install + enforce + enable), only the shared `success_run_flag` variable (handled in tasks/main.yml, common to Axione/lotusnoir roles) influences it.

### Notes

> No re-run/idempotence guard beyond apts natural idempotence and aa-enforce being skipped once no profile is left in complain mode — aa-enforce is only invoked when aa-status reports a non-zero complaining count (apparmor_status.stdout != "0"), so a second run is a no-op once all profiles are enforced.
>
> `aa-status --complaining` is treated as changed_when: false but failed_when only tolerates rc 0 or 3 — any other return code fails the play; rc 3 is apparmor's own convention when the module/service isn't fully usable yet.
>
> The aa-enforce step is a shell pipeline (find | xargs grep -L | xargs -r aa-enforce) with `set -o pipefail` and executable: /bin/bash — it is marked changed whenever the pipeline's exit code is non-zero (changed_when/failed_when both on enforce_apparmor_profiles.rc != 0), which conflates "something changed" with "something failed": a non-zero rc (e.g. no matching file for xargs) will also fail the task rather than just report no change.
>
> Enabling/starting the apparmor service is itself conditioned on apparmor_status.rc == 0 from the earlier aa-status call — if AppArmor isn't usable on the target (e.g. unprivileged container without the kernel module), install.yml installs the packages but silently skips both the enforce step and the service enable/start.
>
> Requires only ansible.builtin (apt, command, shell, systemd_service, file, copy) — no external collection dependency, and meta/main.yml declares dependencies: [].
>
> molecule/default runs against lotusnoir/ansible_molecule_test_images (debian13 by default, overridable via MOLECULE_DISTRIB), privileged with security_opts: apparmor:unconfined and cgroupns_mode: host — reflecting that exercising real AppArmor enforcement inside a test container needs relaxed container security itself; dedicated scenarios also exist per target (debian11, debian12, debian13, ubuntu22, ubuntu24, ubuntu26, all).
>

## Generated files layout

```
/var/cache/ansible/<role_name>   (success run flag, when success_run_flag is true, on Debian/RedHat)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml, success run flag) — no granular tags defined in this role. |

## Examples

Default behavior: install apparmor + apparmor-utils, enforce every non-unconfined profile under /etc/apparmor.d/, enable and start the apparmor service.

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

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
