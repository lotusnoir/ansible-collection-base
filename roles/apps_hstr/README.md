# ansible-apps_hstr

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_hstr-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_hstr)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_hstr.svg)](https://github.com/lotusnoir/ansible-apps_hstr/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_hstr?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_hstr)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_hstr)](https://galaxy.ansible.com/lotusnoir/apps_hstr)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs hstr (a better interactive shell history search) and optionally injects its generated bash configuration block into /etc/skel/.bashrc, root's .bashrc, all existing users' .bashrc under /home, and/or a specific list of users' .bashrc files.

Supports Ubuntu (jammy, noble, resolute), Debian (bookworm, bullseye, trixie), Rocky/OracleLinux (8, 9, 10) and RedHat (10 only — narrower than its Rocky/OracleLinux siblings, since hstr is only available via EPEL on RHEL and this role depends on lotusnoir.system_repo_epel being applied beforehand), validated by the shared check.yml distribution assertion. tasks/install.yml installs the hstr package (with retries), then optionally injects hstr's own generated configuration (`hstr --show-configuration`, captured via a pipe lookup at run time) as an ansible-managed block into up to four different sets of targets: /etc/skel/.bashrc (future users), /root/.bashrc, every existing *.bashrc found under /home (all current non-root users), or a specific list of usernames — each gated by its own dedicated boolean/list variable, all disabled/empty by default.

## Requirements
- lotusnoir.system_repo_epel applied beforehand on RedHat-family targets (hstr ships via EPEL on RHEL/Rocky/OracleLinux)

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Bash configuration targets

| Variable | Default | Description |
|----------|---------|--------------|
| `hstr_enable_skel` | `false` | If true, adds the hstr-generated configuration block to /etc/skel/.bashrc, so it is picked up by any user account created afterwards. |
| `hstr_enable_user_root` | `false` | If true, adds the hstr-generated configuration block to /root/.bashrc. |
| `hstr_enable_users_all` | `false` | If true, discovers every existing .bashrc file under /home (one per user directory found) and adds the configuration block to each. |
| `hstr_enable_users_list` | `[]` | List of specific usernames to add the configuration block for, by writing directly to /home/<item> (note: not /home/<item>/.bashrc — see Notes) — evaluated independently of hstr_enable_users_all. |

None — no vars/ directory and no OS-specific variables; the only OS-dependent behavior is which package repository provides hstr (native repos on Debian/Ubuntu, EPEL on RedHat-family), handled entirely outside this role via the extra_requirements dependency.

### Notes

> hstr_enable_users_list's path is built as "/home/{{ item }}" directly, not "/home/{{ item }}/.bashrc" or a lookup of the user's actual home directory — using it as documented (a plain username) will write/append the hstr block into a file literally named after the user under /home, not into that user's .bashrc; this looks like a bug/typo relative to the hstr_enable_users_all logic, which correctly targets each discovered *.bashrc file.
>
> hstr_enable_users_list is evaluated with 'when: hstr_enable_users_list | bool' — a non-empty list is truthy so the loop runs, but this condition reads oddly for a list variable (a length check such as hstr_enable_users_list | length > 0 would be the more conventional idiom); functionally it still behaves as expected for a non-empty list.
>
> hstr_enable_users_all discovers target files dynamically via ansible.builtin.find (patterns: .bashrc under /home) rather than a static list — newly created home directories are picked up automatically on the next run without updating any variable.
>
> All four bashrc-injection paths use blockinfile with a distinct 'ANSIBLE MANAGED BLOCK: hstr config' marker and create: true — safe to re-run, and manually edited content outside the marker block is preserved.
>
> The configuration block itself is not static Jinja content but the literal live output of 'hstr --show-configuration' on the controller/target at task execution time (via the pipe lookup) — it reflects whatever hstr defaults/behavior the installed hstr version currently produces, not a value pinned by this role.
>
> A commented-out alternative install path (PPA ppa:ultradvorka/ppa via apt_repository) is left in tasks/install.yml — not active, the role currently always installs hstr via the standard package module from whatever repository is already configured (native repo on Debian/Ubuntu, EPEL on RedHat-family).
>
> Requires only ansible.builtin (package, blockinfile, find) plus the pipe lookup plugin — no external collection dependency, and meta/main.yml declares dependencies: [] despite the documented EPEL requirement living purely in the README's prose, not in meta/main.yml's dependencies list.
>

## Generated files layout

```
/etc/skel/.bashrc        (ANSIBLE MANAGED BLOCK, when hstr_enable_skel is true)
/root/.bashrc            (ANSIBLE MANAGED BLOCK, when hstr_enable_user_root is true)
/home/<user>/.bashrc     (ANSIBLE MANAGED BLOCK, one per discovered user, when hstr_enable_users_all is true)
/home/<item>             (ANSIBLE MANAGED BLOCK, one per hstr_enable_users_list entry — see Notes about the path)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, install.yml) — no granular tags defined in this role. |

## Examples

Default behavior: install hstr only, without touching any .bashrc — users must configure their shell integration manually.

```yaml
---
- hosts: apps_hstr
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_hstr # or lotusnoir.base.apps_hstr
vars: {}

```

Install hstr and enable its shell integration for root, every existing user under /home, and every future user created from /etc/skel.

```yaml
---
- hosts: apps_hstr
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_hstr # or lotusnoir.base.apps_hstr
vars:
    hstr_enable_skel: true
    hstr_enable_user_root: true
    hstr_enable_users_all: true
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
