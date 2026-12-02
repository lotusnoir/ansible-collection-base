# filter_plugins/combine_pam.py

# Arguments qui distinguent deux usages différents du même module
# (ex: pam_faillock.so preauth vs pam_faillock.so authfail)
DISTINGUISHING_ARGS = {"preauth", "authfail"}


def _entry_signature(entry):
    """Calcule une signature permettant de savoir si deux lignes PAM
    représentent le même rôle fonctionnel (même module, même phase)."""
    distinguishing = [a for a in entry.get('args', []) if a in DISTINGUISHING_ARGS]
    return (entry['module'], tuple(distinguishing))


def combine_pam(base_entries, hardening_entries):
    """Fusionne les entrées de hardening dans la stack PAM existante :
    - si une ligne avec la même signature (module + phase) existe déjà,
      elle est REMPLACÉE par la version hardening (pas dupliquée) ;
    - sinon, la ligne est insérée selon 'position' (top/bottom/after:module)."""
    result = list(base_entries or [])

    for h in hardening_entries or []:
        entry = {
            'type': h['type'], 'control': h['control'],
            'module': h['module'], 'args': h.get('args', []),
        }
        entry['raw'] = f"{entry['type']}\t{entry['control']}\t\t{entry['module']} {' '.join(entry['args'])}".rstrip()

        sig = _entry_signature(entry)
        existing_idx = next(
            (i for i, e in enumerate(result) if _entry_signature(e) == sig),
            None,
        )

        if existing_idx is not None:
            # Remplace en place, garde la position d'origine dans la stack
            result[existing_idx] = entry
            continue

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
