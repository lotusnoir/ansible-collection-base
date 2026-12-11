# ansible-apps_dnf_automatic

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_dnf_automatic-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_dnf_automatic)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_dnf_automatic.svg)](https://github.com/lotusnoir/ansible-apps_dnf_automatic/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_dnf_automatic?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_dnf_automatic)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_dnf_automatic)](https://galaxy.ansible.com/lotusnoir/apps_dnf_automatic)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs and configures dnf-automatic (or dnf5-plugin-automatic) on RedHat-family systems: deploys automatic.conf from role variables, manages the systemd timer schedule (including an override file), and handles unattended reboot behavior, with a compatibility shim for older dnf-automatic versions that do not support reboot natively.

Supports RedHat/Rocky/OracleLinux 8/9/10 (galaxy_info.platforms), validated by the shared check.yml distribution assertion. install.yml first detects the package manager generation (ansible_facts["pkg_mgr"] == "dnf4"/"dnf"/"dnf5") to pick the right package name (dnf-automatic vs dnf5-plugin-automatic) and systemd timer unit (dnf-automatic.timer vs dnf5-automatic.timer), installs that package, then templates /etc/dnf/automatic.conf from the role's dnf_automatic_* variables (commands/emitters/command/command_email/ email/base sections). It compares the installed package version against 4.14.0 (the version that introduced native reboot support in dnf-automatic) to decide between two mutually exclusive code paths: on older versions it deploys extra yum-utils-based service/timer units (dnf-automatic-reboot.service/.timer) to emulate reboot-after-update; on 4.14.0+ it removes those extra units if present (native reboot handling via automatic.conf's [commands] reboot setting is enough). Finally it starts and enables the systemd timer. Most configuration tasks are also check-mode aware (skipped when the package itself isn't installed yet in check mode).

## Requirements

none

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### [commands]

| Variable | Default | Description |
|----------|---------|--------------|
| `dnf_automatic_apply_updates` | `true` | Whether dnf-automatic actually applies the downloaded updates. |
| `dnf_automatic_download_updates` | `true` | Whether dnf-automatic downloads available updates. |
| `dnf_automatic_network_online_timeout` | `60` | Seconds to wait for network-online.target before running. |
| `dnf_automatic_random_sleep` | `0` | Maximum random delay (seconds) before running, to spread load across a fleet. |
| `dnf_automatic_upgrade_type` | `security` | Which updates to consider: default, security, or a specific advisory type. |
| `dnf_automatic_systemd_inhibit` | `true` | Use systemd-inhibit to prevent sleep/shutdown during the update run. |
| `dnf_automatic_reboot` | `never` | Reboot policy: never, when-needed, or when-changed — drives both automatic.conf and (on dnf-automatic >= 4.14.0) native reboot handling, or the legacy reboot timer below 4.14.0. |
| `dnf_automatic_reboot_command` | `shutdown -r +5 'Rebooting after applying package updates'` | Command executed to perform the reboot when dnf_automatic_reboot triggers it. |

### [emitters] / [command] / [command_email] / [email]

| Variable | Default | Description |
|----------|---------|--------------|
| `dnf_automatic_emit_via` | `stdio` | How results are reported: stdio, command, command_email, email, motd... |
| `dnf_automatic_system_name` | `{{ ansible_facts['nodename'] }}` | System name included in emitted reports. |
| `dnf_automatic_send_error_messages` | `false` | Whether to emit a report even when only errors occurred (no updates applied). |
| `dnf_automatic_command_format / dnf_automatic_stdin_format` | `cat` / `{body}` | Command and stdin template used when dnf_automatic_emit_via includes command. |
| `dnf_automatic_email_command_format / dnf_automatic_email_stdin_format` | `mail -Ssendwait -s {subject} -r {email_from} {email_to}` / `{body}` | Command and stdin template used when dnf_automatic_emit_via includes command_email. |
| `dnf_automatic_email_from / _host / _port / _tls / _to` | `root` / `localhost` / `25` / `no` / `root` | SMTP parameters used when dnf_automatic_emit_via includes email. |

### [base] and timer

| Variable | Default | Description |
|----------|---------|--------------|
| `dnf_automatic_base_overrides` | `{}` | Dict of arbitrary key/value pairs merged into the [base] section of automatic.conf, to override any dnf.conf setting not otherwise exposed as a dedicated variable. |
| `dnf_automatic_timer_OnCalendar` | `6:00` | Schedule for the main dnf-automatic(.timer)/dnf5-automatic.timer unit. Left at the default value, no override file is deployed/removed; any other value deploys a systemd timer override (OnCalendar=) under the unit's .d directory. |

### Legacy reboot support (dnf-automatic < 4.14.0 only)

| Variable | Default | Description |
|----------|---------|--------------|
| `dnf_automatic_reboot_dependencies` | `yum-utils` | Package providing /sbin/needs-restarting, installed only when the detected dnf-automatic version is older than 4.14.0 and native reboot handling is unavailable. |
| `dnf_automatic_reboot_OnCalendar` | `03:00` | Schedule for the legacy dnf-automatic-reboot.timer unit. |
| `dnf_automatic_reboot_AccuracySec` | `15s` | AccuracySec for the legacy reboot timer unit. |
| `dnf_automatic_reboot_Description` | `dnf-automatic-reboot` | Description field of the legacy reboot service/timer units. |
| `dnf_automatic_reboot_ExecStart` | `/bin/bash -c '/bin/needs-restarting -r || /sbin/reboot'` | Command run by the legacy dnf-automatic-reboot.service to reboot only if actually required. |

None — all OS-specific behavior is resolved at runtime from ansible_facts["pkg_mgr"] (dnf4/dnf/dnf5) directly inside install.yml, with no vars/ directory in this role.

### Notes

> Idempotent package-manager detection: dnf_automatic_package_name and dnf_automatic_systemd_timer are computed via set_fact from ansible_facts['pkg_mgr'] rather than being plain default variables — they cannot be meaningfully overridden by the caller.
>
> The reboot-handling branch is mutually exclusive and driven entirely by comparing the installed package's reported version against 4.14.0 (ansible_facts.packages via package_facts): below that version, legacy service/timer units are deployed; at or above, they are actively removed if present — switching RedHat major versions (which ship different dnf-automatic versions) can silently flip which code path runs.
>
> Configuration tasks are guarded by `when: not ansible_check_mode or (ansible_check_mode and not __install_package.changed)` — in check mode, if the package isn't already installed, all subsequent configuration/timer tasks are skipped since they'd fail against a non-existent package, which can give an incomplete check-mode diff on a first run.
>
> dnf_automatic_timer_OnCalendar left at its default ('6:00') means no override file is deployed at all; changing it both creates and later removes the override file depending on its current value, so the timer override directory is actively cleaned up if the variable is reset back to '6:00'.
>
> No signature/checksum verification step beyond normal dnf package management — updates themselves are fetched and verified through the standard dnf/rpm GPG trust chain, not something this role manages directly.
>
> Requires only ansible.builtin (package, package_facts, template, file, systemd) — no external collection dependency, and meta/main.yml declares dependencies: [].
>

## Generated files layout

```
/etc/dnf/automatic.conf
/etc/systemd/system/<dnf-automatic|dnf5-automatic>.timer.d/timer_oncalendar.conf   (only when dnf_automatic_timer_OnCalendar != "6:00")
/etc/systemd/system/dnf-automatic-reboot.service                                  (only when installed dnf-automatic version < 4.14.0)
/etc/systemd/system/dnf-automatic-reboot.timer                                    (only when installed dnf-automatic version < 4.14.0)
/var/cache/ansible/<role_name>   (success run flag, when success_run_flag is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml, success run flag) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Reload systemd` | Runs systemctl daemon-reload — notified whenever a systemd timer override file or the legacy reboot service/timer units are deployed or removed. |

## Examples

Default behavior: download and apply security updates daily at 6:00, report via stdio, never auto-reboot.

```yaml
---
- hosts: apps_dnf_automatic
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_dnf_automatic # or lotusnoir.base.apps_dnf_automatic
vars: {}

```

Apply all updates (not just security), reboot automatically when needed, and run at 03:30 instead of the default 6:00.

```yaml
---
- hosts: apps_dnf_automatic
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_dnf_automatic # or lotusnoir.base.apps_dnf_automatic
vars:
    dnf_automatic_upgrade_type: default
    dnf_automatic_reboot: when-needed
    dnf_automatic_timer_OnCalendar: "03:30"

```

Send the update report by e-mail instead of stdio.

```yaml
---
- hosts: apps_dnf_automatic
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_dnf_automatic # or lotusnoir.base.apps_dnf_automatic
vars:
    dnf_automatic_emit_via: email
    dnf_automatic_email_to: "ops@example.com"
    dnf_automatic_email_host: "smtp.example.com"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
