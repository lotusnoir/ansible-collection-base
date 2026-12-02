# filter_plugins/combine_pam.py
def combine_pam(base_entries, hardening_entries):
    """Insère les entrées de hardening dans la stack PAM existante,
    selon leur position ('top', 'bottom' par défaut, ou 'after:<module>')."""
    result = list(base_entries or [])
    for h in hardening_entries or []:
        entry = {
            'type': h['type'], 'control': h['control'],
            'module': h['module'], 'args': h.get('args', []),
        }
        entry['raw'] = f"{entry['type']}\t{entry['control']}\t\t{entry['module']} {' '.join(entry['args'])}".rstrip()
        position = h.get('position', 'bottom')
        if position == 'top':
            result.insert(0, entry)
        elif position.startswith('after:'):
            target_module = position.split(':', 1)[1]
            idx = next((i for i, e in enumerate(result) if e['module'] == target_module), len(result))
            result.insert(idx + 1, entry)
        else:
            result.append(entry)
    return result

class FilterModule(object):
    def filters(self):
        return {'combine_pam': combine_pam}
