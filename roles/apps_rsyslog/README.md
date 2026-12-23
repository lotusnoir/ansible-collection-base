# ansible-apps_rsyslog

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_rsyslog-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_rsyslog)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_rsyslog.svg)](https://github.com/lotusnoir/ansible-apps_rsyslog/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_rsyslog?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_rsyslog)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_rsyslog)](https://galaxy.ansible.com/lotusnoir/apps_rsyslog)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs rsyslog and manages its main configuration and the files of `/etc/rsyslog.d/`.

Installs rsyslog and manages its global configuration, custom rule
fragments, and removals. Every configuration change is deployed,
checked with `rsyslogd -N1`, and automatically rolled back to
the last known-good configuration if validation fails, before any
restart.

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

### Service account

| Variable | Default | Description |
|----------|---------|--------------|
| `rsyslog_user` | `root` | Owner applied to rendered configuration files. rsyslog itself must run as root to read `/dev/log`, kernel logs, and arbitrary file paths via `imfile`/`imklog`. |
| `rsyslog_group` | `adm` (Debian family) / `root` (RedHat family) | Group applied to rendered configuration files. |

### Main rsyslog.conf

| Variable | Default | Description |
|----------|---------|--------------|
| `rsyslog_working_dir` | `"/var/spool/rsyslog"` | rsyslog's `$WorkDirectory`, created with mode `0750`. |
| `rsyslog_modules_conf` | see `defaults/main.yml` | Raw config block loading the input modules: `imuxsock` and `imklog` on Debian family, `imjournal` on RedHat family. `imfile` is added when `rsyslog_d_custom` is not empty. |
| `rsyslog_global_conf` | see `defaults/main.yml` | Raw global directives block (file ownership/modes, work directory, `$IncludeConfig`). `$DirCreateMode`/`$FileCreateMode` must use the legacy 3-digit octal format (e.g. `0755`) — a 4-digit value with the setgid bit (e.g. `2755`) is rejected. |
| `rsyslog_rules_conf` | see `defaults/main.yml` | Raw rules block (standard auth/syslog/kern/mail routing). |

### Custom configuration fragments

| Variable | Default | Description |
|----------|---------|--------------|
| `rsyslog_d_custom` | `[]` | List of `{name, content}` objects, each rendered to `/etc/rsyslog.d/<name>.conf`. See `defaults/main.yml` for extensive commented-out examples (systemd noise filtering, apt/sssd/ipa log ingestion via `imfile`, forwarding, etc.). |
| `rsyslog_d_remove` | `[]` | List of filenames under `/etc/rsyslog.d/` to remove, before any validation. |

All raw config blocks (`rsyslog_modules_conf`, `rsyslog_global_conf`,
`rsyslog_rules_conf`) are validated as a whole with `rsyslogd -N1`
once written to `/etc/rsyslog.conf`, and again after any
`rsyslog_d_custom` fragments are applied. A failed validation rolls
the configuration back automatically to the last successful backup —
the play then fails loudly rather than leaving a broken or
half-applied config in place.

### Notes

> `$DirCreateMode`/`$FileCreateMode` only accept the legacy 3-digit octal format (e.g. `0755`); a 4-digit value with the setgid bit (e.g. `2755`) causes a config syntax error.
>
> imklog's `permitnonkernelfacility` is not a valid `module()`-level parameter in current rsyslog — it was only ever a legacy `$klogpermitnonkernelfacility` directive. Don't add it back to `rsyslog_modules_conf`.
>
> Loading `imfile` without at least one `input(type="imfile" ...)` fragment produces a harmless 'no files configured to be monitored' warning during validation — it does not fail the play.
>
> On RedHat family, loading `imuxsock` without `SysSock.Use="off"` takes `/dev/log` from journald: `journalctl` then misses every syslog message (sshd, sudo...), and rsyslog misses the output of the services. The role reads the journal instead, and gives `/dev/log` back to journald on hosts configured by a previous version.
>
> The log files are the Debian ones (`/var/log/syslog`, `/var/log/auth.log`...) on every distribution. On RedHat family, the packaged logrotate configuration does not rotate them.
>

## Generated files layout

```text
/etc/rsyslog.conf
/etc/rsyslog.conf.<pid>.<timestamp>~   # automatic backup kept from the last successful change
/etc/rsyslog.d/<name>.conf             # one per rsyslog_d_custom entry

```

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart rsyslog` | Restarts rsyslog after any validated configuration change, then notifies the handlers below. |
| `Look for /dev/log / Give /dev/log back to journald` | RedHat family: restores the `/dev/log` link of journald if rsyslog removed it. |
| `Verify rsyslog is running` | Notified by `Restart rsyslog`; fails if the service is not active afterwards. |

## Examples

Minimal install with default routing rules.

```yaml
---
- hosts: apps_rsyslog
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_rsyslog # or lotusnoir.base.apps_rsyslog
```

Add a custom fragment ignoring noisy systemd GnuPG messages and ingesting apt logs via imfile.

```yaml
---
- hosts: apps_rsyslog
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_rsyslog # or lotusnoir.base.apps_rsyslog
  vars:
    rsyslog_d_custom:
      - name: "10-ignore-systemd-gpg.conf"
        content: |
          if ($programname == "systemd") and ($msg contains "Listening on GnuPG" or $msg contains "Closed GnuPG") then stop
      - name: "20-apt.conf"
        content: |
          input(type="imfile"
            File="/var/log/apt/history.log"
            Tag="apt"
            Severity="notice"
            Facility="local3"
          )
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
