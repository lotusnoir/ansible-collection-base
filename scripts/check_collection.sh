#!/usr/bin/env bash
# Load every role, module and filter of an installed collection.
# Usage: check_collection.sh <namespace.collection> <collections folder>
set -euo pipefail

export collection=$1
export ANSIBLE_COLLECTIONS_PATH="$2:${ANSIBLE_COLLECTIONS_PATH:-$HOME/.ansible/collections:/usr/share/ansible/collections}"
export ANSIBLE_LOCALHOST_WARNING=false ANSIBLE_INVENTORY_UNPARSED_WARNING=false
root="$2/ansible_collections/${collection/.//}"
work=$(mktemp -d)
export work
trap 'rm -rf "$work"' EXIT

check_role() {
  local path=$1 role folder status=0
  role=$(basename "$path")
  printf -- '- hosts: localhost\n  gather_facts: false\n  roles:\n    - role: %s.%s\n' "$collection" "$role" > "$work/$role.yml"
  if ! ansible-playbook --syntax-check "$work/$role.yml" > "$work/$role.log" 2>&1; then
    echo "FAILED  $role"
    grep -vE '^\s*$|Warning' "$work/$role.log" | head -15
    status=1
  fi
  # Ansible ignores these folders in a collection: scripts/role_plugins.py must have moved them
  for folder in filter_plugins library module_utils; do
    if compgen -G "$path/$folder/*.py" > /dev/null; then
      echo "FAILED  $role: $folder is ignored in a collection"
      status=1
    fi
  done
  return "$status"
}
export -f check_role

echo "$(find "$root/roles" -mindepth 1 -maxdepth 1 -type d | wc -l) roles to check"
find "$root/roles" -mindepth 1 -maxdepth 1 -type d -print0 | sort -z \
  | xargs -0 -P "$(nproc)" -I{} bash -c 'check_role "$1"' _ {}

# A missing filter is not seen by --syntax-check, only when the task runs
filters=$(grep -rhoE "(\||map\(['\"])[[:space:]]*${collection//./\\.}\.[a-z0-9_]+" "$root/roles" --include='*.yml' --include='*.j2' \
  | grep -oE '[a-z0-9_]+$' | sort -u || true)
if [ -n "$filters" ]; then
  printf -- "- hosts: localhost\n  gather_facts: false\n  tasks:\n    - name: Filters\n      ansible.builtin.assert:\n        that:\n" > "$work/filters.yml"
  for filter in $filters; do
    printf -- "          - \"'%s.%s' is filter\"\n" "$collection" "$filter" >> "$work/filters.yml"
  done
  if ! ansible-playbook "$work/filters.yml" > "$work/filters.log" 2>&1; then
    echo "FAILED  a filter called by the roles is missing in the collection"
    grep -E '"assertion"|ERROR' "$work/filters.log" | head -5
    exit 1
  fi
  echo "$(wc -w <<< "$filters") filters found"
fi

if [ -d "$root/plugins" ]; then
  python3 -m compileall -q "$root/plugins"
fi
echo "Collection OK"
