def parse_pam(content):
    """Parse un fichier PAM en liste de dicts {type, control, module, args, raw}."""
    entries = []
    if not content:
        return entries
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split()
        if len(parts) < 3:
            continue
        ptype = parts[0]
        idx = 1
        if parts[1].startswith('['):
            # control complexe entre crochets, ex: [success=1 default=ignore]
            control_tokens = []
            while idx < len(parts):
                control_tokens.append(parts[idx])
                if parts[idx].endswith(']'):
                    idx += 1
                    break
                idx += 1
            control = ' '.join(control_tokens)
        else:
            control = parts[idx]
            idx += 1
        module = parts[idx] if idx < len(parts) else ''
        args = parts[idx+1:] if idx+1 < len(parts) else []
        entries.append({
            'type': ptype, 'control': control,
            'module': module, 'args': args,
            'raw': line,
        })
    return entries

class FilterModule(object):
    def filters(self):
        return {'parse_pam': parse_pam}
