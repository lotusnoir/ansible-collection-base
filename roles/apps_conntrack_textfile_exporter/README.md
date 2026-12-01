# ansible-apps_conntrack_textfile_exporter

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_conntrack_textfile_exporter-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_conntrack_textfile_exporter)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_conntrack_textfile_exporter.svg)](https://github.com/lotusnoir/ansible-apps_conntrack_textfile_exporter/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_conntrack_textfile_exporter?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_conntrack_textfile_exporter)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_conntrack_textfile_exporter)](https://galaxy.ansible.com/lotusnoir/apps_conntrack_textfile_exporter)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Deploys a script that collects established connections via conntrack (UDP and TCP, per source/destination IP and port, inbound and outbound) and exposes them as a Prometheus textfile metric (conntrack_connections_in/out), run continuously as a systemd service (Restart=always, no timer — the script itself is expected to loop). With default variables, this role installs conntrack, deploys the collection script and its systemd unit, and starts it immediately with Prometheus textfile output enabled.

Supports Ubuntu (focal, jammy, noble, resolute), Debian (buster, bullseye, bookworm, trixie) and Rocky/OracleLinux (8, 9, 10) — no RedHat platform entry in meta/main.yml despite vars/redhat.yml existing (see Notes). The conntrack package (conntrack on Debian/Ubuntu, conntrack-tools on RedHat family, resolved via the standard first_found OS-variable mechanism) is installed, then a bash script (conntrack_textfile_exporter.sh) is deployed to /usr/local/bin and run continuously as a systemd service (root user, Restart=always). The script polls `conntrack -L` per local IP/protocol/direction, deduplicates entries against a persistent reference log file, and optionally writes a Prometheus textfile metric for node_exporter's textfile collector.

## Requirements

none

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Output files

| Variable | Default | Description |
|----------|---------|--------------|
| `conntrack_textfile_exporter_log_file` | `/var/log/conntrack_textfile_exporter.log` | Persistent reference file used by the script to track already-seen connections (protocol/source/destination/port/direction) and avoid duplicate Prometheus metric lines across polling cycles. |
| `conntrack_textfile_exporter_prometheus_file` | `/var/lib/node_exporter/conntrack_textfile_exporter.prom` | Prometheus textfile output path — point this to node_exporter's --collector.textfile.directory for the metrics to be scraped. Only written to when conntrack_textfile_exporter_textfile_prometheus is true. |
| `conntrack_textfile_exporter_textfile_prometheus` | `true` | If true, writes conntrack_connections_in/out{...} metric lines to conntrack_textfile_exporter_prometheus_file. If false, only the reference log file is maintained, with no Prometheus output. |

### Filtering

| Variable | Default | Description |
|----------|---------|--------------|
| `conntrack_textfile_exporter_udp_exclude` | `""` | Regex passed to `grep -v` to exclude matching UDP connection lines (protocol/source/destination/port) before processing — e.g. to filter out noisy, high-cardinality or expected traffic. Empty disables filtering. |
| `conntrack_textfile_exporter_tcp_exclude` | `""` | Same as conntrack_textfile_exporter_udp_exclude, applied to the TCP collection pass. |

### Behavior

| Variable | Default | Description |
|----------|---------|--------------|
| `conntrack_textfile_exporter_reset_values` | `false` | If true, deletes both the reference log file and the Prometheus output file on every role run before the script is (re)installed — forces a clean slate instead of accumulating history across deployments. |
| `conntrack_textfile_exporter_count_values` | `false` | If true, each connection line keeps a running occurrence count (incremented on each sighting) instead of a flat presence marker. Disabled by default: the comment in defaults/main.yml notes that the extra sed operations required to maintain counts can trigger EDR/security-monitoring alerts on some hardened hosts. |

conntrack_textfile_exporter_pkg (vars/debian.yml, vars/redhat.yml, internal): name of the package providing the conntrack CLI tool — conntrack (Debian/Ubuntu) or conntrack-tools (RedHat family). Not meant to be overridden directly; override the underlying vars file if a different package name applies to a target.

### Notes

> meta/main.yml declares Rocky and OracleLinux (8, 9, 10) but no RedHat platform entry, while vars/redhat.yml exists and is keyed on os_family (covering RedHat too via the first_found fallback chain) — likely an oversight; add a RedHat platforms entry to meta/main.yml if RHEL itself needs to be officially supported and tested, not just Rocky/OracleLinux.
>
> No systemd timer or interval configuration: the script is expected to run continuously as a long-lived process (Restart=always) rather than being invoked periodically — there is no visible internal loop/sleep shown in the reviewed portion of conntrack_textfile_exporter.sh.j2; confirm the script's own looping behavior (or lack thereof) before relying on continuous metric freshness in production.
>
> conntrack_textfile_exporter_count_values is disabled by default specifically because of EDR/security-monitoring false positives caused by the extra `sed -i` calls needed to maintain per-connection occurrence counts — enable with caution on hosts with endpoint security monitoring.
>
> The reference log file and Prometheus output file grow unbounded over time (new unique connection tuples are only appended, never pruned) unless conntrack_textfile_exporter_reset_values is used on redeploy — there is no automatic rotation or expiry of stale entries visible in the installed task set.
>
> The systemd unit runs the script as root with no sandboxing directives (no ProtectSystem, NoNewPrivileges, etc.) — acceptable given conntrack requires elevated privileges to read connection tracking tables, but worth keeping in mind for hardening audits.
>
> Temporary working files (/tmp/current_ips_udp_OUT.txt, _IN.txt, and their TCP equivalents) are written to a shared, predictable path in /tmp without any process-specific naming — a minor risk on a host where another process/user could race or tamper with these files between write and read.
>

## Generated files layout

```
/usr/local/bin/conntrack_textfile_exporter.sh                 (always)
/etc/systemd/system/conntrack_textfile_exporter.service       (always)
{{ conntrack_textfile_exporter_log_file }}                    (created/appended by the running script, reset if conntrack_textfile_exporter_reset_values is true)
{{ conntrack_textfile_exporter_prometheus_file }}              (created/appended by the running script when conntrack_textfile_exporter_textfile_prometheus is true, reset if conntrack_textfile_exporter_reset_values is true)
/var/cache/ansible/<role_name>                                 (success run flag, when success_run_flag is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, OS vars loading, install.yml, success run flag) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart conntrack_textfile_exporter` | Restarts the conntrack_textfile_exporter service — notified when the systemd unit file changes (not notified when the script itself changes, see Notes). |

## Examples

Default behavior: install conntrack, deploy and start the collection script with Prometheus textfile output enabled, no filtering, no connection counting.

```yaml
---
- hosts: apps_conntrack_textfile_exporter
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_conntrack_textfile_exporter # or lotusnoir.base.apps_conntrack_textfile_exporter
vars: {}

```

Exclude internal/loopback-range noise from both UDP and TCP collection, and keep a running occurrence count per connection instead of a flat presence marker (only on hosts without EDR sensitivity to frequent sed operations).

```yaml
---
- hosts: apps_conntrack_textfile_exporter
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_conntrack_textfile_exporter # or lotusnoir.base.apps_conntrack_textfile_exporter
vars:
    conntrack_textfile_exporter_udp_exclude: "10\\.0\\.0\\."
    conntrack_textfile_exporter_tcp_exclude: "10\\.0\\.0\\."
    conntrack_textfile_exporter_count_values: true

```

Force a clean slate on redeploy, discarding all previously accumulated connection history instead of appending to it.

```yaml
---
- hosts: apps_conntrack_textfile_exporter
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_conntrack_textfile_exporter # or lotusnoir.base.apps_conntrack_textfile_exporter
vars:
    conntrack_textfile_exporter_reset_values: true

```

Only produce the Prometheus textfile metric, without needing node_exporter's textfile collector to read from a non-default path.

```yaml
---
- hosts: apps_conntrack_textfile_exporter
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_conntrack_textfile_exporter # or lotusnoir.base.apps_conntrack_textfile_exporter
vars:
    conntrack_textfile_exporter_prometheus_file: "/var/lib/node_exporter/textfile_collector/conntrack.prom"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
