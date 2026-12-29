# Wireshark walkthroughs

Four captures that show what's really happening behind common tickets. Each one is something I capture on my own PC: start Wireshark on the active adapter, do the action, stop, then filter.

## 1. DHCP: how a PC gets its IP (DORA)

Do: `ipconfig /release` then `ipconfig /renew`
Filter: `dhcp` (older versions: `bootp`)

| # | Packet | From > To | What to look at |
|---|---|---|---|
| 1 | Discover | 0.0.0.0:68 > 255.255.255.255:67 | The PC has no IP yet, so it broadcasts |
| 2 | Offer | server > client | "Your (client) IP address" plus options: subnet mask (1), router (3), DNS (6), lease time (51) |
| 3 | Request | 0.0.0.0 > broadcast | Still a broadcast, so other DHCP servers know which offer was taken |
| 4 | ACK | server > client | Lease confirmed |

Ticket link: if you only ever see Discover with no Offer, the DHCP server isn't answering. The PC will end up on 169.254.x.x.

## 2. DNS: name to IP

Do: `nslookup www.example.com` or `ipconfig /flushdns` then open a site
Filter: `dns`

- A query and its response share the same Transaction ID.
- Look at the response code: `No error` with answers is good. `No such name` (NXDOMAIN) means the name doesn't exist. No response at all means the DNS server is unreachable.
- Check which server answered. If it's not the one DHCP handed out, something (VPN, manual setting) changed it.

## 3. TCP three-way handshake

Do: open any HTTPS site
Filter: `tcp.flags.syn == 1 || tcp.flags.reset == 1`

- SYN > SYN, ACK > ACK, then TLS starts (Client Hello shows the site name in SNI).
- SYN with no reply, then retransmissions: a firewall is dropping it. The user sees a timeout.
- SYN answered by RST: the host is there but nothing listens on that port. The user sees "connection refused".

That difference tells you whether to call the firewall team or the server/application team.

## 4. ARP: finding the gateway

Do: `arp -d *` (admin) then ping the gateway
Filter: `arp`

- "Who has 192.168.1.1? Tell 192.168.1.20" is a broadcast, and the gateway replies with its MAC.
- Two different MACs answering for the same IP means an IP conflict (or ARP spoofing). Windows also logs a conflict warning in the System event log.

## Filters I keep using

| Filter | Shows |
|---|---|
| `ip.addr == 192.168.1.20` | everything to or from one host |
| `tcp.port == 443` | HTTPS |
| `dns.flags.rcode != 0` | DNS errors only |
| `tcp.analysis.retransmission` | retransmissions (packet loss, drops) |
| `icmp` | pings and "destination unreachable" |
| `!(arp or dns or icmp)` | hide the background noise |

## Status

- [x] Walkthroughs written
- [ ] Captures saved as `.pcapng` with screenshots
