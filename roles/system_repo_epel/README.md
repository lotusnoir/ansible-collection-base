# ansible-system_repo_epel

[![Galaxy Role](https://img.shields.io/badge/galaxy-system_repo_epel-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/system_repo_epel)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-system_repo_epel.svg)](https://github.com/lotusnoir/ansible-system_repo_epel/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-system_repo_epel?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/system_repo_epel)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/system_repo_epel)](https://galaxy.ansible.com/lotusnoir/system_repo_epel)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Enables the EPEL repository on RedHat family systems. On OracleLinux 10, installed via the oracle-epel-release-el10 package; on all other supported targets (RedHat/Rocky/OracleLinux 8-9, RedHat 10), configured manually as /etc/yum.repos.d/epel.repo. With default variables, this role enables EPEL and leaves it active.

Supports Rocky, OracleLinux, RedHat (8, 9, 10). Install logic is split in two dedicated task files dispatched from install.yml: setup-oraclelinux10.yml (EPEL enabled/disabled entirely via the oracle-epel-release-el10 package, the only supported mechanism on that platform) and setup-epel.yml (manual yum repo file for every other supported target, with gnupg2 installed as a prerequisite on major version >= 10).

## Requirements

none

## Supported platforms

| OS | Versions |
|----|----------|
| Rocky | 8, 9, 10 |
| OracleLinux | 8, 9, 10 |
| RedHat | 8, 9, 10 |

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### EPEL repository

| Variable | Default | Description |
|----------|---------|--------------|
| `epel_repo_name` | `epel` | Repo id and filename (/etc/yum.repos.d/<name>.repo). Not used on OracleLinux 10, where the repo is entirely managed by the oracle-epel-release-el10 package. |
| `epel_repo_url` | `https://dl.fedoraproject.org/pub/epel/{{ ansible_facts.distribution_major_version }}/Everything/$basearch` | EPEL repository baseurl. Not used on OracleLinux 10. |
| `epel_repo_gpg_key_url` | `https://dl.fedoraproject.org/pub/epel/RPM-GPG-KEY-EPEL-{{ ansible_facts.distribution_major_version }}` | GPG key URL used to verify EPEL packages. Not used on OracleLinux 10. |
| `epel_repo_disable` | `false` | If true, EPEL is left disabled instead of active. On RedHat/Rocky/OracleLinux 8-9 and RedHat 10, this sets enabled=0 in the repo file (the file stays in place). On OracleLinux 10, there is no repo file to disable, so this uninstalls the oracle-epel-release-el10 package entirely instead; setting it back to false reinstalls it. |

No internal-only variables — vars/main.yml does not exist in this role.

### Notes

> Idempotent: setup-epel.yml checks for the existence of /etc/yum.repos.d/<epel_repo_name>.repo before (re)configuring it — re-running the role does not recreate or overwrite an already-present repo file (only the enabled/disabled state is re-asserted via the final task).
>
> On OracleLinux 10, EPEL is entirely package-managed (oracle-epel-release-el10) rather than configured as a manual repo file — epel_repo_name/epel_repo_url/epel_repo_gpg_key_url have no effect on that platform. epel_repo_disable still works there, but acts by installing/removing the package instead of toggling enabled=0/1.
>
> gnupg2 is installed as a prerequisite only on major version >= 10 (RedHat 10 and similar, excluding OracleLinux 10 which has its own path), where it's required for proper GPG key handling — not needed on 8/9.
>
> All package installations (EPEL package, gnupg2) retry up to 12 times with a 10s delay to absorb transient repository/lock issues.
>

## Generated files layout

```text
/etc/yum.repos.d/<epel_repo_name>.repo          (all supported targets except OracleLinux 10)
(package-managed repo file)                      (OracleLinux 10, via oracle-epel-release-el10)
/var/cache/ansible/<role_name>                   (success run flag, when success_run_flag is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Distribution support check, success run flag creation. |
| `repo_epel_package` | OracleLinux 10 package-based EPEL install/removal (setup-oraclelinux10.yml). |
| `repo_epel_config` | Manual repo file configuration and enabled/disabled state, all other targets (setup-epel.yml). |

## Examples

Default behavior: enable EPEL with the standard upstream mirror/GPG key (package-managed on OracleLinux 10, repo file elsewhere).

```yaml
---
- hosts: system_repo_epel
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_repo_epel # or lotusnoir.base.system_repo_epel
  vars: {}
```

Configure EPEL but keep it disabled/uninstalled, to be enabled on a per-package basis (e.g. dnf install --enablerepo=epel <pkg> where applicable, or reinstalling the package on OracleLinux 10 when needed).

```yaml
---
- hosts: system_repo_epel
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_repo_epel # or lotusnoir.base.system_repo_epel
  vars:
    epel_repo_disable: true
```

Point to a local/internal EPEL mirror instead of the public Fedora Project servers (no effect on OracleLinux 10).

```yaml
---
- hosts: system_repo_epel
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_repo_epel # or lotusnoir.base.system_repo_epel
  vars:
    epel_repo_url: "https://mirror.internal.example.com/epel/{{ ansible_facts.distribution_major_version }}/Everything/$basearch"
    epel_repo_gpg_key_url: "https://mirror.internal.example.com/epel/RPM-GPG-KEY-EPEL-{{ ansible_facts.distribution_major_version }}"
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
