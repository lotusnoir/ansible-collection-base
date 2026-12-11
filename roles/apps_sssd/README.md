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

Installs and configures SSSD (System Security Services Daemon) to connect user/group/sudo/authentication lookups to an LDAP backend (or any other configured provider), including OS-specific PAM/nsswitch/ authselect integration, a systemd override, and socket management.

Supports Ubuntu (focal, jammy, noble, resolute), Debian (buster, bullseye, bookworm, trixie), Rocky (9, 10), OracleLinux (8, 9, 10) and RedHat (8, 9, 10), validated by the shared check.yml distribution assertion. tasks/install.yml optionally purges any existing SSSD install first (purge.yml, when sssd_purge_before_install is true: stops the service, purges sssd* packages, removes all SSSD state directories), installs the sssd_pkg package list, then branches to OS-specific integration tasks: setup-debian.yml (nsswitch.conf templating, pam_mkhomedir/pam_umask lines in common-session, optional AppArmor profile disabling for sssd) or setup-redhat7.yml / setup-redhat.yml depending on the RedHat major version (7 uses legacy authconfig, 8+ uses authselect, both fixing the oddjobd ExecStart to add a PID file/timeout, clearing the SSSD cache, and adding sudoers to nsswitch via authselect's custom profile). Back in install.yml, it optionally disables selected SSSD sockets, templates sssd.conf only if sssd_conf_domains is populated, deploys a systemd override.conf (reliability tuning: restart-always, network-online.target ordering, runtime directory), and finally enables/starts the sssd service.

## Requirements
- authselect (RedHat-family >= 8, provided by the base OS) / authconfig (RedHat 7) command-line tools
- oddjobd package available on RedHat-family for mkhomedir integration

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### General

| Variable | Default | Description |
|----------|---------|--------------|
| `sssd_purge_before_install` | `false` | If true, runs purge.yml first: stops/disables the sssd service, purges all sssd* packages (apt or dnf depending on OS family) and removes /var/lib/sss, /etc/sssd, /var/log/sssd and the systemd override — useful to force a clean reinstall. |
| `sssd_unset_apparmor` | `false` | Debian-family only: creates /etc/apparmor.d/disable, symlinks usr.sbin.sssd into it, and unloads the AppArmor rule for sssd via apparmor_parser -R — used when the shipped AppArmor profile is too restrictive for the configured domains/providers. |
| `sssd_pam_devsec_config` | `false` | Declared in defaults/main.yml but not referenced by any task in the current tasks/ tree — see Notes. |
| `sssd_svc_start` | `true` | Whether to enable and start the sssd service at the end of install.yml. |
| `sssd_umask` | `027` | Umask value injected into the pam_mkhomedir/pam_umask lines on Debian (sssd_create_homedir / sssd_change_umask). |

### Debian only

| Variable | Default | Description |
|----------|---------|--------------|
| `sssd_create_homedir` | `true` | Debian: adds a pam_mkhomedir.so session line to /etc/pam.d/common-session (skel=/etc/skel/, umask={{ sssd_umask }}) so SSSD-authenticated users get an auto-created home directory. RedHat-family: also consumed by setup-redhat7.yml/setup-redhat.yml to pass --enablemkhomedir (authconfig) or with-mkhomedir (authselect). |
| `sssd_change_umask` | `false` | Debian only: adds/overrides a pam_umask.so session line in /etc/pam.d/common-session with umask={{ sssd_umask }}, inserted before the pam_sss.so line. |

### Sockets

| Variable | Default | Description |
|----------|---------|--------------|
| `sssd_svc_socket_disable` | `[]` | List of sssd-*.socket unit names (e.g. sssd-autofs.socket, sssd-nss.socket) to stop and disable — useful when socket activation for a given service is preferred to be managed directly inside sssd.conf's [sssd] services= line instead. Triggers the Restart sssd handler. |

### Systemd override

| Variable | Default | Description |
|----------|---------|--------------|
| `sssd_svc_override` | `true` | If true, deploys a systemd drop-in override.conf for the sssd unit under /etc/systemd/system/sssd.service.d/ and reloads systemd on change. |
| `sssd_svc_override_content` | see defaults (multi-line unit snippet) | Raw systemd unit override content: adds network-online.target ordering/wants, disables the systemd start-rate limiting (StartLimitIntervalSec=0), sets up a RuntimeDirectory, and configures automatic restart (Restart=always, RestartSec=5, TimeoutStartSec=90). |

### Configuration (all commented out by default)

| Variable | Default | Description |
|----------|---------|--------------|
| `sssd_nssswitch_config` | `(undefined)` | Debian only: a dict mapping nsswitch.conf database names (passwd, shadow, group, sudoers, hosts, ...) to their lookup order — rendered into /etc/nsswitch.conf only if defined and non-empty. |
| `sssd_conf_domains` | `(undefined)` | List of {name, content} entries, each becoming a [domain/<name>] section appended into sssd.conf — sssd.conf is only templated at all if this variable is defined and non-empty, meaning the role installs SSSD but leaves it unconfigured by default. |
| `sssd_conf_sssd / sssd_conf_pam / sssd_conf_nss / sssd_conf_ifp / sssd_conf_sudo / sssd_conf_autofs / sssd_conf_session_recording` | `(undefined)` | Raw content blocks for the corresponding [sssd], [pam], [nss], [ifp], [sudo], [autofs] and [session_recording] sections of sssd.conf, each inserted by the sssd.conf.j2 template when defined. |

sssd_pkg (vars/main.yml, unconditional): the package list installed on every supported OS — sssd, sssd-ldap, sssd-tools, sssd-dbus, ldb-tools — identical across all supported distributions, with no per-OS vars/ directory for package names; the actual OS divergence lives entirely in the setup-debian.yml / setup-redhat7.yml / setup-redhat.yml task files (PAM/nsswitch/authselect/authconfig integration), not in variable overrides.

### Notes

> sssd_pam_devsec_config is defined in defaults/main.yml but is not referenced anywhere in tasks/ or templates in the current repository state — appears to be unused/leftover scaffolding, possibly intended for future integration with the devsec/hardening collection mentioned in Philippe's other hardening work.
>
> sssd.conf is only templated when sssd_conf_domains is defined and non-empty — simply applying this role with its defaults installs the SSSD packages, PAM/nsswitch/systemd integration and starts the service, but produces no actual LDAP/domain configuration; sssd.conf itself must be populated via sssd_conf_domains (and optionally sssd_conf_sssd/_pam/_nss/...) to be functional.
>
> sssd_conf_domains entries store raw provider configuration (including ldap_default_authtok = pam or plaintext bind credentials in the commented examples) directly in the role's content string — no vault/secret-lookup indirection is built in; sensitive bind DNs/passwords must be protected by the caller (e.g. ansible-vault) rather than by the role itself.
>
> RedHat 7 uses the legacy authconfig command while RedHat-family >= 8 uses authselect select sssd — task file selection is based on a string-concatenation include (setup-{{ os_family | lower }}7.yml vs setup-{{ os_family | lower }}.yml), so a typo in a future OS-family addition could silently skip both setup files instead of failing loudly.
>
> setup-redhat.yml always patches oddjobd's ExecStart line (unconditionally, not gated by any variable) to add -p /run/oddjobd.pid -t 300 — this happens on every run on RedHat-family 8+ hosts regardless of sssd_create_homedir, since oddjobd is needed for homedir creation support independent of whether homedir creation itself is enabled.
>
> sssd_svc_socket_disable stops/disables sockets but does not itself remove or override the corresponding services= entries inside sssd.conf — disabling a socket without aligning sssd_conf_sssd's services= list can lead to inconsistent behavior depending on how SSSD was built/packaged for socket activation.
>
> purge.yml's package removal on Debian/Ubuntu uses a wildcard package name ("sssd*") with purge/autoremove, which can remove any other locally-installed package whose name happens to also match that glob on some systems — worth validating in environments with custom packages named similarly.
>
> Requires only ansible.builtin (package, template, service, systemd, command, lineinfile, file, copy, apt, dnf) across all task files — no external collection dependency, and meta/main.yml declares dependencies: [].
>

## Generated files layout

```
/etc/sssd/sssd.conf                                   (only when sssd_conf_domains is set)
/etc/nsswitch.conf                                    (Debian, only when sssd_nssswitch_config is set)
/etc/systemd/system/sssd.service.d/override.conf      (when sssd_svc_override is true)
/etc/pam.d/common-session                             (Debian, pam_mkhomedir/pam_umask lines)
/etc/apparmor.d/disable/usr.sbin.sssd                 (Debian, when sssd_unset_apparmor is true)
/usr/lib/systemd/system/oddjobd.service               (RedHat-family >= 8, ExecStart patched)
/etc/authselect/user-nsswitch.conf                    (RedHat-family >= 8, sudoers line added)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml and all OS-specific/purge sub-tasks) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart sssd` | Restarts the sssd service — notified on nsswitch.conf changes (Debian), PAM common-session changes (Debian), sssd.conf changes, socket enable/disable changes, and the RedHat authconfig/authselect enable commands. |
| `Reload systemd` | Runs systemctl daemon-reload — notified after deploying the systemd override.conf drop-in for sssd. |
| `Restart oddjobd` | Restarts the oddjobd service — defined but not currently notified by any task (the oddjobd ExecStart patch instead notifies 'Reload oddjob service' and 'Start oddjobd'). |
| `Authselect apply-changes` | Runs authselect apply-changes — notified after adding the sudoers line to /etc/authselect/user-nsswitch.conf on RedHat-family >= 8, to activate the custom authselect profile change. |
| `Reload oddjob service` | Reloads systemd and restarts oddjobd in a single task — notified after patching oddjobd's ExecStart line on RedHat-family >= 8. |
| `Start oddjobd` | Starts the oddjobd service — notified alongside 'Reload oddjob service' after the ExecStart patch on RedHat-family >= 8. |

## Examples

Default behavior: install SSSD and its OS integration (PAM/nsswitch/authselect), start the service, but leave sssd.conf unconfigured (no LDAP domain defined yet).

```yaml
---
- hosts: apps_sssd
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_sssd # or lotusnoir.base.apps_sssd
vars: {}

```

Purge any previous SSSD install, then configure a single LDAP domain with automatic home directory creation and a tuned systemd override.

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
    sssd_create_homedir: true
    sssd_conf_domains:
      - name: ldap1
        content: |
          id_provider = ldap
          auth_provider = ldap
          access_provider = ldap
          cache_credentials = True
          ldap_uri = ldap://10.1.2.3
          ldap_search_base = dc=test,dc=fr
    sssd_conf_sssd: |
      services = nss, pam, ssh, sudo
      domains = ldap1
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
