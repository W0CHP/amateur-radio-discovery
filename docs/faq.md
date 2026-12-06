# Questions and answers

### What is mDNS / DNS-SD?

The way devices find each other on a local network with no setup: it is how printers, smart speakers and Apple's Bonjour work. A device announces a *service*, with a short *TXT record* of details, and anything on the network can browse for it. It needs no server and works on any home network.

### Why `_amateur-radio` and not something shorter?

It is the term the ITU and every licensing authority use: the *amateur service*. It reads the same in every country, and is not one country's slang or one project's brand.

### Why `_udp` when nothing connects to it?

DNS-SD keeps `_tcp` for services reached over TCP, and uses `_udp` for everything else. The record describes a station; it is not a server to connect to. Its port is 0.

### Does my software need an API or web server?

No. The whole record is in the advertisement. If you do have an API, you can point to it with the optional `api` key.

### Will it work across different networks or VPNs?

mDNS stays on the local network by design. mDNS gateways and reflectors can carry it further, and the record still works there, because everything is in the record itself. Stations heard that way are shown, and a loop with one is a warning: only a station on the same link can make another give way.

### Can I add my own keys?

Not to this record: readers would not know what they mean. Publish your own record, under your own service type, alongside this one. If a key would be useful to everyone, propose it ([CONTRIBUTING.md](../CONTRIBUTING.md)).

### My mode isn't listed.

Open a *New token* issue. Modes are added by agreement, so every reader knows the same tokens.

### What about privacy?

Callsign, ID and frequencies are already public on the air. The `mac` key is the network card's address, which every device on the same local network can already see; it is only used as a last tie-break. Location is optional, coarse (at most a 6-character locator) and off unless the user turns it on. Serial numbers and passwords never go in the record.

### Is this tied to Pi-Star?

No. Pi-Star started the work, but the specification is vendor-neutral and belongs to everyone who uses it. Any hotspot, repeater controller, radio or app can implement it, and changes are agreed in the open here.

### Is the name registered?

Not yet. Registering `amateur-radio` with IANA is planned, so the name is official and can never be taken by something else.
