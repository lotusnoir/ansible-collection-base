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

Installs and configures a HashiCorp Consul agent, either from the official HashiCorp package repository (apt/dnf) or by downloading a release archive (HashiCorp releases, or a local file), with systemd service management, HCL main config and optional JSON config.d service definitions. With default variables, this role installs the latest Consul release via the src method and starts a client agent bound to the hosts default IPv4 address.

Two install methods, selected by `consul_agent_install_method`: `src` downloads a release archive (by the host, by the Ansible controller, or from a local file), checks its SHA256 and installs the binary; `repo` adds the official HashiCorp apt/dnf repository and installs the package. Configuration (`consul.hcl`, JSON service definitions), systemd unit and service are then managed the same way for both.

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

### Source of the files

| Variable | Default | Description |
|----------|---------|--------------|
| `consul_agent_repo_deb_url` | official URL | Debian family: repository of the packages. |
| `consul_agent_repo_rpm_url` | official URL | RedHat family: repository of the packages. |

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

### Service account (both methods) and src install method

| Variable | Default | Description |
|----------|---------|--------------|
| `consul_agent_group` | `consul` | System group of the service, owning data and config directories. |
| `consul_agent_user` | `consul` | System user running the service (no home, shell /bin/false), owning data and config directories. Not created when it is `root`. |
| `consul_agent_install_origin` | `internet` | "internet" downloads the release archive from consul_agent_dl_url; "local" copies it instead from consul_agent_local_files on the Ansible controller. |
| `consul_agent_dl_executor` | `host` | Only used when consul_agent_install_origin is "internet". "host" downloads directly on the target host; "localhost" downloads on the Ansible controller first, then copies it to the target — useful when the target has no direct internet access. |
| `consul_agent_version` | `latest` | Consul version to install (e.g. "1.21.2"). "latest" resolves dynamically via the GitHub releases API (consul_agent_install_origin: internet only) — with "local" origin, an explicit version matching the provided archive must be set. |
| `consul_agent_distrib` | `linux` | OS component of the release archive file name. |
| `consul_agent_pkg_name` | `consul_{{ consul_agent_version }}_{{ consul_agent_distrib }}_{{ consul_agent_arch }}.zip` | Release archive file name, built from version/distrib/arch — override directly if a non-standard naming is needed. |
| `consul_agent_dl_url` | `https://releases.hashicorp.com/consul/{{ consul_agent_version }}/{{ consul_agent_pkg_name }}` | Download URL used when consul_agent_install_origin is "internet". |
| `consul_agent_checksum` | `sha256:<directory of consul_agent_dl_url>/consul_<version>_SHA256SUMS` | Checksum of the downloaded archive (`get_url` syntax: value or URL). Set it to an empty string if your mirror does not publish the SHA256SUMS file. Not used with `consul_agent_install_origin: local`. |
| `consul_agent_temp_dir` | `/tmp` | Parent of the temporary directory used on the target host, and download directory on the controller with `consul_agent_dl_executor: localhost`. |
| `consul_agent_local_files` | `~/Downloads/shared-files/{{ role_path \| basename }}/{{ consul_agent_pkg_name }}` | Path on the Ansible controller to the release archive, used when consul_agent_install_origin is "local". |
| `consul_agent_symlink_name` | `{{ consul_agent_bin_name }}` | Name of a symlink created in consul_agent_install_dir and used by the systemd unit — useful to keep several versions side by side (e.g. `consul_agent_bin_name: consul-1.21.2` with `consul_agent_symlink_name: consul`). No symlink when empty or equal to consul_agent_bin_name. |

### Configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `consul_agent_systemd_args` | `""` | Extra command-line arguments appended to the systemd ExecStart line, after -config-dir=. |
| `consul_agent_config` | see defaults/main.yml — a minimal client agent HCL block (node_name, server=false, bind/advertise/client addr on ansible_facts.default_ipv4.address, datacenter dc1, leave_on_terminate=false, log_level warn) | Raw HCL content written as-is to consul_agent_config_dir/consul.hcl. Set to an empty string to skip deploying this file entirely (e.g. if configuration is fully managed through consul_agent_config_d instead). |
| `consul_agent_config_d` | `""` | Dict of {filename: {...}} entries, each rendered to consul_agent_config_dir/<filename>.json via to_nice_json — typically used to declare services, checks and tags (e.g. for Consul Connect / Traefik service discovery), one file per dict key. |

Internal variable (`vars/main.yml`): `_consul_agent_release_api_url`, the GitHub API endpoint used to resolve `consul_agent_version: latest`.

### Notes

> The configuration is checked with `consul validate` before the service is restarted: if it is invalid, the previous files are restored and the role fails. Not done when `consul_agent_systemd_args` is set: `consul validate` does not know these arguments.
>
> With the default `consul_agent_version: latest`, every run upgrades (and restarts) consul as soon as a new release is published, major versions included. Pin a version to control upgrades.
>
> `latest` is resolved by the GitHub API without authentication (60 requests per hour and per IP address): the role fails if it does not answer after 3 tries. Pin a version for large inventories.
>
> The `repo` method installs the version currently served by the repository and never upgrades an installed package: `consul_agent_version` is ignored.
>
> Archives are checked against the SHA256SUMS file published next to them; its GPG signature is not verified.
>
> Configuration files can hold secrets (gossip key, ACL tokens): they are readable by the consul user and group only, and hidden from `--diff`.
>
> Files of consul_agent_config_dir removed from `consul_agent_config_d` are not deleted from the host.
>

## Generated files layout

```text
{{ consul_agent_install_dir }}/{{ consul_agent_bin_name }}        (src method only)
{{ consul_agent_install_dir }}/{{ consul_agent_symlink_name }}    (src method only, symlink, if different from consul_agent_bin_name)
{{ consul_agent_config_dir }}/consul.hcl                          (when consul_agent_config is non-empty)
{{ consul_agent_config_dir }}/<key>.json                          (one per consul_agent_config_d entry, when non-empty)
/etc/apt/sources.list.d/hashicorp.list or /etc/yum.repos.d/hashicorp.repo   (repo method only)
/etc/systemd/system/consul.service                                (when consul_agent_start_service is true)
/var/cache/ansible/<role_name>                                    (success run flag, when success_run_flag is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml, success run flag) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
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
      bind_addr = "{{ ansible_facts.default_ipv4.address }}"
      advertise_addr  = "{{ ansible_facts.default_ipv4.address }}"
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
