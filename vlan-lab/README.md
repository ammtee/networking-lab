# VLAN lab (Cisco Packet Tracer)

A small office with three VLANs on one switch, routed by one router interface ("router on a stick"), with the router handing out DHCP to each VLAN.

```
                 R1 (G0/0 trunk)
                    |
                 SW1 (G0/1 trunk)
       ┌────────────┼────────────┐
   Fa0/1-5       Fa0/6-10     Fa0/11-15
   VLAN 10       VLAN 20      VLAN 30
   Staff         Finance      Guest
   10.10.10.0/24 10.10.20.0/24 10.10.30.0/24
```

Guest (VLAN 30) can reach the internet side but not Staff or Finance, enforced by an access list on R1.

## Files

- `switch-sw1.txt`: VLANs, access ports, trunk, port security on the Staff ports
- `router-r1.txt`: subinterfaces with 802.1Q tags, DHCP pools, guest ACL

## Checks

| Test | Expected |
|---|---|
| PC in VLAN 10 gets an IP | 10.10.10.x from the R1 pool |
| `show vlan brief` on SW1 | ports in the right VLANs |
| `show interfaces trunk` on SW1 | G0/1 trunking VLANs 10, 20, 30 |
| Ping VLAN 10 to VLAN 20 | works (routed by R1) |
| Ping VLAN 30 to VLAN 10 | fails (blocked by ACL 130) |
| Plug a second PC into a Staff port | port shuts down (port security, max 1 MAC) |
| `show ip dhcp binding` on R1 | one lease per PC |

## Status

- [x] Configs written
- [ ] Built and tested in Packet Tracer, `.pkt` file and screenshots added
