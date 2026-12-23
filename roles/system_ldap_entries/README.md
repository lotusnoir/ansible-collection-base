# ansible-system_ldap_entries

[![Galaxy Role](https://img.shields.io/badge/galaxy-system_ldap_entries-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/system_ldap_entries)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-system_ldap_entries.svg)](https://github.com/lotusnoir/ansible-system_ldap_entries/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-system_ldap_entries?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/system_ldap_entries)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/system_ldap_entries)](https://galaxy.ansible.com/lotusnoir/system_ldap_entries)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

ldapdd entries into ldap in order to auth with ssh and sudo

you need to install the package python-ldap on the host specified on var ldap_entries_executor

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

### LDAP connection

| Variable | Default | Description |
|----------|---------|--------------|
| `ldap_entries_server_uri` | `ldap://10.1.2.3/` | LDAP server URI. |
| `ldap_entries_bind_dn` | example DN | DN used to bind. |
| `ldap_entries_bind_pw` | placeholder | Bind password. Must be overridden and stored with Ansible Vault. |
| `ldap_entries_start_tls` | `true` | Use STARTTLS. |
| `ldap_entries_validate_certs` | `false` | Validate the server certificate. Disabled by default: set to `true` in production. |
| `ldap_entries_executor` | `localhost` | Host running the LDAP modules (needs python-ldap). |

### Entries

| Variable | Default | Description |
|----------|---------|--------------|
| `ldap_entries_dn_suffix` | `ou=apps,dc=test,dc=fr` | Parent DN of the host entry. |
| `ldap_entries_vm_name` | `{{ inventory_hostname }}` | CN of the host entry. |
| `ldap_entries_fw` | `cn=firewall,dc=test,dc=fr` | DN of the firewall account. |
| `ldap_entries_users` | merge of `_common`, `_group` and `_host` | Dict of user DN to uid. Built from `ldap_entries_users_common`, `ldap_entries_users_group` and `ldap_entries_users_host`. |
| `ldap_entries_delete` | `false` | Delete the entries instead of creating them. |
| `debug_exec` | `false` | Print the LDAP parameters, **including the bind password in clear text**. |

## Examples

```yaml
---
- hosts: system_ldap_entries
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-system_ldap_entries # or lotusnoir.base.system_ldap_entries
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
