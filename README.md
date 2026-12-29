# Networking lab

The networking side of IT support, practised hands on: subnetting, VLANs, DHCP, DNS and reading packets in Wireshark.

## What's inside

| Folder | What it is |
|---|---|
| [`subnet-calculator/`](subnet-calculator) | A small Python CLI that gives network, broadcast, host range and mask for any IPv4 address, splits networks and builds VLSM plans. Tested with pytest. |
| [`subnetting/`](subnetting/worksheet.md) | My subnetting cheat sheet and practice questions with worked answers. |
| [`vlan-lab/`](vlan-lab) | Cisco Packet Tracer lab: three VLANs, a trunk, router on a stick, DHCP pools per VLAN, port security and a guest ACL. |
| [`wireshark/`](wireshark) | Walkthroughs for DHCP (DORA), DNS, the TCP handshake and ARP, and what each one tells you on a real ticket. |

## Subnet calculator

```bash
cd subnet-calculator
python subnet.py 192.168.10.77/26
python subnet.py 10.0.0.0/16 --split 24
python subnet.py 172.16.0.0/22 --hosts 200 100 50 10
```

```
VLSM plan for 172.16.0.0/22:
  need   200  ->  172.16.0.0/24      (254 usable, 172.16.0.1 to 172.16.0.254)
  need   100  ->  172.16.1.0/25      (126 usable, 172.16.1.1 to 172.16.1.126)
  need    50  ->  172.16.1.128/26    (62 usable, 172.16.1.129 to 172.16.1.190)
  need    10  ->  172.16.1.192/28    (14 usable, 172.16.1.193 to 172.16.1.206)
```

It uses only the Python standard library. Tests: `pip install pytest && pytest -q`.

## How I troubleshoot a network ticket

Bottom of the OSI model up, and stop at the first layer that fails:

1. Physical: link light, cable, Wi-Fi connected?
2. Data link: right VLAN? port shut down by port security?
3. Network: valid IP (not 169.254)? can ping the gateway? can ping 8.8.8.8?
4. Transport: is the port open? (`Test-NetConnection host -Port 443`)
5. Application: does DNS resolve? proxy? the app itself?

The [`Test-NetworkHealth.ps1`](https://github.com/ammtee/it-support-toolkit/blob/main/scripts/network/Test-NetworkHealth.ps1) script in my toolkit runs these checks in the same order.
