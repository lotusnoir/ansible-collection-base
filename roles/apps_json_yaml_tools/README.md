# ansible-apps_json_yaml_tools

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_json_yaml_tools-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_json_yaml_tools)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_json_yaml_tools.svg)](https://github.com/lotusnoir/ansible-apps_json_yaml_tools/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_json_yaml_tools?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_json_yaml_tools)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_json_yaml_tools)](https://galaxy.ansible.com/lotusnoir/apps_json_yaml_tools)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs jq (JSON command-line processor, from the distribution packages) and yq (YAML/JSON/XML command-line processor, release binary from GitHub or from a local file).

jq is installed from the distribution packages if `/usr/bin/jq` is missing. yq is downloaded, checked against the SHA256 published with the release and installed when the version of the installed binary is not `yq_version`.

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

### yq

| Variable | Default | Description |
|----------|---------|--------------|
| `yq_version` | `4.55.1` | Version to install, or `latest` (resolved with the GitHub API when `yq_install_origin` is `internet`). |
| `yq_install_force` | `false` | Install again even if the version is already the right one. |
| `yq_install_origin` | `internet` | `internet` downloads `yq_dl_url`, `local` copies `yq_local_files` from the controller. |
| `yq_dl_executor` | `host` | With `internet`: `host` downloads on the managed host, `localhost` downloads on the controller then copies to the host. |
| `yq_install_dir` | `/usr/local/bin` | Directory of the `yq` binary. |
| `yq_arch` | `amd64` | Architecture of the binary (`arm64`...), not detected. |
| `yq_distrib` | `linux` | Operating system of the binary. |
| `yq_pkg_name` | `yq_{{ yq_distrib }}_{{ yq_arch }}` | File name of the release binary. |
| `yq_dl_url` | `https://github.com/mikefarah/yq/releases/download/v{{ yq_version }}/{{ yq_pkg_name }}` | Download URL. |
| `yq_checksum_url` | `{{ yq_dl_url \| dirname }}/checksums-bsd` | Checksum file of the release. Empty to disable the verification: internal mirror without this file, or old releases which do not publish it (4.30.8 for example). |
| `yq_temp_dir` | `/tmp` | Where the temporary download directory is created on the host. Must allow writing by root only or have the sticky bit. |
| `yq_local_files` | `~/Downloads/shared-files/{{ role_path \| basename }}/{{ yq_pkg_name }}` | Path of the binary on the controller, with `yq_install_origin: local`. Its checksum is not verified. |

Internal variables (`vars/main.yml`): `_yq_release_api_url`, and `_yq_default_version`, installed when `yq_version` is `latest`, the GitHub API does not answer and yq is not installed yet.

### Notes

> With `latest`, an already installed yq is left as is when the GitHub API does not answer or refuses the request (rate limit).
>
> With `yq_install_origin: local`, set `yq_version` to the version of the file: it decides whether the binary is replaced.
>

## Generated files layout

```text
{{ yq_install_dir }}/yq

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role — no granular tags defined in this role. |

## Examples

Default behavior: install jq from the system package manager and yq 4.55.1 downloaded directly by the managed host into /usr/local/bin.

```yaml
---
- hosts: apps_json_yaml_tools
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_json_yaml_tools # or lotusnoir.base.apps_json_yaml_tools
```

Pin a specific yq version and download it via the Ansible controller first, then copy it to the target — useful when targets have no direct internet access.

```yaml
---
- hosts: apps_json_yaml_tools
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_json_yaml_tools # or lotusnoir.base.apps_json_yaml_tools
  vars:
    yq_version: "4.44.3"
    yq_dl_executor: localhost
```

Install yq from a binary already present on the Ansible controller's filesystem, without any network access from either the controller or the target.

```yaml
---
- hosts: apps_json_yaml_tools
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_json_yaml_tools # or lotusnoir.base.apps_json_yaml_tools
  vars:
    yq_install_origin: local
    yq_version: "4.44.3"
    yq_local_files: "/opt/offline-packages/yq_linux_amd64"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
