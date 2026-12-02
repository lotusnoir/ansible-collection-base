# filter_plugins/combine_pam.py
DISTINGUISHING_ARGS = {"preauth", "authfail", "authsucc"}


def _entry_signature(entry):
    distinguishing = [a for a in entry.get('args', []) if a in DISTINGUISHING_ARGS]
    return (entry['module'], tuple(distinguishing))


def _build_raw(entry):
    return f"{entry['type']}\t{entry['control']}\t\t{entry['module']} {' '.join(entry.get('args', []))}".rstrip()


def _find_jump_target(entries):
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


def _recompute_success_jumps(entries):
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

    result = _recompute_success_jumps(result)
    return result


class FilterModule(object):
    def filters(self):
        return {'combine_pam': combine_pam}
