# ansible-apps_atuin

[![Galaxy Role](https://img.shields.io/badge/galaxy-apps_atuin-purple?style=flat)](https://galaxy.ansible.com/lotusnoir/apps_atuin)
[![Version](https://img.shields.io/github/release/lotusnoir/ansible-apps_atuin.svg)](https://github.com/lotusnoir/ansible-apps_atuin/releases/latest)
[![GitHub repo size](https://img.shields.io/github/repo-size/lotusnoir/ansible-apps_atuin?color=orange&style=flat)](https://galaxy.ansible.com/lotusnoir/apps_atuin)
[![downloads](https://img.shields.io/ansible/role/d/lotusnoir/apps_atuin)](https://galaxy.ansible.com/lotusnoir/apps_atuin)
[![License](https://img.shields.io/badge/license-Apache--2.0-brightgreen?style=flat)](https://opensource.org/licenses/Apache-2.0)

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Description

Installs the Atuin client (a SQLite-backed, searchable shell history replacement for bash/zsh/fish) by downloading a release tarball from GitHub, and configures it per-user: `config.toml`, shell init hooks (bash/zsh/fish), bash-preexec setup for bash, and an initial import of existing bash history into Atuin.

Supports Ubuntu (focal, jammy, noble, resolute), Debian (bullseye, bookworm, trixie), Rocky/OracleLinux/RedHat (8, 9, 10). Downloads the Atuin release tarball matching `atuin_client_version` from GitHub (`atuinsh/atuin` releases), extracting only the `atuin` binary for the detected `ansible_architecture` and `atuin_client_libc_variant` (gnu or musl), and installs it to `atuin_client_bin_dir`. Installation is skipped if the binary is already present and `atuin --version` already matches `atuin_client_version`. For each entry in `atuin_client_users`, the role then creates `~/.config/atuin`, renders `config.toml` from `templates/config.toml.j2` (covering the full range of Atuin client settings), wires up shell integration (bash via bash-preexec + `atuin init bash` in `.bashrc`, zsh via `atuin init zsh` in `.zshrc`, fish via a line inserted into `config.fish` if present — each only if the corresponding shell matches `ansible_env.SHELL`), and imports the user's existing bash history into Atuin on first run only.

## Requirements

none

## Role variables

See [variables](/defaults/main.yml) for the full list with raw defaults.

### Install

| Variable | Default | Description |
|----------|---------|--------------|
| `atuin_client_version` | `18.6.1` | Atuin release version to download and install (used to build the GitHub release URL and compared against the installed binary's reported version). |
| `atuin_client_bin_dir` | `/usr/local/bin` | Directory where the atuin binary is installed/expected — used for both the pre-install existence/version check and the final binary location. |
| `atuin_client_libc_variant` | `gnu` | Which release build to download: `gnu` or `musl` (only x86_64 builds available for both as of Feb 2024). Must be set to `musl` explicitly for musl-based or older distributions (see molecule playbook for the detection logic used in tests). |

### Users

| Variable | Default | Description |
|----------|---------|--------------|
| `atuin_client_users` | `[]` | List of system usernames for which Atuin should be configured (config.toml, shell hooks, bash history import). Installing the binary happens regardless of this list; per-user configuration (tasks/users.yml) is skipped entirely if left empty. |

### Configuration (config.toml, one per user in atuin_client_users)

| Variable | Default | Description |
|----------|---------|--------------|
| `atuin_client_db_path` | `~/.local/share/atuin/history.db` | Path to the local SQLite history database (`db_path` directive). |
| `atuin_client_key_path` | `~/.local/share/atuin/key` | Path to the encryption key used for sync (`key_path` directive). |
| `atuin_client_session_path` | `~/.local/share/atuin/session` | Path to the auth session token (`session_path` directive). |
| `atuin_client_dialect` | `us` | Date format: `us` or `uk`. |
| `atuin_client_timezone` | `local` | Timezone for displaying time: `local`/`l`, or a fixed UTC offset (e.g. `+09:00`). |
| `atuin_client_auto_sync` | `true` | Enable/disable automatic history sync. |
| `atuin_client_update_check` | `true` | Enable/disable automatic update checks. |
| `atuin_client_sync_address` | `https://api.atuin.sh` | Sync server address — override when self-hosting an Atuin server. |
| `atuin_client_sync_frequency` | `10m` | How often to sync (triggered on command run, not a background timer); `0` syncs after every command. |
| `atuin_client_search_mode` | `fuzzy` | Search mode: `prefix`, `fulltext`, `fuzzy`, or `skim`. |
| `atuin_client_filter_mode` | `global` | Filter scope: `global`, `host`, `session`, or `directory`. |
| `atuin_client_workspaces` | `false` | If enabled, filters for commands run anywhere within the current git repository tree. |
| `atuin_client_filter_mode_shell_up_key_binding` | `global` | Filter mode used specifically when Atuin is invoked via the shell up-key binding; same accepted values as `atuin_client_filter_mode`. |
| `atuin_client_search_mode_shell_up_key_binding` | `fuzzy` | Search mode used specifically when Atuin is invoked via the shell up-key binding; same accepted values as `atuin_client_search_mode`. |
| `atuin_client_style` | `auto` | UI style: `auto`, `full`, or `compact`. |
| `atuin_client_inline_height` | `0` | Max number of lines the interface takes up; `0` means always full screen. |
| `atuin_client_invert` | `false` | Put the search bar at the top instead of the bottom. |
| `atuin_client_show_preview` | `false` | Show a preview of the selected command when it is longer than the terminal width. |
| `atuin_client_exit_mode` | `return-original` | Behavior when Escape is pressed while searching: `return-original` or `return-query`. |
| `atuin_client_word_jump_mode` | `emacs` | Word-jump keybinding style: `emacs` or `subl`. |
| `atuin_client_word_chars` | ASCII letters + digits | Characters considered part of a word for word-jump navigation. |
| `atuin_client_scroll_context_lines` | `1` | Number of context lines shown when scrolling by pages. |
| `atuin_client_ctrl_n_shortcuts` | `false` | Use Ctrl instead of Alt as the modifier for numerical UI shortcuts (Alt/Ctrl-0..9). |
| `atuin_client_history_format` | `"{time}\t{command}\t{duration}"` | Default history list display format. |
| `atuin_client_history_filter` | two example unanchored regexes (see defaults/main.yml) | List of unanchored regexes: commands matching any of them are never written to history. |
| `atuin_client_cwd_filter` | one example unanchored regex (see defaults/main.yml) | List of unanchored regexes: commands run with a matching cwd are never written to history. |
| `atuin_client_max_preview_height` | `4` | Maximum height of the command preview pane. |
| `atuin_client_show_help` | `true` | Show the help row (Atuin version, keymap hint, total command count). |
| `atuin_client_secrets_filter` | `true` | Skip saving history matching built-in secret patterns (AWS keys, GitHub PATs, Slack tokens/webhooks, Stripe keys). |
| `atuin_client_enter_accept` | `true` | If true, pressing Enter on a search result immediately executes it (Tab to edit instead). Applies to new installs only. |
| `atuin_client_keymap_mode` | `auto` | Startup keymap for `atuin search`: `auto`, `emacs`, `vim-insert`, or `vim-normal`. |
| `atuin_client_keymap_cursor` | `{ emacs = "blink-block", vim_insert = "blink-block", vim_normal = "steady-block" }` | Cursor style per keymap mode. |
| `atuin_client_network_timeout` | `5` | Network connect timeout in seconds. |
| `atuin_client_local_timeout` | `5` | Timeout (seconds) for acquiring a local SQLite database connection. |
| `atuin_client_prefers_reduced_motion` | `false` | Minimize UI motion (equivalent to env NO_MOTION=true). |
| `atuin_client_common_subcommands` | `[cargo, go, git, npm, yarn, pnpm, kubectl]` | Commands for which the subcommand is considered for statistics (e.g. `kubectl get` vs just `kubectl`). |
| `atuin_client_common_prefix` | `[sudo]` | Command prefixes stripped and ignored for statistics. |

atuin_client_artifact (vars/main.yml, internal): release tarball file name, built from ansible_architecture and atuin_client_libc_variant (`atuin-{{ ansible_architecture }}-unknown-linux-{{ atuin_client_libc_variant }}.tar.gz`), used to compose the GitHub download URL in tasks/install.yml. Not meant to be overridden directly.

### Notes

> Idempotent on the binary install: tasks/install.yml skips the whole download/extract/copy block when the binary is already present at atuin_client_bin_dir and `atuin --version` already reports atuin_client_version — there is no atuin_install_force-style override in this role.
>
> atuin_client_libc_variant (gnu/musl) is not auto-detected by the role itself: it must be set correctly per OS/version, otherwise the download URL points to a non-existent or incompatible archive. The molecule playbook.yml shows the detection logic needed (musl for Debian bullseye, RedHat-family major version 8, and Ubuntu 20).
>
> atuin_client_users defaults to an empty list: with no entry, only the atuin binary gets installed system-wide — no config.toml, no shell integration, for anyone.
>
> Shell integration (bash-preexec, .bashrc/.zshrc hooks, fish config) is applied based on ansible_env.SHELL at play time (the user's default login shell), not on which shells are actually installed/used — a user with a non-matching SHELL env var won't get hooks for a shell they do use interactively.
>
> The initial `atuin import bash` run is executed only once, gated on the binary not having pre-existed (`when: not atuin_stat.stat.exists`) — so it never re-imports history on subsequent runs, and is skipped entirely if atuin was already installed before this role's first run on a host.
>
> No GPG/signature verification is performed on the downloaded GitHub release tarball.
>
> The 'Restart atuin service' handler only acts if an `atuin.service` systemd unit actually exists on the host (via service_facts) — the role itself does not create or manage any systemd service for atuin, which is a per-user CLI tool, not a daemon; this handler is effectively unused unless something else manages such a unit.
>

## Generated files layout

```
{{ atuin_client_bin_dir }}/atuin
{{ getent_passwd[user][4] }}/.config/atuin/config.toml   (per user in atuin_client_users)
{{ getent_passwd[user][4] }}/.bash-preexec.sh             (per user, bash only)
/var/cache/ansible/<role_name>                            (success run flag, when success_run_flag is true)

```

## Tags

| Tag | Scope |
|-----|-------|
| `always` | Entire role (check.yml, OS vars loading, install.yml, success run flag) — no granular tags defined in this role. |

## Handlers

| Handler | Description |
|---------|--------------|
| `Gather service facts` | Collects ansible_facts.services, used right before the restart handler to check whether an atuin systemd service exists. |
| `Restart atuin service` | Restarts the atuin service, but only if ansible_facts.services["atuin.service"] is defined — a no-op in the default setup since this role does not create any atuin systemd unit itself. |

## Examples

Default behavior: install the atuin binary system-wide, without configuring any specific user (atuin_client_users left empty).

```yaml
---
- hosts: apps_atuin
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_atuin # or lotusnoir.base.apps_atuin
vars: {}

```

Install the binary and configure Atuin (config.toml, shell hooks, bash history import) for two existing system users.

```yaml
---
- hosts: apps_atuin
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_atuin # or lotusnoir.base.apps_atuin
vars:
    atuin_client_users:
      - philippe
      - deploy

```

Force the musl build, required on distributions without a compatible glibc for the gnu release (e.g. Debian bullseye, RHEL-family 8, Ubuntu 20).

```yaml
---
- hosts: apps_atuin
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_atuin # or lotusnoir.base.apps_atuin
vars:
    atuin_client_libc_variant: musl

```

Point Atuin at a self-hosted sync server instead of the default api.atuin.sh, with fuzzy search and a longer preview height.

```yaml
---
- hosts: apps_atuin
  become: true
  become_method: sudo
  gather_facts: true
  roles:
    - role: ansible-apps_atuin # or lotusnoir.base.apps_atuin
vars:
    atuin_client_users:
      - philippe
    atuin_client_sync_address: "https://atuin.example.org"
    atuin_client_max_preview_height: 10
```

## License

This project is licensed under Apache License. See [LICENSE](/LICENSE) for more details.

## Author Information

- [Philippe LEAL](https://github.com/lotusnoir)
