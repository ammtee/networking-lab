# Subnetting worksheet

I do these on paper first, then check with `subnet-calculator/subnet.py`. Answers are at the bottom.

## The shortcut I use

Block size = 256 minus the last non-255 octet of the mask. Networks start at multiples of the block size.

| Prefix | Mask | Block | Usable hosts |
|---|---|---|---|
| /24 | 255.255.255.0 | 256 | 254 |
| /25 | 255.255.255.128 | 128 | 126 |
| /26 | 255.255.255.192 | 64 | 62 |
| /27 | 255.255.255.224 | 32 | 30 |
| /28 | 255.255.255.240 | 16 | 14 |
| /29 | 255.255.255.248 | 8 | 6 |
| /30 | 255.255.255.252 | 4 | 2 |

Example: 192.168.10.77/26. Block 64, so networks are .0, .64, .128, .192. 77 is in .64. Broadcast is the next network minus one: .127. Hosts .65 to .126.

## Questions

1. 10.1.5.200/27: network, broadcast, host range?
2. 172.16.45.14/20: network and broadcast?
3. How many /28 subnets fit in a /24, and how many hosts in each?
4. Smallest prefix for a VLAN with 90 devices?
5. Are 192.168.1.10/25 and 192.168.1.130/25 on the same subnet?
6. A PC is 192.168.20.35/29 with gateway 192.168.20.41. What's wrong?
7. VLSM: split 192.168.100.0/24 for VLANs of 100, 50, 20 and 2 (router link) hosts.
8. A user has 169.254.33.10/16. What happened?

## Answers

1. Block 32: networks .192 and .224. Network 10.1.5.192, broadcast 10.1.5.223, hosts .193 to .222.
2. /20 means the third octet has block 16: 0, 16, 32, 48. 45 is in 32. Network 172.16.32.0, broadcast 172.16.47.255.
3. 16 subnets, 14 usable hosts each.
4. /25 (126 hosts). A /26 only has 62.
5. No. /25 splits at .128, so .10 is in .0/25 and .130 is in .128/25. They need a router to talk.
6. /29 has block 8, so the PC is in .32 to .39 (hosts .33 to .38). The gateway .41 is in a different subnet, so the PC can't reach it. Either the mask or the gateway is wrong.
7. 100 -> .0/25, 50 -> .128/26, 20 -> .192/27, 2 -> .224/30. Check: `python subnet.py 192.168.100.0/24 --hosts 100 50 20 2`
8. APIPA. Windows didn't get an answer from DHCP and gave itself an address. Check the cable or Wi-Fi first, then the DHCP server and scope.
