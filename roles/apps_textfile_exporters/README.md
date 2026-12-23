# ansible-apps_textfile_exporters

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_textfile_exporters-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_textfile_exporters)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_textfile_exporters.svg)](https://github.com/lotusnoir/ansible-apps_textfile_exporters/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_textfile_exporters?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_textfile_exporters)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_textfile_exporters)](https://galaxy.ansible.com/lotusnoir/apps_textfile_exporters)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Deploys extra Prometheus node_exporter textfile collector scripts: clones one or more git repositories of ready-made scripts onto the Ansible controller and copies them to the target, optionally injects custom content blocks into deployed scripts, and schedules them via cron.

Installs the packages needed by the scripts (cron, moreutils, the prometheus client of python), clones the repositories of `textfile_exporters_urls` on the Ansible controller, adds the lines of `textfile_exporters_content`, copies the result to `textfile_exporters_install`, and creates the cron jobs of `textfile_exporter_cron`.

## Requirements

- The EPEL repository on the RedHat family (see `lotusnoir.system_repo_epel`)
- git available on the Ansible controller (checkout is delegated to localhost)
- Internet access from the Ansible controller to the git repositories listed in textfile_exporters_urls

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
| `textfile_exporters_local_files` | `[]` | Folders of the controller with scripts to deploy, without git. |
| `textfile_exporters_crb_url` | official URL | RedHat only: repository with the Perl dependencies, `""` to keep those of the host. |

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `textfile_exporters_install_requirements` | `true` | If true, enables the CRB/CodeReady-Builder repository (Rocky/RedHat/OracleLinux) and installs the OS-specific requirement packages (e.g. cron, moreutils, python3-prometheus-client on Debian) needed to run the deployed collector scripts. |

### Scripts

| Variable | Default | Description |
|----------|---------|--------------|
| `textfile_exporters_urls` | `[]` | List of git repository URLs (e.g. the official prometheus-community/node-exporter-textfile-collector-scripts or lotusnoir/prometheus-textfile_exporters) cloned on the controller and copied to the target. If several repositories have a file of the same name, the last one wins. |
| `textfile_exporters_install` | `/opt/prometheus_textfile_exporters` | Target directory where all cloned repositories' content is copied. |
| `textfile_exporters_content` | `[]` | List of {name, after, content, mode (optional), marker (optional)}: lines to add in a script (`name`: full path on the target) after the line `after`, e.g. the credentials of vsphere_vm_attributes.sh. `marker` must be a comment containing `{mark}`. |
| `textfile_exporter_cron` | `[]` | List of cron job definitions (name, job, plus any ansible.builtin.cron parameter such as minute/hour/day/user/special_time/cron_file) scheduling the deployed scripts to run periodically and write their .prom output. |

__textfile_exporters_requirements (vars/<os>.yml, e.g. vars/debian.yml): the OS-specific package list installed when textfile_exporters_install_requirements is true — on Debian this is cron, moreutils and python3-prometheus-client; other supported OS families have their own vars/<family-or-distribution>.yml with an equivalent list, loaded via the standard first-found lookup.

### Notes

> Files removed from a repository are not removed from the targets.
>
> The repositories are cloned once per play on the controller, in a temporary directory, by the user who runs Ansible (without become): private repositories need the keys of this user.
>
> On RedHat, moreutils needs a package of CodeReady Builder: the role adds the equivalent CentOS Stream repository (its archive for version 8) in /etc/yum.repos.d/crb.repo instead of using subscription-manager.
>
> If the line `after` is missing in the script, the custom lines are added at its end.
>
> The scripts are those of the default branch of each repository at the time of the run, and run as root from cron: only use repositories that you trust.
>
> The scripts are installed with the mode 0755. Set `mode` (e.g. `"0700"`) in `textfile_exporters_content` when the custom lines hold a password.
>

## Generated files layout

```text
{{ textfile_exporters_install }}/   (one file per script in each cloned repository)
/etc/yum.repos.d/crb.repo           (RedHat only, when textfile_exporters_install_requirements is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | check.yml, OS vars loading, success run flag — applied at the role's main.yml level. |
| `deploy` | CRB/codeready-builder repo enablement, requirement package install, script directory creation, git checkout + copy, custom content injection. |
| `cron` | Cron job installation from textfile_exporter_cron only. |

## Examples

Default behavior: create the scripts directory and install the OS-specific requirement packages, but deploy no collector scripts yet (textfile_exporters_urls is empty).

```yaml
---
- hosts: apps_textfile_exporters
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_textfile_exporters # or lotusnoir.base.apps_textfile_exporters
  vars: {}
```

Deploy the official node_exporter textfile collector scripts repository and schedule one of its scripts via cron every 5 minutes.

```yaml
---
- hosts: apps_textfile_exporters
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_textfile_exporters # or lotusnoir.base.apps_textfile_exporters
  vars:
    textfile_exporters_urls:
      - "https://github.com/prometheus-community/node-exporter-textfile-collector-scripts.git"
    textfile_exporter_cron:
      - name: "Check if sssd is properly working every 5min"
        job: "/opt/prometheus_textfile_exporters/sssd_check.sh | sponge /etc/prometheus/node_exporter_textfiles/sssd_check.prom"
        minute: "*/5"
        user: root
```

Deploy a custom repository of scripts and inject vCenter connection details into one of its scripts after the shebang line.

```yaml
---
- hosts: apps_textfile_exporters
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_textfile_exporters # or lotusnoir.base.apps_textfile_exporters
  vars:
    textfile_exporters_urls:
      - "https://github.com/lotusnoir/prometheus-textfile_exporters.git"
    textfile_exporters_content:
      - name: "{{ textfile_exporters_install }}/vsphere_vm_attributes.sh"
        after: "#!/usr/bin/env bash"
        mode: "0700"
        content: |
          USE_VAULT="false"
          VSPHERE_SERVER="vcenter.example.org"
          VSPHERE_USER="svc-prometheus"
          VSPHERE_PASS="{{ vault_vsphere_password }}"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
