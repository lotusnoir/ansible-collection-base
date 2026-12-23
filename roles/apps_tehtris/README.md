# ansible-apps_tehtris

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_tehtris-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_tehtris)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_tehtris.svg)](https://github.com/lotusnoir/ansible-apps_tehtris/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_tehtris?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_tehtris)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_tehtris)](https://galaxy.ansible.com/lotusnoir/apps_tehtris)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs the TEHTRIS EDR agent from an installer that you provide (URL or local file), manages its `config.ini` and its service.

The installer has no public download link: without `tehtris_install_url` or `tehtris_install_path` (default), the role changes nothing.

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

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `tehtris_version` | `1.8.0` | Agent version, used to build the installer filename. |
| `tehtris_force_install` | `false` | Reinstall even if the agent is already configured. |
| `tehtris_install_method` | `url` | `url` (download) or `file` (copy from the controller). |
| `tehtris_install_path` | `""` | Installer path on the controller, or directory holding `TEHTRIS_EDR_<version>_Linux_x86_64.run`, when `tehtris_install_method` is `file`. |
| `tehtris_install_url` | `""` | Installer URL when `tehtris_install_method` is `url`. The file name in the URL does not matter. |
| `tehtris_install_checksum` | `""` | Checksum of the downloaded installer (`sha256:...`). Not verified when empty. |
| `tehtris_tmp_path` | `/tmp` | Parent of the temporary directory holding the installer. |
| `tehtris_user` | `root` | Owner of `config.ini`; the account is created if it is not root. |
| `tehtris_group` | `root` | Group of `config.ini`; created if `tehtris_user` is not root. |

### Configuration (config.ini)

| Variable | Default | Description |
|----------|---------|--------------|
| `tehtris_server` | `10.1.1.1` | Value of the `SERVER` setting. |
| `tehtris_proxy` | `""` | Value of the `PROXY` setting. |
| `tehtris_tag` | `""` | Value of the `TAG` setting. |
| `tehtris_vdi` | `""` | VDI setting. |
| `tehtris_remote_exec` | `""` | Remote execution setting. |
| `tehtris_debug_mode` | `"0"` | Debug mode setting. |

Internal variables (`vars/main.yml`): installer file name and options, service name (`dasc`) and installation directory (`/opt/eGambit/das`).

### Notes

> Set `tehtris_install_method` together with the matching `tehtris_install_url` or `tehtris_install_path`, and keep them set on installed hosts: `config.ini` and the service are not managed without them.
>
> Changing `tehtris_version` does not upgrade an installed agent: run once with `tehtris_force_install: true`.
>
> The installer is run as root and only verified when `tehtris_install_checksum` is set (`url` method).
>
> Molecule uses a fake installer: the real agent is not tested.
>

## Generated files layout

```text
/opt/eGambit/das/               (by the installer)
/opt/eGambit/das/config.ini
/var/cache/ansible/<role_name>  (success run flag, when success_run_flag is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Reload tehtris` | Reloads systemd and restarts the agent service. |

## Examples

Download and install the agent.

```yaml
---
- hosts: apps_tehtris
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_tehtris # or lotusnoir.base.apps_tehtris
  vars:
    tehtris_install_method: url
    tehtris_install_url: "https://repo.example.com/TEHTRIS_EDR_1.8.0_Linux_x86_64.run"
    tehtris_install_checksum: "sha256:<checksum>"
    tehtris_server: "edr.example.com"
    tehtris_tag: "linux-servers"
```

Copy the installer from the controller.

```yaml
---
- hosts: apps_tehtris
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_tehtris # or lotusnoir.base.apps_tehtris
  vars:
    tehtris_install_method: file
    tehtris_install_path: "/opt/installers"
    tehtris_server: "edr.example.com"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
