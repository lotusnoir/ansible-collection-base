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

Installs and configures Elastic Agent as a standalone or Fleet-managed agent: downloads a release tarball from Elastic's official artifacts (or a local mirror), installs it via the official `elastic-agent install` CLI, deploys elastic-agent.yml and inputs.d/*.json from role variables, and optionally disables swap via a systemd override.

Supports Ubuntu (focal, jammy, noble, resolute), Debian (bullseye, bookworm, trixie) and RedHat/Rocky/OracleLinux (8, 9, 10), validated by the shared check.yml distribution assertion, with OS-specific variables loaded via the usual first-found vars/ lookup. install.yml checks for an existing `/usr/bin/elastic-agent` binary; if `elastic_agent_version` is "latest", it resolves the current tag via the GitHub releases API (internet origin only). The install itself (tasks/install_src.yml — only method currently supported) is skipped entirely when the binary already exists, its reported version already matches elastic_agent_version, and elastic_agent_install_force is false. Otherwise it creates a dedicated user if elastic_agent_user is not root, installs archive-handling packages (bzip2/gzip/unzip/tar), fetches the release tarball (from the host itself, from the Ansible controller then copied over, or from a local file), uninstalls any previous installation, unpacks the tarball, and runs `elastic-agent install --non-interactive` (with optional elastic_agent_install_flags, e.g. Fleet enrollment or Fleet Server bootstrap flags) to register it as a systemd service. install.yml then templates elastic-agent.yml and inputs.d/*.json (standalone configuration — not used for pure Fleet-managed enrollment), cleans up temporary download/extraction artifacts, and optionally deploys a systemd override disabling swap for the elastic-agent service.

## Requirements
- A systemd-based target OS (elastic-agent is installed/managed as a systemd unit)
- Outbound HTTPS access to artifacts.elastic.co (and api.github.com for version resolution) when elastic_agent_install_origin: internet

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
| `elastic_agent_group / elastic_agent_user` | `root` / `root` | System account elastic-agent runs/is installed as. Left at root by default (unlike other Axione src-install roles) — set to a non-root pair to trigger dedicated user creation (create_user.yml). |
| `elastic_agent_install_origin` | `internet` | `internet` downloads the release tarball from elastic_agent_dl_url; `local` copies it instead from elastic_agent_local_files. |
| `elastic_agent_dl_executor` | `host` | Only used when elastic_agent_install_origin is 'internet'. `host` downloads directly on the target host; `localhost` downloads on the Ansible controller first, then copies it to the target. |
| `elastic_agent_version` | `9.0.3` | Elastic Agent version to install (or 'latest', resolved dynamically via the GitHub releases API when elastic_agent_install_origin is internet). |
| `elastic_agent_distrib` | `linux` | OS component of the release archive file name. |
| `elastic_agent_arch` | `x86_64` | Architecture component of the release archive file name — not auto-detected from ansible_facts.architecture, unlike some sibling roles. |
| `elastic_agent_pkg_name` | `elastic-agent-{{ elastic_agent_version }}-{{ elastic_agent_distrib }}-{{ elastic_agent_arch }}.tar.gz` | Release archive file name, built from version/distrib/arch. |
| `elastic_agent_dl_url` | `https://artifacts.elastic.co/downloads/beats/elastic-agent/{{ elastic_agent_pkg_name }}` | Download URL used when elastic_agent_install_origin is 'internet' — downloads are checksum-verified against the companion `.sha512` file published alongside the artifact. |
| `elastic_agent_temp_dir` | `/tmp` | Working directory on the target host for downloading/copying and unarchiving the release package. |
| `elastic_agent_local_files` | `~/Downloads/shared-files/{{ role_path | basename }}/{{ elastic_agent_pkg_name }}` | Path on the Ansible controller to the release archive, used when elastic_agent_install_origin is 'local'. |

### Configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `elastic_agent_disable_swap` | `false` | If true, deploys a systemd override (/etc/systemd/system/elastic-agent.service.d/limits.conf) setting MemorySwapMax=0 for the elastic-agent service. |
| `elastic_agent_config_path` | `/opt/Elastic/Agent` | Base directory where elastic-agent.yml and inputs.d/*.json are deployed (standard install location used by the official elastic-agent installer). |
| `elastic_agent_install_flags` | `` | Extra flags appended to `elastic-agent install --non-interactive`, e.g. --fleet-server-es=, --fleet-server-service-token=, --fleet-server-policy=, --url=/--enrollment-token= for Fleet enrollment, or --install-servers for a Fleet Server node. |
| `elastic_agent_config` | `` | Raw YAML content (inputs/outputs) rendered as-is to elastic-agent.yml via a template — standalone mode only; left empty, no elastic-agent.yml is deployed at all (e.g. pure Fleet-managed agents configured entirely through elastic_agent_install_flags). |
| `elastic_agent_config_d` | `[]` | List of {name, content} entries, each rendered to inputs.d/<name>.json — additional standalone input definitions (filestream, syslog, docker log collection, etc.). |

_elastic_agent_default_version and _elastic_agent_release_api_url (internal, vars/main.yml-style, used only inside install_src.yml): _elastic_agent_release_api_url is the GitHub API endpoint queried to resolve elastic_agent_version: latest into a concrete tag when elastic_agent_install_origin is internet; _elastic_agent_default_version is the fallback value used if that API call fails. Not meant to be overridden directly.

### Notes

> Idempotent: install_src.yml skips the entire install block when /usr/bin/elastic-agent already exists and its reported version (elastic-agent version | grep Binary) already matches elastic_agent_version, unless elastic_agent_install_force is true.
>
> GitHub API resolution for elastic_agent_version: latest has no authentication and uses failed_when: false — a transient GitHub API rate-limit or outage silently falls back to _elastic_agent_default_version rather than failing the play; pin an explicit elastic_agent_version in constrained/offline/rate-limited environments.
>
> Download checksum verification relies on Elastic publishing a `.sha512` file alongside each release artifact (checksum: 'sha512:{{ elastic_agent_dl_url }}.sha512') — this only applies to the internet origin; a local archive (elastic_agent_install_origin: local) is copied as-is with no checksum check.
>
> elastic_agent_user/elastic_agent_group default to root (unlike sibling src-install roles that default to a dedicated service account) — dedicated user creation (create_user.yml) only runs when explicitly set to a non-root pair.
>
> Any pre-existing installation is uninstalled (tasks/uninstall.yml) before unpacking and re-running the official installer — this is a full reinstall, not an in-place binary swap.
>
> elastic_agent_install_method only supports 'src' in the current implementation — the variable exists as a switch in tasks/install.yml but no alternative method (e.g. a package-repo based install) is implemented yet.
>
> No re-run/idempotence guard on elastic_agent_config / elastic_agent_config_d templating itself beyond the normal template module idempotence — these always run (when non-empty) regardless of whether the binary install step actually executed.
>
> Requires only ansible.builtin (stat, shell, uri, set_fact, include_tasks, file, package, copy, get_url, unarchive, template, service) — no external collection dependency, and meta/main.yml declares dependencies: [].
>

## Generated files layout

```
/usr/bin/elastic-agent
{{ elastic_agent_config_path }}/elastic-agent.yml                 (when elastic_agent_config is non-empty)
{{ elastic_agent_config_path }}/inputs.d/<name>.json              (one per elastic_agent_config_d entry)
/etc/systemd/system/elastic-agent.service
/etc/systemd/system/elastic-agent.service.d/limits.conf           (when elastic_agent_disable_swap is true)
/var/cache/ansible/<role_name>   (success run flag, when success_run_flag is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, OS vars loading, install.yml, success run flag) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart elastic-agent` | Restarts the elastic-agent systemd service — notified when elastic-agent.yml or an inputs.d/*.json file changes. |

## Examples

Default behavior: install Elastic Agent 9.0.3 standalone, downloaded directly by the managed host, with no configuration deployed yet.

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
