# ansible-apps_openssh_windows

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_openssh_windows-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_openssh_windows)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_openssh_windows.svg)](https://github.com/lotusnoir/ansible-apps_openssh_windows/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_openssh_windows?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_openssh_windows)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_openssh_windows)](https://galaxy.ansible.com/lotusnoir/apps_openssh_windows)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Install openssh on windows forked from (<https://galaxy.ansible.com/jborean93/win_openssh>)

Installs [Win32-OpenSSH](https://github.com/PowerShell/Win32-OpenSSH) on a Windows host.

With the defaults this role will;

- Install `Win32-OpenSSH` to `C:\Program Files\OpenSSH` based on the latest release available on GitHub, if `sshd.exe` is not already there
- Setup the `sshd` and `ssh-agent` services and set them to auto start
- Create a firewall rule that allows inbound traffic on port `22` for the `domain`, `private` and `public` network profiles
- Configures the `sshd_config` file to allow public key and password authentication

The following can also be configured as part of the role but require some optional variables to be set;

- Give a version to download from GitHub or another URL that points to the zip
- Specify where to install the binaries
- Control whether to setup the SSH server services
- Control whether to set the SSH services to auto start
- Define the firewall profiles to allow inbound ssh traffic
- Specify the port and other select sshd\_config values
- Add a public key(s) to the current user's profile

## Requirements

- Collections `ansible.windows` and `community.windows`

## Supported platforms

| OS | Versions |
|----|----------|
| Windows | 2019 |

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Source of the files

| Variable | Default | Description |
|----------|---------|--------------|
| `openssh_windows_releases_url` | official URL | Releases page, or a mirror with the same paths. |
| `openssh_windows_url` | undefined | Direct URL of the zip, replaces the previous one. |
| `openssh_windows_zip_file` | undefined | Local zip used instead of a download. |

- `openssh_windows_architecture`: The Windows architecture, must be set to either `32` or `64` (default: `64`).
- `openssh_windows_checksum`: SHA256 of the zip downloaded from GitHub or `openssh_windows_url`, not checked if omitted.
- `openssh_windows_firewall_profiles`: The firewall profiles to allow inbound SSH traffic (default: `domain,private,public`).
- `openssh_windows_install_path`: The directory to install the OpenSSH binaries (default: `C:\Program Files\OpenSSH`).
- `openssh_windows_pubkeys`: Either a string or list of strings to add to the user's `authorized_keys` file, by default no keys will be added. These keys have no effect if this user is an administrator, see the notes.
- `openssh_windows_remoteip`: Remote addresses allowed by the firewall rule (default: `any`).
- `openssh_windows_setup_service`: Whether to install the sshd service components or just stick with the client executables (default: `True`).
- `openssh_windows_skip_start`: Will not start the `sshd` and `ssh-agent` service and also not set to `auto start` (default: `False`).
- `openssh_windows_temp_path`: The directory in which a temporary folder is created for the zip and its content (default: `C:\Windows\TEMP`).
- `openssh_windows_url`: Sets the download location of the OpenSSH zip, if omitted then this will be sourced from the GitHub repository.
- `openssh_windows_version`: Sets a specific version to download from GitHub, this is only valid when `openssh_windows_url` is not set (default: `latest`). An installed version is never upgraded.
- `openssh_windows_zip_file`: The path to an OpenSSH zip release file that will be used to install OpenSSH. This will be used instead of `openssh_windows_url` if defined and `openssh_windows_zip_remote_src` controls whether the path is local to the controller or local to the Windows host.
- `openssh_windows_zip_remote_src`: `False` if `openssh_windows_zip_file` is on the controller, `True` if it is on the Windows host (default: `False`)

You can also customise the following sshd\_config values:

- `openssh_windows_port`: Aligns to `Port`, the port the SSH service will listen on (default: `22`).
- `openssh_windows_pubkey_auth`: Aligns to `PubkeyAuthentication`, whether the SSH service will allow authentication with SSH keys (default: `True`).
- `openssh_windows_password_auth`: Aligns to `PasswordAuthentication`, whether the SSH service will allow authentication with passwords (default: `True`).
- `openssh_windows_shared_admin_key`: `True` makes sure that standard users keep `.ssh/authorized_keys` while administrators use `__PROGRAMDATA__/ssh/administrators_authorized_keys`. `False` leaves the default file of OpenSSH untouched, which does the same (default: `False`).

You can customise the shell options to control how the sshd service starts a new shell:

- `openssh_windows_default_shell`: Override the default shell set by the OpenSSH install. This should be the absolute path to an executable you want to run when starting an SSH session.
- `openssh_windows_default_shell_command_option`: Set the arguments used when invoking the shell, this should not be adjusted in normal circumstances.
- `openssh_windows_default_shell_escape_args`: Skip the automatic escaping arguments when invoking the shell.
- `openssh_windows_powershell_subsystem`: Set subsystem for powershell remoting, needs to be a 8.3 path like: `C:\PROGRA~1\POWERS~1\7\pwsh.exe` (default: `undefined`)

### Notes

> Any Windows release is accepted (only 2019 is declared), other systems skip the role. The role needs the facts `distribution` and `os_family`.
>
> Administrators only use `C:\ProgramData\ssh\administrators_authorized_keys`, whatever `openssh_windows_shared_admin_key` is: this comes from the `Match Group administrators` block of the default `sshd_config`. The role does not manage this file.
>
> The binaries are never upgraded once `sshd.exe` exists: to upgrade, stop the services and remove the install directory first.
>
> Win32-OpenSSH publishes no checksum file: set `openssh_windows_checksum` with a fixed version to check the zip.
>
> `C:\ProgramData\ssh\sshd_config` is overwritten by the file generated by the role.
>
> Not covered by CI: the Molecule scenarios run on Linux, where the role is skipped.
>

## Handlers

| Handler | Description |
|---------|--------------|
| `Restart sshd service` | Restarts the `sshd` service when its configuration changes, unless `openssh_windows_skip_start` is true. |

## Examples

Install Win32-OpenSSH with the defaults

```yaml
---
- name: install Win32-OpenSSH with the defaults
  hosts: windows
  gather_facts: true
  roles:
  - ansible-apps_openssh_windows
```

Install specific version of Win32-OpenSSH to custom folder

```yaml
---
- name: install specific version of Win32-OpenSSH to custom folder
  hosts: windows
  gather_facts: true
  roles:
  - role: ansible-apps_openssh_windows
    openssh_windows_install_path: C:\OpenSSH
    openssh_windows_version: v9.8.3.0p2-Preview
```

Only install client components of Win32-OpenSSH

```yaml
---
- name: only install client components of Win32-OpenSSH
  hosts: windows
  gather_facts: true
  roles:
  - role: ansible-apps_openssh_windows
    openssh_windows_setup_service: false
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
