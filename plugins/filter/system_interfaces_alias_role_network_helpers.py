from __future__ import annotations
import ipaddress


def netmask_to_prefix(netmask):
    """Convert a dotted netmask ("255.255.255.0") to a CIDR prefix length (24)."""
    return ipaddress.IPv4Network(f"0.0.0.0/{netmask}").prefixlen


def cidr_from_dict(entry):
    """Convert {'address': '10.0.0.5', 'prefix': 24} to '10.0.0.5/24'."""
    return f"{entry['address']}/{entry['prefix']}"


class FilterModule(object):
    def filters(self):
        return {
            "netmask_to_prefix": netmask_to_prefix,
            "cidr_from_dict": cidr_from_dict,
        }
