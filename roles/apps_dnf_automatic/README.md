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

Installs and configures dnf-automatic on RedHat family: `automatic.conf`, the schedule of its systemd timer, and the automatic reboot, including for the versions of dnf-automatic which do not support it (EL8).

The reboot is handled by dnf-automatic itself from version 4.14.0 (EL9 and later). On EL8 (4.7.0), the role deploys `dnf-automatic-reboot.timer` instead, which reboots at `dnf_automatic_reboot_on_calendar` if `needs-restarting -r` asks for it. It is only enabled when `dnf_automatic_reboot` is not `never`.

## Requirements

none

## Supported platforms

| OS | Versions |
|----|----------|
| Rocky | 8, 9, 10 |
| OracleLinux | 8, 9, 10 |
| RedHat | 8, 9, 10 |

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
| `dnf_automatic_systemd_inhibit` | `true` | Use systemd-inhibit to prevent sleep/shutdown during the update run (only for the dnf-automatic versions which support it, ignored by the others). |
| `dnf_automatic_reboot` | `never` | Reboot policy: `never`, `when-needed` or `when-changed`. On EL8, `when-changed` behaves like `when-needed`. |
| `dnf_automatic_reboot_command` | `shutdown -r +5 'Rebooting after applying package updates'` | Reboot command (not used on EL8, see `dnf_automatic_reboot_exec_start`). |

### [emitters] / [command] / [command_email] / [email]

| Variable | Default | Description |
|----------|---------|--------------|
| `dnf_automatic_emit_via` | `stdio` | How results are reported: stdio, command, command_email, email, motd... |
| `dnf_automatic_system_name` | `{{ ansible_facts['nodename'] }}` | System name included in emitted reports. |
| `dnf_automatic_send_error_messages` | `false` | Also send a report when an error occurred. |
| `dnf_automatic_command_format / dnf_automatic_stdin_format` | `cat` / `{body}` | Command and stdin template used when dnf_automatic_emit_via includes command. |
| `dnf_automatic_email_command_format / dnf_automatic_email_stdin_format` | `mail -Ssendwait -s {subject} -r {email_from} {email_to}` / `{body}` | Command and stdin template used when dnf_automatic_emit_via includes command_email. |
| `dnf_automatic_email_from / _host / _port / _tls / _to` | `root` / `localhost` / `25` / `no` / `root` | SMTP parameters used when dnf_automatic_emit_via includes email. |

### [base] and timer

| Variable | Default | Description |
|----------|---------|--------------|
| `dnf_automatic_base_overrides` | `{}` | Dict of arbitrary key/value pairs merged into the [base] section of automatic.conf, to override any dnf.conf setting not otherwise exposed as a dedicated variable. |
| `dnf_automatic_timer_on_calendar` | `6:00` | Time of the daily run (`HH:MM`), to which the packaged timer adds a random delay of up to 60 minutes. The default is the packaged schedule; any other value deploys a systemd drop-in. |

### Reboot timer (EL8 only)

| Variable | Default | Description |
|----------|---------|--------------|
| `dnf_automatic_reboot_dependencies` | `yum-utils` | Package providing `needs-restarting`. |
| `dnf_automatic_reboot_on_calendar` | `03:00` | Schedule of `dnf-automatic-reboot.timer`, to set after the end of the updates. |
| `dnf_automatic_reboot_accuracy_sec` | `15s` | AccuracySec for the legacy reboot timer unit. |
| `dnf_automatic_reboot_description` | `dnf-automatic-reboot` | Description field of the legacy reboot service/timer units. |
| `dnf_automatic_reboot_exec_start` | `/bin/bash -c '/bin/needs-restarting -r; [ $$? -ne 1 ] \|\| /sbin/reboot'` | Command run by `dnf-automatic-reboot.service`: reboots only when `needs-restarting` returns 1 (reboot required), not when it is missing. |

### Notes

> Updates are applied by default (`dnf_automatic_apply_updates: true`), limited to security advisories. Rocky Linux and Oracle Linux publish them in their repositories; a mirror without `updateinfo` metadata gives no update at all.
>
> `dnf_automatic_random_sleep` is ignored when dnf-automatic is started by its timer: the delay comes from `RandomizedDelaySec` in the timer.
>
> In check mode, the configuration is skipped as long as the package is not installed.
>
> Package and timer names are chosen from `ansible_facts.pkg_mgr` (`dnf-automatic`, or `dnf5-plugin-automatic` with dnf5).
>

## Generated files layout

```text
/etc/dnf/automatic.conf
/etc/systemd/system/<dnf-automatic|dnf5-automatic>.timer.d/timer_oncalendar.conf   (only when dnf_automatic_timer_on_calendar != "6:00")
/etc/systemd/system/dnf-automatic-reboot.service                                  (EL8 only)
/etc/systemd/system/dnf-automatic-reboot.timer                                    (EL8 only)
/var/cache/ansible/<role_name>   (success run flag, when success_run_flag is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml, success run flag) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Reload systemd` | Runs systemctl daemon-reload when a timer drop-in or a reboot unit changes. |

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
    dnf_automatic_timer_on_calendar: "03:30"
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
