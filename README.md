# Ansible collection lotusnoir.base

Base roles of a server: system configuration (`system_*`) and common tools and agents (`apps_*`).

They support Debian 11 to 13, Ubuntu 22.04 to 26.04, and Rocky Linux, Oracle Linux and Red Hat 8 to 10.
The roles ending with `_windows` are for Windows. The README of each role, in `roles/<role>/`, lists its variables.

## Installation

```bash
ansible-galaxy collection install lotusnoir.base
```

ansible-core 2.15 or newer is required. To manage Enterprise Linux 8 hosts, use 2.15: the newer versions
no longer support their Python 3.6.

## Usage

```yaml
- hosts: all
  become: true
  roles:
    - role: lotusnoir.base.system_hostname
    - role: lotusnoir.base.apps_chrony
```

In a collection, the role names have no dash: `ansible-apps_cloudbase-init_windows` is
`lotusnoir.base.apps_cloudbase_init_windows`.

## License

Apache-2.0
