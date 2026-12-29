#!/usr/bin/env python3
"""Subnet calculator I use to check my subnetting practice.

    python subnet.py 192.168.10.77/26
    python subnet.py 10.0.0.0/16 --split 24        # carve into /24s
    python subnet.py 172.16.0.0/22 --hosts 200 100 50 10   # VLSM: biggest first
"""
import argparse
import ipaddress
import sys


def describe(net):
    """Everything you'd want to know about one IPv4 network."""
    hosts = net.num_addresses - 2 if net.prefixlen < 31 else net.num_addresses
    first = net.network_address + 1 if net.prefixlen < 31 else net.network_address
    last = net.broadcast_address - 1 if net.prefixlen < 31 else net.broadcast_address
    return {
        "network": str(net.network_address),
        "prefix": f"/{net.prefixlen}",
        "mask": str(net.netmask),
        "wildcard": str(net.hostmask),
        "broadcast": str(net.broadcast_address),
        "first_host": str(first),
        "last_host": str(last),
        "usable_hosts": hosts,
        "private": net.is_private,
    }


def split(net, new_prefix):
    if new_prefix <= net.prefixlen:
        raise ValueError(f"/{new_prefix} is not smaller than {net}")
    return list(net.subnets(new_prefix=new_prefix))


def prefix_for_hosts(hosts):
    """Smallest prefix that fits this many usable hosts (network + broadcast reserved)."""
    for prefix in range(30, 0, -1):
        if 2 ** (32 - prefix) - 2 >= hosts:
            return prefix
    raise ValueError("too many hosts for IPv4")


def vlsm(net, host_counts):
    """Give each requirement the smallest subnet that fits, largest first,
    so the blocks stay aligned and nothing overlaps."""
    result = []
    free = [net]
    for need in sorted(host_counts, reverse=True):
        prefix = prefix_for_hosts(need)
        for i, block in enumerate(free):
            if block.prefixlen <= prefix:
                chosen, *rest = block.subnets(new_prefix=prefix)
                free[i:i + 1] = sorted(
                    ipaddress.collapse_addresses(rest),
                    key=lambda n: int(n.network_address),
                )
                result.append((need, chosen))
                break
        else:
            raise ValueError(f"no room left in {net} for {need} hosts")
    return result


def main(argv=None):
    p = argparse.ArgumentParser(description="IPv4 subnet calculator")
    p.add_argument("cidr", help="address with prefix, e.g. 192.168.1.130/26")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--split", type=int, metavar="PREFIX", help="split into subnets of this prefix")
    g.add_argument("--hosts", type=int, nargs="+", metavar="N", help="VLSM plan for these host counts")
    args = p.parse_args(argv)

    try:
        net = ipaddress.ip_network(args.cidr, strict=False)
        if net.version != 4:
            raise ValueError("IPv4 only")
        if args.split:
            subs = split(net, args.split)
            print(f"{net} split into {len(subs)} x /{args.split}:")
            for s in subs[:64]:
                d = describe(s)
                print(f"  {s!s:<18} hosts {d['first_host']} to {d['last_host']}  bcast {d['broadcast']}")
            if len(subs) > 64:
                print(f"  ... and {len(subs) - 64} more")
        elif args.hosts:
            print(f"VLSM plan for {net}:")
            for need, s in vlsm(net, args.hosts):
                d = describe(s)
                print(f"  need {need:>5}  ->  {s!s:<18} ({d['usable_hosts']} usable, {d['first_host']} to {d['last_host']})")
        else:
            if str(net.network_address) != args.cidr.split("/")[0]:
                print(f"(host {args.cidr.split('/')[0]} is in network {net})")
            for k, v in describe(net).items():
                print(f"{k:>13}: {v}")
    except ValueError as err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
