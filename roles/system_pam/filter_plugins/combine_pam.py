# filter_plugins/combine_pam.py

DISTINGUISHING_ARGS = {"preauth", "authfail", "authsucc"}


def _entry_signature(entry):
    """Signature utilisée pour détecter si une entrée hardening correspond déjà
    à une entrée existante (même module + même argument distinctif)."""
    distinguishing = [a for a in entry.get('args', []) if a in DISTINGUISHING_ARGS]
    return (entry['module'], tuple(distinguishing))


def _build_raw(entry):
    args = ' '.join(entry.get('args', []))
    raw = f"{entry['type']}\t{entry['control']}\t\t{entry['module']}"
    if args:
        raw += f" {args}"
    return raw


def _find_jump_target_auth(entries):
    """Pour common-auth : la cible des sauts success=N est la ligne authsucc,
    sinon le pam_permit.so final."""
    idx = next(
        (i for i, e in enumerate(entries)
         if e['module'] == 'pam_faillock.so' and 'authsucc' in e.get('args', [])),
        None,
    )
    if idx is not None:
        return idx
    return next(
        (i for i, e in enumerate(entries)
         if e['module'] == 'pam_permit.so' and e['control'] == 'required'),
        None,
    )


def _find_jump_target_account(entries):
    """Pour common-account : la cible des sauts success=N est le pam_permit.so final
    (pas de notion d'authsucc dans ce contexte)."""
    return next(
        (i for i, e in enumerate(entries)
         if e['module'] == 'pam_permit.so' and e['control'] == 'required'),
        None,
    )


def _recompute_success_jumps(entries, target_finder):
    target_idx = target_finder(entries)
    if target_idx is None:
        return entries
    for i, e in enumerate(entries):
        if not e['control'].startswith('[success='):
            continue
        if i >= target_idx:
            continue
        jump = max(target_idx - i - 1, 0)
        rest = e['control'].split(' ', 1)[1] if ' ' in e['control'] else 'default=ignore]'
        new_control = f"[success={jump} {rest}"
        if new_control != e['control']:
            e['control'] = new_control
            e['raw'] = _build_raw(e)
    return entries


def _insert_at_position(result, entry, position):
    if position == 'top':
        result.insert(0, entry)
    elif position == 'bottom':
        result.append(entry)
    elif position.startswith('after:'):
        target = position.split(':', 1)[1]
        if ':' in target:
            target_module, target_arg = target.split(':', 1)
            idx = next(
                (i for i, e in enumerate(result)
                 if e['module'] == target_module and target_arg in e.get('args', [])),
                len(result),
            )
        else:
            idx = next((i for i, e in enumerate(result) if e['module'] == target), len(result))
        result.insert(idx + 1, entry)
    else:
        result.append(entry)
    return result


def combine_pam(base_entries, hardening_entries, pam_file=None):
    """
    Combine les entrées PAM natives (base_entries) avec les entrées de hardening
    (hardening_entries), en respectant la position demandée même si une entrée
    correspondante existe déjà (remplacement + déplacement), puis recalcule les
    sauts positionnels success=N.

    pam_file: nom du fichier cible ('common-auth', 'common-account', ...) pour
    choisir la bonne stratégie de recalcul des sauts.
    """
    result = [dict(e) for e in (base_entries or [])]

    for h in hardening_entries or []:
        entry = {
            'type': h['type'],
            'control': h['control'],
            'module': h['module'],
            'args': list(h.get('args', [])),
        }
        entry['raw'] = _build_raw(entry)

        sig = _entry_signature(entry)
        existing_idx = next(
            (i for i, e in enumerate(result) if _entry_signature(e) == sig),
            None,
        )
        if existing_idx is not None:
            # On retire l'ancienne occurrence pour pouvoir la replacer
            # à la position voulue par la config de hardening.
            result.pop(existing_idx)

        position = h.get('position', 'bottom')
        result = _insert_at_position(result, entry, position)

    if pam_file == 'common-account':
        result = _recompute_success_jumps(result, _find_jump_target_account)
    else:
        # Par défaut (common-auth et autres), on utilise la logique authsucc.
        result = _recompute_success_jumps(result, _find_jump_target_auth)

    return result


class FilterModule(object):
    def filters(self):
        return {'combine_pam': combine_pam}
