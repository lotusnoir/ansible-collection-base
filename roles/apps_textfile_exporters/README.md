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

Supports Ubuntu (focal, jammy, noble, resolute), Debian (buster, bullseye, bookworm, trixie), Rocky (8, 9), OracleLinux (8, 9, 10) and RedHat (9 only), validated by the shared check.yml distribution assertion. When textfile_exporters_install_requirements is true, install.yml first enables the CodeReady Builder / CRB repository on Rocky (dnf with enablerepo: crb), RedHat (a manually written centos-stream mirror .repo file — see Notes) and OracleLinux (dnf with the ol<major>_codeready_builder repo id), since perl-IPC-Run and related requirements for building some collector scripts live there; it then installs the OS-specific requirement package list. It creates the textfile_exporters_install directory, then for each URL in textfile_exporters_urls delegates a git checkout/update to localhost (run_once, so each repo is only cloned once even across multiple target hosts) into /tmp/<repo-basename> and copies its content to the target's textfile_exporters_install directory. It can then inject custom blockinfile content into specific deployed scripts via textfile_exporters_content, and finally installs any number of cron jobs from textfile_exporter_cron.

## Requirements
- git available on the Ansible controller (checkout is delegated to localhost)
- Internet access from the Ansible controller to the git repositories listed in textfile_exporters_urls

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `textfile_exporters_install_requirements` | `true` | If true, enables the CRB/CodeReady-Builder repository (Rocky/RedHat/OracleLinux) and installs the OS-specific requirement packages (e.g. cron, moreutils, python3-prometheus-client on Debian) needed to run the deployed collector scripts. |

### Scripts

| Variable | Default | Description |
|----------|---------|--------------|
| `textfile_exporters_urls` | `[]` | List of git repository URLs (e.g. the official prometheus-community/node-exporter-textfile-collector-scripts or lotusnoir/prometheus-textfile_exporters) checked out on the controller and copied to the target — empty by default, meaning no scripts are deployed unless this is populated. |
| `textfile_exporters_install` | `/opt/prometheus_textfile_exporters` | Target directory where all cloned repositories' content is copied. |
| `textfile_exporters_content` | `[]` | List of {name, after, content, marker (optional)} entries, each used as a blockinfile call on an existing deployed script (name = full path) to inject custom values (e.g. vCenter URL/credentials for a vsphere_vm_attributes.sh script) after a given anchor line. |
| `textfile_exporter_cron` | `[]` | List of cron job definitions (name, job, plus any ansible.builtin.cron parameter such as minute/hour/day/user/special_time/cron_file) scheduling the deployed scripts to run periodically and write their .prom output. |

__textfile_exporters_requirements (vars/<os>.yml, e.g. vars/debian.yml): the OS-specific package list installed when textfile_exporters_install_requirements is true — on Debian this is cron, moreutils and python3-prometheus-client; other supported OS families have their own vars/<family-or-distribution>.yml with an equivalent list, loaded via the standard first-found lookup.

### Notes

> Git checkout (deploy_scripts.yml) is delegated to localhost with run_once: true — the Ansible controller itself must have outbound internet/git access to every URL in textfile_exporters_urls, and the checkout happens exactly once per play run regardless of how many hosts are targeted (shared /tmp/<repo-basename> clone, then copied out to each host).
>
> The RedHat CRB-equivalent repository is not enabled via subscription-manager (as would be typical on registered RHEL) but via a manually authored .repo file pointing at the public CentOS Stream mirror (mirror.stream.centos.org) — this works for RHEL-compatible unregistered/community use cases but diverges from official Red Hat repository management, and assumes CentOS Stream package compatibility with the target RHEL version.
>
> textfile_exporters_content's blockinfile insertafter anchor (item.after) must already exist in the target script for the injection to apply in the expected location — if the deployed script's content changes upstream (e.g. the git repo is updated) and no longer contains that anchor line, the block may be inserted in an unexpected position or the task may behave differently than intended.
>
> No checksum/signature verification or pinned git ref (tag/commit) is used for the cloned repositories — textfile_exporters_urls as shown in the commented defaults points at git repo HEADs; a change upstream is picked up on the next controller-side git checkout without any explicit version pinning mechanism in this role.
>
> Credentials for any script requiring them (the commented vsphere_vm_attributes.sh example embeds VSPHERE_USER/VSPHERE_PWD) are typically supplied in plaintext via textfile_exporters_content — no vault/secret-lookup indirection is built into the role; protecting these values is left to the caller.
>
> Requires only ansible.builtin (dnf, copy, package, file, include_tasks, set_fact, git, blockinfile, cron) — no external collection dependency, and meta/main.yml declares dependencies: [].
>

## Generated files layout

```
{{ textfile_exporters_install }}/   (one file per script in each cloned repository)
/etc/yum.repos.d/crb.repo           (RedHat only, when textfile_exporters_install_requirements is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | check.yml, OS vars loading, success run flag — applied at the role's main.yml level. |
| `deploy` | CRB/codeready-builder repo enablement, requirement package install, script directory creation, git checkout + copy, custom content injection. |
| `scripts` | Git checkout + copy of textfile_exporters_urls, and custom content injection via textfile_exporters_content — a subset of deploy focused specifically on script content, without the OS requirement/package install steps. |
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
        after: "#!/bin/bash"
        content: |
          VSPHERE_URL="https://vcenter.example.org"
          VSPHERE_USER="svc-prometheus"
          VSPHERE_PWD="{{ vault_vsphere_password }}"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
