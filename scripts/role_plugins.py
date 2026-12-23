#!/usr/bin/env python3
"""Make the plugins of a role usable from the collection.

Ansible ignores the "filter_plugins" and "library" folders of the roles of a collection. They are moved to the
"plugins" folder of the collection, and the filters are called by their full name in the copy of the role.

Usage: role_plugins.py <namespace.collection> <role folder>
"""

import ast
import re
import shutil
import sys
from pathlib import Path

FILES = ("tasks", "handlers", "templates", "vars", "defaults")
MODULES = {"library": "modules", "module_utils": "module_utils"}


def filter_names(source):
    """Return the names declared in a filter plugin: {'name': function}."""
    return {
        key.value
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.Dict)
        for key, value in zip(node.keys, node.values, strict=True)
        if isinstance(key, ast.Constant) and isinstance(key.value, str) and isinstance(value, (ast.Name, ast.Attribute))
    }


def main():
    """Move the plugins of one role."""
    collection, role = sys.argv[1], Path(sys.argv[2])
    root = role.parent.parent
    names = set()

    # The files of a previous synchronization, the role may have removed them.
    # "_role_" and not "_": system_interfaces must not match system_interfaces_alias. Galaxy refuses "__".
    for old in root.glob(f"plugins/filter/{role.name}_role_*.py"):
        old.unlink()

    for plugin in sorted((role / "filter_plugins").glob("*.py")):
        source = plugin.read_text(encoding="utf-8")
        names |= {n for n in filter_names(source) if re.search(rf"\bdef {n}\b", source)}
        target = root / "plugins" / "filter" / f"{role.name}_role_{plugin.name}"
        target.parent.mkdir(parents=True, exist_ok=True)
        plugin.rename(target)

    for folder, kind in MODULES.items():
        for plugin in sorted((role / folder).glob("*.py")):
            target = root / "plugins" / kind / plugin.name
            target.parent.mkdir(parents=True, exist_ok=True)
            plugin.replace(target)

    # Nothing is left in these folders. If they stayed, a second call would find no plugin and delete the moved ones
    for folder in ("filter_plugins", *MODULES):
        shutil.rmtree(role / folder, ignore_errors=True)

    if not names:
        return
    choice = "|".join(sorted(names, key=len, reverse=True))
    pipe = re.compile(rf"(\|\s*)({choice})\b(?!\.)")
    mapped = re.compile(rf"(\bmap\(\s*['\"])({choice})(['\"])")
    for path in (p for folder in FILES for p in (role / folder).rglob("*") if p.is_file()):
        text = path.read_text(encoding="utf-8")
        new = mapped.sub(rf"\1{collection}.\2\3", pipe.sub(rf"\1{collection}.\2", text))
        if new != text:
            path.write_text(new, encoding="utf-8")
    print(f"Plugins of {role.name}: {', '.join(sorted(names))}")


if __name__ == "__main__":
    main()
