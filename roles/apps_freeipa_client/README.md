# ansible-apps_freeipa_client

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_freeipa_client-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_freeipa_client)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_freeipa_client.svg)](https://github.com/lotusnoir/ansible-apps_freeipa_client/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_freeipa_client?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_freeipa_client)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_freeipa_client)](https://galaxy.ansible.com/lotusnoir/apps_freeipa_client)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs the FreeIPA client and enrolls the host in a FreeIPA domain, so that users, groups, sudo rules and SSH logins come from the FreeIPA server.

The packages are installed when `/usr/sbin/ipa-client-install` is missing. Debian 11 has no freeipa-client package: the role installs the 4.9.7 packages bundled in `files/`. The host is then enrolled with `ipa-client-install`, unless `/etc/ipa/default.conf` already exists.

## Requirements

- A reachable FreeIPA server and an account allowed to enroll hosts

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
| `freeipa_client_force_install` | `false` | Run the package installation even when `ipa-client-install` is present. Does not enroll the host again. |
| `freeipa_client_pkgs` | `[freeipa-client, freeipa-common, sudo]` | Packages to install (not used on Debian 11). |
| `freeipa_client_test_mode` | `false` | Install the packages only, without enrolling the host. |

### Enrollment

| Variable | Default | Description |
|----------|---------|--------------|
| `freeipa_client_domain` | `""` | FreeIPA domain. The realm is the same name in upper case. |
| `freeipa_client_server_fqdn` | `""` | FQDN of the FreeIPA server. |
| `freeipa_client_server_password` | `""` | Password of the `admin` account. Store it in a vault. |
| `freeipa_client_hostname_enrollment` | `{{ inventory_hostname }}` | Host name registered in FreeIPA, must be a FQDN. |
| `freeipa_client_install_options` | see defaults/main.yml | Options given to `ipa-client-install -U`. Values containing spaces or quotes need the `quote` filter. |
| `freeipa_client_check_server_connectivity` | `true` | Test the ports of `freeipa_client_ports` before the enrollment and display those not reachable. Never blocks the enrollment. |
| `freeipa_client_ports` | `[389, 636, 88, 464]` | TCP ports tested on the server. |

Internal variables (`vars/debian-11.yml`): `freeipa_client_pkgs_required` and `freeipa_client_deb_pkgs`, dependencies and bundled packages for Debian 11.

### Notes

> The enrollment runs once: changing the domain, the server or the options has no effect on an enrolled host. Run `ipa-client-install --uninstall` first.
>
> The output of the enrollment is hidden because the command contains the password; errors are displayed, details are in `/var/log/ipaclient-install.log`. The password is visible in the process list of the host while the command runs.
>
> On Debian 11, `sssd.conf` is corrected after the enrollment (`session_provider = none`, no `services` line).
>
> On Debian 13, sudo stops working when nsswitch.conf uses `sss` for sudoers while sssd is not running. The role avoids it during the installation, but the same happens later if sssd is stopped or fails: keep a root access which does not depend on sudo.
>
> The packages bundled for Debian 11 are amd64 only and receive no security update.
>

## Generated files layout

```text
/etc/ipa/default.conf, /etc/krb5.conf, /etc/sssd/sssd.conf   (written by ipa-client-install)
/etc/apache2/nssdb/pwdfile.txt                               (Debian 11, link to /etc/ipa/nssdb/pwdfile.txt)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart systemd-logind` | Restarts systemd-logind after the enrollment. |
| `Restart sssd` | Restarts sssd after the enrollment or a change of `sssd.conf` on Debian 11. |

## Examples

Install the client and enroll the host.

```yaml
---
- hosts: apps_freeipa_client
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_freeipa_client # or lotusnoir.base.apps_freeipa_client
  vars:
    freeipa_client_domain: "example.org"
    freeipa_client_server_fqdn: "ipa.example.org"
    freeipa_client_server_password: "{{ vault_freeipa_admin_password }}"
```

Install the packages without enrolling the host.

```yaml
---
- hosts: apps_freeipa_client
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_freeipa_client # or lotusnoir.base.apps_freeipa_client
  vars:
    freeipa_client_test_mode: true
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
