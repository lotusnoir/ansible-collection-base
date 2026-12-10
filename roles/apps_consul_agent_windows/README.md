# ansible-apps_consul_agent_windows

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_consul_agent_windows-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_consul_agent_windows)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_consul_agent_windows.svg)](https://github.com/lotusnoir/ansible-apps_consul_agent_windows/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_consul_agent_windows?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_consul_agent_windows)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_consul_agent_windows)](https://galaxy.ansible.com/lotusnoir/apps_consul_agent_windows)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs and configures a HashiCorp Consul agent on Windows: downloads a release zip from the official HashiCorp releases site, extracts consul.exe, deploys the HCL main config and optional JSON config.d service definitions, and registers/starts it as a Windows service via NSSM.

Declared to support only Windows 2019 (galaxy_info.platforms). Unlike the Linux `apps_consul_agent` role, tasks/check.yml (the shared distribution-support assertion) is explicitly skipped when ansible_os_family == "Windows" — Windows support is not actually validated against galaxy_info.platforms at runtime, it's simply assumed. tasks/install.yml first forces TLS 1.2 via a registry key (SchUseStrongCrypto), creates the install/config.d/bin directories (all pointing at the same consul_win_install_path by default), then checks for an existing consul.exe. If absent, it downloads the release zip for consul_win_version from the official HashiCorp releases URL, stops the Consul-service if already running, and unzips consul.exe into place. It then templates the config.d/*.json service definitions and the main consul.hcl, and creates/starts a Windows service through NSSM (community.windows.win_nssm), pointing at the config-dir and consul_win_agent_systemd_args.

## Requirements

none

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `consul_win_install_path` | `c:\consul` | Base directory used to derive consul_win_configd_path and consul_win_bin_path — created if missing. |
| `consul_win_configd_path` | `{{ consul_win_install_path }}\consul.d` | Directory where consul.hcl and config.d/*.json service definitions are deployed. |
| `consul_win_bin_path` | `{{ consul_win_install_path }}` | Directory where consul.exe is extracted and expected to already exist (pre-install existence check). |
| `consul_win_version` | `1.16.1` | Release version downloaded from the official HashiCorp releases site — used to build both the archive file name and the download URL. Unlike the Linux role, there is no 'latest' resolution here. |
| `consul_win_pkg` | `consul_{{ consul_win_version }}_windows_amd64.zip` | Release archive file name, derived from consul_win_version — hardcoded amd64 architecture. |
| `consul_win_zip_url` | `https://releases.hashicorp.com/consul/{{ consul_win_version }}/{{ consul_win_pkg }}` | Full download URL for the release zip. |

### Service

| Variable | Default | Description |
|----------|---------|--------------|
| `consul_win_agent_systemd_args` | `` | Extra command-line arguments appended to the NSSM service's ExecStart/arguments, after -config-dir=. |

### Configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `consul_win_client_configuration` | `` | Raw content rendered into consul.hcl via the consul.hcl.j2 template — empty by default, must be set to produce a usable configuration. |
| `consul_win_agent_config_d` | not set in defaults/main.yml — must be provided by the caller | List of config.d entries iterated by install.yml (`with_items: consul_win_agent_config_d`) and rendered via consul_config_d.json.j2 into config.d/<item>.json — referenced in tasks but absent from defaults/main.yml, so it must be defined by the playbook/inventory or the task fails. |

None — all variables live directly in defaults/main.yml, no vars/ directory and no OS-specific loading (Windows-only role).

### Notes

> tasks/check.yml (the distribution-support assertion shared with other Axione/lotusnoir roles) is skipped entirely when ansible_os_family == 'Windows' (see tasks/main.yml) — there is no actual runtime validation that the target is Windows 2019 specifically, unlike galaxy_info.platforms would suggest.
>
> consul_win_agent_config_d has no default value in defaults/main.yml despite being iterated unconditionally in install.yml (with_items) — omitting it on a Windows target will fail the config.d templating task; always define it explicitly.
>
> No re-run/idempotence guard on the version: the existing-binary check (win_stat on consul.exe) only tests presence, not version — if consul.exe already exists, the download/unzip block is skipped entirely even if consul_win_version was bumped, unlike the Linux role which compares the installed version.
>
> No signature/checksum verification is performed on the downloaded release zip from releases.hashicorp.com.
>
> The NSSM service is hardcoded to the name 'Consul-service' directly in both install.yml and the 'Restart consul' handler — there is no variable to override the actual Windows service name.
>
> Requires the `community.windows` collection (win_nssm, win_unzip) and `ansible.windows` (win_regedit, win_file, win_stat, win_tempfile, win_get_url, win_powershell, win_template, win_service) in addition to ansible.builtin — not declared as a dependency in meta/main.yml (dependencies: []).
>
> molecule/default runs on Debian/Linux-family docker images (lotusnoir/ansible_molecule_test_images), not Windows — CI testing for this role's actual target platform (Windows 2019) does not appear exercised by the current molecule scenario in this repository state.
>

## Generated files layout

```
{{ consul_win_bin_path }}\consul.exe
{{ consul_win_configd_path }}\consul.hcl
{{ consul_win_configd_path }}\<item>.json   (one per consul_win_agent_config_d entry)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check skipped on Windows, OS vars loading, install.yml, success run flag) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart consul` | Restarts the Consul-service Windows service (ansible.windows.win_service) — notified when consul.hcl, a config.d/*.json file, or the NSSM service definition changes. |

## Examples

Default behavior: install Consul 1.16.1 into c:\consul, with service config.d entries provided explicitly (required, no default).

```yaml
---
- hosts: apps_consul_agent_windows
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_consul_agent_windows # or lotusnoir.base.apps_consul_agent_windows
vars:
    consul_win_agent_config_d:
      - exporter
    consul_win_client_configuration: |
      node_name       = "test_vm"
      datacenter      = "mysite"
      bind_addr       = "0.0.0.0"
      data_dir        = "c:\\consul\\data"
      retry_join      = ["10.1.1.1"]

```

Pin a specific Consul release instead of the role default.

```yaml
---
- hosts: apps_consul_agent_windows
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_consul_agent_windows # or lotusnoir.base.apps_consul_agent_windows
vars:
    consul_win_version: "1.15.4"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
