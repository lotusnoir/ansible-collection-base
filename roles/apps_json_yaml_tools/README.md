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

Installs jq (JSON command-line processor, via the system package manager) and yq (YAML/JSON/XML command-line processor, downloaded as a standalone binary from GitHub releases or a local mirror).

Supports Ubuntu (focal, jammy, noble, resolute), Debian (buster, bullseye, bookworm, trixie) and RedHat/Rocky/OracleLinux (8, 9, 10), validated by the shared check.yml distribution assertion. The role installs two independent tools: jq (install_json.yml) simply checks for /usr/bin/jq and installs the jq package via the system package manager if missing — no version pinning, no OS vars/ directory for jq. yq (install_yaml.yml) is installed as a standalone binary: it checks the installed binary's reported version against yq_version (resolving "latest" via the GitHub releases API when origin is internet), and skips the whole install block if the version already matches, unless yq_install_force is true; otherwise it fetches the release binary (from the host itself, from the Ansible controller then copied over, or from a local file) and copies it into yq_install_dir.

## Requirements

none

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### jq

| Variable | Default | Description |
|----------|---------|--------------|
| `(none)` | n/a | jq has no dedicated variables — it is always installed via the system package manager (ansible.builtin.package: name: jq), with no version pinning and no alternate install method. |

### yq — Install

| Variable | Default | Description |
|----------|---------|--------------|
| `yq_install_force` | `false` | Force re-install/re-download even if the detected installed version already matches yq_version. |
| `yq_install_origin` | `internet` | internet downloads the release binary from yq_dl_url; local copies it instead from yq_local_files. |
| `yq_dl_executor` | `host` | Only used when yq_install_origin is internet. host downloads directly on the target host; localhost downloads on the Ansible controller first, then copies it to the target. |
| `yq_install_dir` | `/usr/local/bin` | Directory where the yq binary is installed. |
| `yq_version` | `4.46.1` | yq version to install (or latest, resolved dynamically via the GitHub releases API when yq_install_origin is internet). |
| `yq_arch` | `amd64` | Architecture component of the release binary file name — not auto-detected from ansible_facts.architecture. |
| `yq_distrib` | `linux` | OS component of the release binary file name. |
| `yq_pkg_name` | `yq_{{ yq_distrib }}_{{ yq_arch }}` | Release binary file name, built from distrib/arch — note this is the raw binary name itself (no archive extension), matching how mikefarah/yq publishes per-platform binaries directly. |
| `yq_dl_url` | `https://github.com/mikefarah/yq/releases/download/v{{ yq_version }}/{{ yq_pkg_name }}` | Download URL used when yq_install_origin is internet. |
| `yq_temp_dir` | `/tmp` | Working directory on the target host for downloading/copying the release binary before it is copied into yq_install_dir. |
| `yq_local_files` | `~/Downloads/shared-files/{{ role_path | basename }}/{{ yq_pkg_name }}` | Path on the Ansible controller to the release binary, used when yq_install_origin is local. |

_yq_default_version and _yq_release_api_url (vars/main.yml, internal): _yq_release_api_url is the GitHub API endpoint (repos/mikefarah/yq/releases/latest) queried to resolve yq_version: latest into a concrete version number, only when yq_install_origin is internet; _yq_default_version is the fallback value used if that API call fails. Not meant to be overridden directly. No vars/ directory beyond this — jq has no OS-specific behavior either, relying entirely on whatever jq package each supported distribution already provides.

### Notes

> jq has no idempotence logic of its own beyond apt/dnf's natural state: present behavior, and no version control at all — whatever jq version the configured OS repository currently serves is installed, with no pinning possible.
>
> yq idempotence is based on comparing the installed binary's reported version (yq --version) against yq_version — the install block is skipped entirely if they already match, unless yq_install_force is true.
>
> GitHub API resolution for yq_version: latest has no authentication and uses failed_when: false — a transient GitHub API rate-limit or outage silently falls back to _yq_default_version rather than failing the play; pin an explicit yq_version in constrained/offline/rate-limited environments.
>
> No checksum/signature verification is performed on the downloaded yq binary (unlike sibling roles such as elastic_agent or consul_agent, which verify sha256/sha512 digests) — the binary is copied into place as-is after download.
>
> yq_pkg_name is the bare per-platform binary name published by mikefarah/yq (e.g. yq_linux_amd64), not a compressed archive — there is no unarchive step, only a direct copy/rename into yq_install_dir/yq.
>
> Requires only ansible.builtin (stat, package, shell, uri, set_fact, copy, get_url) — no external collection dependency, and meta/main.yml declares dependencies: [].
>

## Generated files layout

```
{{ yq_install_dir }}/yq

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml for both jq and yq) — no granular tags defined in this role. |

## Examples

Default behavior: install jq from the system package manager and yq 4.46.1 downloaded directly by the managed host into /usr/local/bin.

```yaml
---
- hosts: apps_json_yaml_tools
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_json_yaml_tools # or lotusnoir.base.apps_json_yaml_tools
vars: {}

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
