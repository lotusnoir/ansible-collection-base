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

Deploys a script that collects established connections via conntrack (UDP and TCP, per source/destination IP and port, inbound and outbound) and exposes them as a Prometheus textfile metric (conntrack_connections_in/out), run continuously as a systemd service. With default variables, this role installs conntrack, deploys the collection script and its systemd unit, and starts it immediately with Prometheus textfile output enabled.

Installs conntrack, then runs a bash script as a systemd service. Every `conntrack_textfile_exporter_interval` seconds, the script lists the UDP and established TCP connections of each local address, adds the new ones to a reference file, and rewrites the metrics file read by the textfile collector of node_exporter.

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

### Output files

| Variable | Default | Description |
|----------|---------|--------------|
| `conntrack_textfile_exporter_log_file` | `/var/log/conntrack_textfile_exporter.log` | Reference file: every connection seen since its creation (direction, protocol, source, destination, port), one per line. |
| `conntrack_textfile_exporter_prometheus_file` | `/var/lib/node_exporter/conntrack_textfile_exporter.prom` | Prometheus textfile output path — point this to node_exporter's --collector.textfile.directory for the metrics to be scraped. Only written to when conntrack_textfile_exporter_textfile_prometheus is true. |
| `conntrack_textfile_exporter_textfile_prometheus` | `true` | If true, writes conntrack_connections_in/out{...} metric lines to conntrack_textfile_exporter_prometheus_file. If false, only the reference log file is maintained, with no Prometheus output. |

### Filtering

| Variable | Default | Description |
|----------|---------|--------------|
| `conntrack_textfile_exporter_udp_exclude` | `""` | Regex given to `grep -v` to exclude UDP connections, matched on `DIRECTION PROTOCOL SOURCE DESTINATION PORT`. Empty disables filtering. |
| `conntrack_textfile_exporter_tcp_exclude` | `""` | Same as conntrack_textfile_exporter_udp_exclude, for TCP. |

### Behavior

| Variable | Default | Description |
|----------|---------|--------------|
| `conntrack_textfile_exporter_interval` | `10` | Seconds between two reads of the connection table. A connection opened and closed in between can be missed. |
| `conntrack_textfile_exporter_reset_values` | `false` | Delete the reference and metrics files at every role run (which is then never without change). |
| `conntrack_textfile_exporter_count_values` | `false` | If true, the value of a metric is the sum of the connections counted at each read. If false, it is always 0: the metric only tells that the connection was seen. |

Internal variable: `conntrack_textfile_exporter_pkg` (vars/debian.yml, vars/redhat.yml), the packages of the conntrack and ip commands.

### Notes

> A connection is never removed from the files: they grow with the number of distinct peers. Use the exclude variables on servers reached by many clients, and `conntrack_textfile_exporter_reset_values` to start again.
>
> The counts depend on `conntrack_textfile_exporter_interval`: a connection open for a long time is counted at each read.
>
> The kernel only tracks connections when a firewall rule needs it.
>
> The service runs as root, needed to read the connection table.
>

## Generated files layout

```text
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
| `Restart conntrack_textfile_exporter` | Restarts the service when its script or its systemd unit changes. |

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

Exclude an internal network, and count the connections.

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

Write the metrics in another textfile directory of node_exporter.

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
