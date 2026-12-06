# Finding stations

This page shows how to see the stations on your network, from the command line or from your own software.

## From the command line

On Linux, with Avahi:

```sh
avahi-browse -rt _amateur-radio._udp          # every station, with details
avahi-browse -rt _dmr._sub._amateur-radio._udp      # only stations working DMR
avahi-browse -rt _repeater._sub._amateur-radio._udp # only repeaters
```

Leave out `-t` to keep watching as stations come and go. Add `-p` for output that is easy to parse in a script.

`avahi-browse` prints the TXT strings in reverse order. On the network, `txtvers` is first.

## From your own program

Browse for `_amateur-radio._udp`, or for one subtype, with any mDNS / DNS-SD library. For each station found, read its TXT record.

[examples/browse.py](../examples/browse.py) is a working Python example. It lists stations as they come, change and go:

```
$ python3 browse.py
Browsing _amateur-radio._udp.local.; Ctrl+C to stop
+ MW0MWZ (hotspot) modes dmr rf starting rx 438.8000 tx 438.8000 MHz
+ G4XYZ (hotspot) modes m17 rf on rx 433.4750 tx 433.4750 MHz
~ MW0MWZ (hotspot) modes dmr rf on rx 438.8000 tx 438.8000 MHz
```

`python3 browse.py dmr` lists only the stations working DMR.

## Reading a record safely

Anyone on the network can publish anything, so check what you read:

1. **`txtvers`.** If it is not a version you know, show the station but do not act on it.
2. **Keys you don't know:** ignore them. Newer stations may send more.
3. **Missing keys** mean "unknown", never 0 or off.
4. **Every value:** check it is in range. `rx` and `tx` are whole numbers, `dmrcc` is 0 to 15, and so on. A bad value counts as unknown.
5. **Never trust a record** to grant access or change settings. It is information, not authority.

## Things to know

- **The same station can appear more than once,** once per network interface (Wi-Fi and Ethernet, IPv4 and IPv6). It is one station: match on the instance name.
- **A record says nothing about distance.** mDNS gateways and VPNs can relay records from other networks. A station whose address is on your own network is on the link; one that is not was relayed, and may be far away. Show both, but act only on stations on the link ([the loop check](loop-check.md)).
- **Records change.** Watch for updates rather than reading once: `rf` goes from `starting` to `on`, and to `held`, `off` or `fault` when the radio stops, as the station's radio does. A `held` station names, in `heldby`, the station it gave way to.
