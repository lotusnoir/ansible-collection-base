# ansible-apps_sssd

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_sssd-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_sssd)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_sssd.svg)](https://github.com/lotusnoir/ansible-apps_sssd/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_sssd?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_sssd)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_sssd)](https://galaxy.ansible.com/lotusnoir/apps_sssd)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs and configures SSSD (System Security Services Daemon), so that users, groups, sudo rules and authentication come from LDAP or any other SSSD provider: sssd.conf, PAM, nsswitch or authselect, and systemd override.

The role installs SSSD, writes `/etc/sssd/sssd.conf` when `sssd_conf_domains` is defined, adds a systemd override and starts the service. On Debian and Ubuntu it adds `pam_mkhomedir` to `/etc/pam.d/common-session` and can manage `/etc/nsswitch.conf`; on RedHat-family systems it selects the `sssd` profile of authselect.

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

### General

| Variable | Default | Description |
|----------|---------|--------------|
| `sssd_purge_before_install` | `false` | Remove the sssd packages, their configuration, cache and logs before the installation. Applies to every run while it is true. |
| `sssd_unset_apparmor` | `false` | Debian family: disable the AppArmor profile of sssd. |
| `sssd_svc_start` | `true` | Enable, start and restart the service. When false, the role never starts it. |
| `sssd_umask` | `027` | Debian family: umask for `pam_mkhomedir` and `pam_umask`. |
| `sssd_create_homedir` | `true` | Create the home directory at first login (`pam_mkhomedir`, or `with-mkhomedir` feature of authselect). |
| `sssd_change_umask` | `false` | Debian family: set `sssd_umask` for all sessions with `pam_umask`. |
| `sssd_svc_socket_disable` | `[]` | `sssd-*.socket` units to disable, for services listed in the `services` option of sssd.conf. |
| `sssd_svc_override` | `true` | Install a systemd override for sssd. Setting it back to false does not remove it. |
| `sssd_svc_override_content` | see defaults/main.yml | Content of the override: start after the network and restart on failure. |

### Configuration

| Variable | Default | Description |
|----------|---------|--------------|
| `sssd_conf_domains` | undefined | List of `name` and `content`, one `[domain/<name>]` section each. sssd.conf is written only if it is defined. |
| `sssd_conf_sssd` | undefined | Content of the `[sssd]` section. It must contain the `domains` option, otherwise sssd does not start. |
| `sssd_conf_pam, sssd_conf_nss, sssd_conf_ifp, sssd_conf_autofs, sssd_conf_sudo, sssd_conf_pac, sssd_conf_session_recording` | undefined | Content of the sections of the same name. |
| `sssd_conf_group` | `sssd` on EL 10 and Ubuntu 26.04, else `root` | Group of sssd.conf. |
| `sssd_conf_mode` | `0640` on EL 10, Ubuntu 26.04 and Debian 13, else `0600` | Mode of sssd.conf. |
| `sssd_nssswitch_config` | undefined | Debian family: whole content of `/etc/nsswitch.conf`, as a dictionary `database: sources`. By default the file is only modified by the sssd packages. |

Internal variables: `sssd_pkg`, packages to install (`vars/debian.yml`, `vars/redhat.yml`), and the authselect features (`vars/redhat.yml`).

### Notes

> Without `sssd_conf_domains`, sssd is installed but does not start: systemd skips it as long as it has no configuration.
>
> Keep `ldap_default_authtok` and other secrets in a vault. A backup of sssd.conf is left in `/etc/sssd` at each change.
>
> On Debian 13, sudo stops working when nsswitch.conf uses `sss` for sudoers while sssd is not running. The role adds it only if `sssd_conf_sssd` mentions the `sudo` service, once sssd is started, but the same happens later if sssd is stopped or its configuration is wrong: keep a root access which does not depend on sudo.
>
> On RedHat-family systems, another authselect profile is replaced by `sssd`; the features already enabled in the `sssd` profile are kept.
>

## Generated files layout

```text
/etc/sssd/sssd.conf
/etc/systemd/system/sssd.service.d/override.conf
/etc/pam.d/common-session                 (Debian family, mkhomedir and umask lines)
/etc/nsswitch.conf                        (Debian family)
/etc/apparmor.d/disable/usr.sbin.sssd     (Debian family, when sssd_unset_apparmor is true)
/etc/authselect/user-nsswitch.conf        (EL 8 and 9, sudoers line)
/usr/lib/systemd/system/oddjobd.service   (RedHat family, ExecStart line)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Reload systemd` | Reloads systemd after a change of a unit or override. |
| `Authselect apply-changes` | Applies `user-nsswitch.conf` (EL 8 and 9). |
| `Restart oddjobd` | Restarts oddjobd when its unit changes. |
| `Restart sssd` | Restarts sssd when its configuration, PAM, nsswitch or the override changes, unless `sssd_svc_start` is false. |

## Examples

Authenticate against an LDAP server.

```yaml
---
- hosts: apps_sssd
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_sssd # or lotusnoir.base.apps_sssd
  vars:
    sssd_conf_sssd: |
      services = nss, pam, sudo
      domains = example
    sssd_conf_nss: |
      fallback_homedir = /home/%u
      default_shell = /bin/bash
    sssd_conf_domains:
      - name: example
        content: |
          id_provider = ldap
          auth_provider = ldap
          access_provider = ldap
          cache_credentials = True
          ldap_uri = ldaps://ldap.example.org
          ldap_search_base = dc=example,dc=org
          ldap_access_filter = memberOf=cn=servers,ou=groups,dc=example,dc=org
          ldap_default_bind_dn = cn=sssd,ou=applications,dc=example,dc=org
          ldap_default_authtok = {{ vault_sssd_bind_password }}
```

Remove an existing SSSD first (to use for a single run).

```yaml
---
- hosts: apps_sssd
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_sssd # or lotusnoir.base.apps_sssd
  vars:
    sssd_purge_before_install: true
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
