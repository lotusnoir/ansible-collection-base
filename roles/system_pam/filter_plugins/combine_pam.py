# filter_plugins/combine_pam.py
"""Filtre Ansible : fusionne une stack PAM existante avec des entrées de
hardening, en gérant correctement :
- le remplacement en place des lignes déjà présentes (pas de duplication)
- l'insertion positionnée (top/bottom/after:<module>)
- le recalcul dynamique des sauts positionnels success=N.

Ces sauts dépendent du nombre de lignes entre une méthode d'authentification
et sa cible de sortie positive :
  - dans 'auth'               : cible = ligne 'pam_faillock.so authsucc'
  - dans 'account'/'password' : cible = ligne 'required pam_permit.so'
Insérer/retirer une ligne de hardening entre les deux décale la cible et
casse silencieusement l'authentification si le saut n'est pas recalculé.
"""

DISTINGUISHING_ARGS = {"preauth", "authfail", "authsucc"}


def _entry_signature(entry):
    distinguishing = [a for a in entry.get('args', []) if a in DISTINGUISHING_ARGS]
    return (entry['module'], tuple(distinguishing))


def _build_raw(entry):
    return f"{entry['type']}\t{entry['control']}\t\t{entry['module']} {' '.join(entry.get('args', []))}".rstrip()


def _find_jump_target(entries):
    """Trouve l'index de la ligne 'cible' vers laquelle les sauts
    success=N doivent atterrir, selon le type de fichier PAM traité."""
    # Cas 'auth' : la cible est la ligne pam_faillock.so authsucc
    idx = next(
        (i for i, e in enumerate(entries)
         if e['module'] == 'pam_faillock.so' and 'authsucc' in e.get('args', [])),
        None,
    )
    if idx is not None:
        return idx

    # Cas 'account' / 'password' : la cible est la ligne terminale
    # 'required pam_permit.so' (prime la pile avec un code positif)
    idx = next(
        (i for i, e in enumerate(entries)
         if e['module'] == 'pam_permit.so' and e['control'] == 'required'),
        None,
    )
    return idx


def _recompute_success_jumps(entries):
    """Recalcule le success=N de chaque ligne '[success=N default=...]'
    pour qu'elle saute exactement jusqu'à la ligne cible identifiée."""
    target_idx = _find_jump_target(entries)
    if target_idx is None:
        return entries

    for i, e in enumerate(entries):
        if not e['control'].startswith('[success='):
            continue
        if i >= target_idx:
            continue

        jump = max(target_idx - i - 1, 0)
        rest = e['control'].split(' ', 1)[1] if ' ' in e['control'] else 'default=ignore]'
        e['control'] = f"[success={jump} {rest}"
        e['raw'] = _build_raw(e)

    return entries


def combine_pam(base_entries, hardening_entries):
    """Insère/remplace les entrées de hardening dans la stack PAM
    existante, selon leur position ('top', 'bottom' ou 'after:<module>'),
    puis recalcule tous les sauts success=N impactés."""
    result = [dict(e) for e in (base_entries or [])]

    for h in hardening_entries or []:
        entry = {
            'type': h['type'], 'control': h['control'],
            'module': h['module'], 'args': list(h.get('args', [])),
        }
        entry['raw'] = _build_raw(entry)

        sig = _entry_signature(entry)
        existing_idx = next(
            (i for i, e in enumerate(result) if _entry_signature(e) == sig),
            None,
        )

        if existing_idx is not None:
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

    result = _recompute_success_jumps(result)

    return result


class FilterModule(object):
    def filters(self):
        return {'combine_pam': combine_pam}
