# ansible-apps_elastic_agent

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_elastic_agent-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_elastic_agent)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_elastic_agent.svg)](https://github.com/lotusnoir/ansible-apps_elastic_agent/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_elastic_agent?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_elastic_agent)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_elastic_agent)](https://galaxy.ansible.com/lotusnoir/apps_elastic_agent)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs and configures Elastic Agent as a standalone or Fleet-managed agent: downloads a release tarball from Elastic's official artifacts (or a local mirror), installs it via the official `elastic-agent install` CLI, deploys elastic-agent.yml and inputs.d/*.yml from role variables, and optionally disables swap via a systemd override.

Downloads the release tarball (by the host, by the Ansible controller, or from a local file), checks its SHA512 and runs the official `elastic-agent install`, which creates the systemd service. The install is skipped when the installed version is already `elastic_agent_version`. `elastic-agent.yml` and `inputs.d/*.yml` are for standalone agents; a Fleet-managed agent is enrolled with `elastic_agent_install_flags`.

## Requirements

- A systemd-based target OS (elastic-agent is installed/managed as a systemd unit)
- Outbound HTTPS access to artifacts.elastic.co (and api.github.com for version resolution) when elastic_agent_install_origin: internet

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

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `elastic_agent_install_method` | `src` | Install method. Currently only `src` (binary tarball + official elastic-agent install CLI) is implemented — tasks/install.yml only branches on this value to call install_src.yml. |
| `elastic_agent_install_force` | `false` | Force re-install/re-download even if the detected installed version already matches elastic_agent_version. |

### src install method

| Variable | Default | Description |
|----------|---------|--------------|
| `elastic_agent_group / elastic_agent_user` | `root` / `root` | Owner of the configuration files, created when it is not root. The service itself runs as root, unless `--unprivileged` is given in elastic_agent_install_flags: set then `elastic-agent-user` / `elastic-agent`. |
| `elastic_agent_install_origin` | `internet` | `internet` downloads the release tarball from elastic_agent_dl_url; `local` copies it instead from elastic_agent_local_files. |
| `elastic_agent_dl_executor` | `host` | Only used when elastic_agent_install_origin is 'internet'. `host` downloads directly on the target host; `localhost` downloads on the Ansible controller first, then copies it to the target. |
| `elastic_agent_version` | `9.6.0` | Elastic Agent version to install (or 'latest', resolved dynamically via the GitHub releases API when elastic_agent_install_origin is internet). |
| `elastic_agent_distrib` | `linux` | OS component of the release archive file name. |
| `elastic_agent_arch` | `x86_64` | Architecture component of the release archive file name — not auto-detected from ansible_facts.architecture, unlike some sibling roles. |
| `elastic_agent_pkg_name` | `elastic-agent-{{ elastic_agent_version }}-{{ elastic_agent_distrib }}-{{ elastic_agent_arch }}.tar.gz` | Release archive file name, built from version/distrib/arch. |
| `elastic_agent_dl_url` | `https://artifacts.elastic.co/downloads/beats/elastic-agent/{{ elastic_agent_pkg_name }}` | Download URL used when elastic_agent_install_origin is 'internet' — downloads are checksum-verified against the companion `.sha512` file published alongside the artifact. |
| `elastic_agent_temp_dir` | `/tmp` | Parent of the temporary directory used on the target host (about 2 GB, must not be mounted noexec), and download directory on the controller with `elastic_agent_dl_executor: localhost`. |
| `elastic_agent_local_files` | `~/Downloads/shared-files/{{ role_path \| basename }}/{{ elastic_agent_pkg_name }}` | Path on the Ansible controller to the release archive, used when elastic_agent_install_origin is 'local'. |

### Configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `elastic_agent_disable_swap` | `false` | If true, deploys a systemd override (/etc/systemd/system/elastic-agent.service.d/limits.conf) setting MemorySwapMax=0 for the elastic-agent service; if false, this override is removed. |
| `elastic_agent_config_path` | `/opt/Elastic/Agent` | Base directory where elastic-agent.yml and inputs.d/*.yml are deployed (install location of the official installer: to change it, also give `--base-path` in elastic_agent_install_flags). |
| `elastic_agent_install_flags` | `` | Extra flags appended to `elastic-agent install --non-interactive`, e.g. --fleet-server-es=, --fleet-server-service-token=, --fleet-server-policy=, --url=/--enrollment-token= for Fleet enrollment, or --install-servers for a Fleet Server node. Only used when the agent is installed or upgraded. |
| `elastic_agent_config` | `` | Raw YAML content (inputs/outputs) rendered as-is to elastic-agent.yml via a template — standalone mode only; left empty, no elastic-agent.yml is deployed at all (e.g. pure Fleet-managed agents configured entirely through elastic_agent_install_flags). |
| `elastic_agent_config_d` | `[]` | List of {name, content} entries, each rendered to inputs.d/<name>.yml  — additional standalone input definitions (filestream, syslog, docker log collection, etc.). |

Internal variable (`vars/main.yml`): `_elastic_agent_release_api_url`, the GitHub API endpoint used to resolve `elastic_agent_version: latest`.

### Notes

> **An upgrade is a full reinstall**: the previous agent is stopped and its directory removed (state, Fleet enrollment, agent ID). Keep valid enrollment flags in `elastic_agent_install_flags` when changing the version of a Fleet-managed agent, or upgrade it from Fleet.
>
> `latest` is resolved by the GitHub API without authentication (60 requests per hour and per IP address): the role fails if it does not answer after 3 tries.
>
> The task running `elastic-agent install` is hidden (`no_log`) when flags are given, because they usually hold a token. On failure, look at `journalctl -u elastic-agent` or run the command by hand.
>
> A local archive (`elastic_agent_install_origin: local`) is not checked.
>
> Configuration files are readable by their owner only (0600) and hidden from `--diff`.
>
> Files removed from `elastic_agent_config_d` are not deleted from the host.
>

## Generated files layout

```text
/usr/bin/elastic-agent
{{ elastic_agent_config_path }}/elastic-agent.yml                 (when elastic_agent_config is non-empty)
{{ elastic_agent_config_path }}/inputs.d/<name>.yml               (one per elastic_agent_config_d entry)
/etc/systemd/system/elastic-agent.service
/etc/systemd/system/elastic-agent.service.d/limits.conf           (when elastic_agent_disable_swap is true)
/var/cache/ansible/<role_name>   (success run flag, when success_run_flag is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml, success run flag) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart elastic-agent` | Reloads systemd and restarts the service — notified when elastic-agent.yml, an inputs.d/*.yml file or the swap override changes. |

## Examples

Default behavior: install Elastic Agent 9.6.0 standalone, downloaded directly by the managed host, with no configuration deployed yet.

```yaml
---
- hosts: apps_elastic_agent
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_elastic_agent # or lotusnoir.base.apps_elastic_agent
  vars: {}
```

Install and enroll the agent into a Fleet server via install flags instead of a standalone elastic-agent.yml.

```yaml
---
- hosts: apps_elastic_agent
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_elastic_agent # or lotusnoir.base.apps_elastic_agent
  vars:
    elastic_agent_install_flags: "--url=https://kibana.example.com:443 --enrollment-token=XXXXXXXXXXXXXXXXXXXX"
```

Standalone configuration with a filestream input, an extra syslog input via config.d, and swap disabled for the service.

```yaml
---
- hosts: apps_elastic_agent
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_elastic_agent # or lotusnoir.base.apps_elastic_agent
  vars:
    elastic_agent_disable_swap: true
    elastic_agent_config: |
      inputs:
        - type: filestream
          id: app-logs
          paths:
            - /var/log/myapp/*.log
      outputs:
        default:
          type: logstash
          hosts:
            - "logstash-aggregator:5044"
    elastic_agent_config_d:
      - name: syslog
        content: |
          inputs:
            - type: syslog
              id: syslog
              format: auto
              protocol.udp:
                path: "localhost:5142"
```

Pin a specific version and download it via the Ansible controller first, then copy it to the target — useful when targets have no direct internet access.

```yaml
---
- hosts: apps_elastic_agent
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_elastic_agent # or lotusnoir.base.apps_elastic_agent
  vars:
    elastic_agent_version: "8.15.3"
    elastic_agent_dl_executor: localhost
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
