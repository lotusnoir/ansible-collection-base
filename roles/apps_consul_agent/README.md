# ansible-apps_consul_agent

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_consul_agent-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_consul_agent)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_consul_agent.svg)](https://github.com/lotusnoir/ansible-apps_consul_agent/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_consul_agent?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_consul_agent)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_consul_agent)](https://galaxy.ansible.com/lotusnoir/apps_consul_agent)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs and configures a HashiCorp Consul agent, either from the official HashiCorp package repository (apt/dnf) or by downloading a release archive from source (GitHub releases, a specific host, or a local file), with systemd service management, HCL main config and optional JSON config.d service definitions. With default variables, this role installs the latest Consul release via the src method and starts a client agent bound to the hosts default IPv4 address.

Supports Ubuntu (focal, jammy, noble, resolute), Debian (bullseye, bookworm, trixie) and RedHat/Rocky/OracleLinux (8, 9, 10). Two mutually exclusive install methods, selected via consul_agent_install_method: "repo" (install_repo.yml — adds the official HashiCorp apt/dnf repository with its GPG key, then installs the consul package) or "src" (install_src.yml — downloads a release zip archive, either from GitHub via consul_agent_dl_url (resolving "latest" through the GitHub releases API), from a specific internet host (consul_agent_dl_executor: host), or from a local file (consul_agent_install_origin: local), then unzips and installs the binary directly, with a dedicated system user/group and an optional version-named symlink). Installation (either method) is skipped when the target binary/package is already present, unless consul_agent_install_force is true or (src method only) the installed version differs from consul_agent_version. Configuration (consul.hcl main config, optional config.d JSON service definitions, systemd unit) and service start/enable are applied identically regardless of install method.

## Requirements

none

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Install method

| Variable | Default | Description |
|----------|---------|--------------|
| `consul_agent_install_method` | `src` | "src" downloads and installs a release archive directly (GitHub, a specific host, or a local file); "repo" installs the consul package from the official HashiCorp apt/dnf repository instead. |
| `consul_agent_install_force` | `false` | If true, forces install_repo.yml / install_src.yml to run even if the binary/package is already present (bypassing the existing-install skip logic). |
| `consul_agent_start_service` | `true` | If true, templates the systemd unit and starts/enables the consul service. If false, only installation and configuration file deployment happen — no service is managed, and the 'Restart consul-agent' handler becomes a no-op. |

### Paths and binary (both install methods)

| Variable | Default | Description |
|----------|---------|--------------|
| `consul_agent_install_dir` | `/usr/bin` | Directory where the consul binary is installed (src method) or expected (repo method, for the pre-install existence check). |
| `consul_agent_bin_name` | `consul` | Binary file name under consul_agent_install_dir. |
| `consul_agent_arch` | `amd64` | Target architecture — used both for the src release archive name and the repo method's apt repository arch= parameter. |
| `consul_agent_data_dir` | `/opt/consul` | Consul's data_dir, created with ownership consul_agent_user/consul_agent_group, and referenced in the default consul_agent_config. |
| `consul_agent_config_dir` | `{{ consul_agent_data_dir }}/conf.d` | Directory holding consul.hcl and the config.d/*.json service definition files. |

### src install method only

| Variable | Default | Description |
|----------|---------|--------------|
| `consul_agent_group` | `consul` | System group owning the binary, data and config directories — created via create_user.yml unless consul_agent_user is root. |
| `consul_agent_user` | `consul` | System user (createhome: false, shell /bin/false) owning the binary, data and config directories. Set to "root" to skip dedicated user/group creation entirely. |
| `consul_agent_install_origin` | `internet` | "internet" downloads the release archive from consul_agent_dl_url; "local" copies it instead from consul_agent_local_files on the Ansible controller. |
| `consul_agent_dl_executor` | `host` | Only used when consul_agent_install_origin is "internet". "host" downloads directly on the target host; "localhost" downloads on the Ansible controller first, then copies it to the target — useful when the target has no direct internet access. |
| `consul_agent_version` | `latest` | Consul version to install (e.g. "1.21.2"). "latest" resolves dynamically via the GitHub releases API (consul_agent_install_origin: internet only) — with "local" origin, an explicit version matching the provided archive must be set. |
| `consul_agent_distrib` | `linux` | OS component of the release archive file name. |
| `consul_agent_pkg_name` | `consul_{{ consul_agent_version }}_{{ consul_agent_distrib }}_{{ consul_agent_arch }}.zip` | Release archive file name, built from version/distrib/arch — override directly if a non-standard naming is needed. |
| `consul_agent_dl_url` | `https://releases.hashicorp.com/consul/{{ consul_agent_version }}/{{ consul_agent_pkg_name }}` | Download URL used when consul_agent_install_origin is "internet". |
| `consul_agent_temp_dir` | `/tmp` | Working directory on the target host for downloading/copying and unarchiving the release package. |
| `consul_agent_local_files` | `~/Downloads/shared-files/{{ role_path | basename }}/{{ consul_agent_pkg_name }}` | Path on the Ansible controller to the release archive, used when consul_agent_install_origin is "local". |
| `consul_agent_symlink_name` | `{{ consul_agent_bin_name }}` | Creates a symlink pointing to the installed binary under this name/path — useful to keep multiple versions installed side by side (e.g. name the binary with its version and symlink a stable "consul" path to it). Left equal to consul_agent_bin_name (default) effectively disables the extra symlink step. |

### Configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `consul_agent_systemd_args` | `""` | Extra command-line arguments appended to the systemd ExecStart line, after -config-dir=. |
| `consul_agent_config` | see defaults/main.yml — a minimal client agent HCL block (node_name, server=false, bind/advertise/client addr on ansible_default_ipv4.address, datacenter dc1, leave_on_terminate=false, log_level warn) | Raw HCL content written as-is to consul_agent_config_dir/consul.hcl. Set to an empty string to skip deploying this file entirely (e.g. if configuration is fully managed through consul_agent_config_d instead). |
| `consul_agent_config_d` | `""` | Dict of {filename: {...}} entries, each rendered to consul_agent_config_dir/<filename>.json via to_nice_json — typically used to declare services, checks and tags (e.g. for Consul Connect / Traefik service discovery), one file per dict key. |

_consul_agent_default_version (vars/main.yml, internal, currently unused by any task — see Notes) and _consul_agent_release_api_url (vars/main.yml, internal): GitHub API endpoint (repos/hashicorp/consul/releases/latest) queried to resolve consul_agent_version: latest into a concrete version number, only when consul_agent_install_origin is "internet". Not meant to be overridden directly.

### Notes

> Idempotent on the src method: install_src.yml skips the entire install block when the binary is already present and its reported version (consul --version) already matches consul_agent_version, unless consul_agent_install_force is true. The repo method's own idempotence relies entirely on apt/dnf module idempotence (state: present) plus the same pre-existence stat check gating the whole install_repo.yml block.
>
> _consul_agent_default_version is defined in vars/main.yml but not referenced anywhere in the current tasks/templates — consul_agent_version defaults to the string "latest" instead. Likely leftover from a previous implementation; harmless but dead.
>
> GitHub API resolution for consul_agent_version: latest has no authentication and no retry: a transient GitHub API rate-limit or outage (failed_when: false) can silently leave consul_agent_version set to an empty/invalid value, which then produces a malformed consul_agent_dl_url. Pin an explicit version in constrained/offline/rate-limited environments.
>
> The repo method (install_repo.yml) does not pin consul_agent_version at all: dnf/apt install consul with state: present simply takes whatever version the HashiCorp repository currently serves — consul_agent_version, consul_agent_pkg_name, consul_agent_dl_url and consul_agent_local_files are all src-method-only and silently ignored with consul_agent_install_method: repo.
>
> consul_agent_user/consul_agent_group default to 'consul' even with the repo method, but create_user.yml (dedicated system user creation) is only called from install_src.yml — with the repo method, the HashiCorp package itself is responsible for creating its own consul user/group during package installation.
>
> The installing package list for the src method is just 'unzip' (via ansible.builtin.package, auto-detecting apt/dnf) — no GPG/signature verification is performed on the downloaded release archive, unlike the repo method which validates the HashiCorp GPG key.
>
> All network-dependent installs (package install, archive download) retry up to 12 times with a 10s delay to absorb transient network/repository issues.
>
> consul.hcl and config.d/*.json deployment, and the systemd unit template, run identically regardless of consul_agent_install_method — only the binary/package acquisition step differs between the two paths.
>

## Generated files layout

```
{{ consul_agent_install_dir }}/{{ consul_agent_bin_name }}        (src method only)
{{ consul_agent_install_dir }}/{{ consul_agent_symlink_name }}    (src method only, symlink, if different from consul_agent_bin_name)
{{ consul_agent_config_dir }}/consul.hcl                          (when consul_agent_config is non-empty)
{{ consul_agent_config_dir }}/<key>.json                          (one per consul_agent_config_d entry, when non-empty)
/etc/systemd/system/consul.service                                (when consul_agent_start_service is true)
/var/cache/ansible/<role_name>                                    (success run flag, when success_run_flag is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, OS vars loading, install.yml, success run flag) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Reload systemd` | Runs systemctl daemon-reload for the consul unit — notified when the systemd service file is templated. |
| `Restart consul-agent` | Restarts the consul service (only if consul_agent_start_service is true) — notified whenever the binary is installed/updated, consul.hcl or a config.d/*.json file changes, or the systemd unit changes. |

## Examples

Default behavior: download and install the latest Consul release directly on the target host, with a minimal client agent configuration bound to the host's default IPv4 address.

```yaml
---
- hosts: apps_consul_agent
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_consul_agent # or lotusnoir.base.apps_consul_agent
vars: {}

```

Install Consul from the official HashiCorp apt/dnf repository instead of downloading a release archive — simpler to keep updated via the system's package manager, but does not pin a specific consul_agent_version.

```yaml
---
- hosts: apps_consul_agent
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_consul_agent # or lotusnoir.base.apps_consul_agent
vars:
    consul_agent_install_method: repo

```

Install a specific, pinned Consul version by downloading the release archive on the Ansible controller first, then copying it to the target — useful when targets have no direct internet access.

```yaml
---
- hosts: apps_consul_agent
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_consul_agent # or lotusnoir.base.apps_consul_agent
vars:
    consul_agent_version: "1.21.2"
    consul_agent_dl_executor: localhost

```

Install from a release archive already present on the Ansible controller's filesystem, without any network access from either the controller or the target.

```yaml
---
- hosts: apps_consul_agent
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_consul_agent # or lotusnoir.base.apps_consul_agent
vars:
    consul_agent_install_origin: local
    consul_agent_version: "1.21.2"
    consul_agent_local_files: "/opt/offline-packages/consul_1.21.2_linux_amd64.zip"

```

Configure a Consul server node (instead of the client default) and declare two services with health checks via config.d.

```yaml
---
- hosts: apps_consul_agent
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_consul_agent # or lotusnoir.base.apps_consul_agent
vars:
    consul_agent_config: |
      node_name = "consul-server-1"
      server    = true
      bootstrap_expect = 3
      bind_addr = "{{ ansible_default_ipv4.address }}"
      advertise_addr  = "{{ ansible_default_ipv4.address }}"
      datacenter = "dc1"
      data_dir = "{{ consul_agent_data_dir }}"
      log_level = "warn"
    consul_agent_config_d:
      webapp:
        services:
          - name: webapp
            address: 10.1.1.10
            port: 8080
            checks:
              - name: webapp-tcp
                tcp: 10.1.1.10:8080
                interval: 10s
                timeout: 1s
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
