# Amateur Radio Station Discovery over DNS-SD

**Version 1 (`txtvers=1`), draft.**

Any amateur radio station, hotspot, repeater, radio or application can publish one DNS-SD record, `_amateur-radio._udp`, so that others on the same network can find it and see what it does on the air, using mDNS alone.

The record says who the station is (callsign, ID, software), what it does on RF (frequencies, modes, each mode's access details) and the state of its radio: on the air, starting, off, given way to another station, or failed. Stations use it to find each other, to show what is nearby, and to avoid two stations looping into each other over RF.

The specification is open and vendor-neutral. No server, account, API or internet access is needed: the whole record is in the advertisement.

## Contents

1. [Conventions and terms](#1-conventions-and-terms)
2. [Service type and instances](#2-service-type-and-instances)
3. [TXT record](#3-txt-record)
4. [Registries](#4-registries)
5. [Behaviour](#5-behaviour)
6. [Internationalisation](#6-internationalisation)
7. [Security and privacy](#7-security-and-privacy)
8. [Vendor records alongside](#8-vendor-records-alongside)
9. [Examples](#9-examples)
10. [IANA considerations and versioning](#10-iana-considerations-and-versioning)
11. [Open questions](#11-open-questions)

## 1. Conventions and terms

MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are used as in [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) and [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174). The record builds on mDNS ([RFC 6762](https://www.rfc-editor.org/rfc/rfc6762)) and DNS-SD ([RFC 6763](https://www.rfc-editor.org/rfc/rfc6763)).

| Term | Meaning |
| --- | --- |
| Station | An amateur radio installation: a hotspot, a repeater, a radio, or software with no RF of its own. |
| Channel | One RF transmit and receive pair of a station, with the modes it works on that pair. |
| Publisher | Software that sends the record. |
| Reader | Software that browses for records and acts on them. |
| Record | One `_amateur-radio._udp` service instance: its PTR, SRV and TXT records. |

## 2. Service type and instances

The service type is `_amateur-radio._udp`, browsed as `_amateur-radio._udp.local.` RFC 6763 section 7 keeps `_tcp` for services reached over TCP. This record describes a station rather than a server to connect to, so it is `_udp`.

**One instance per channel.** A station publishes one instance for each channel. A dual-modem hotspot, or a repeater with a hotspot alongside, publishes two. Software with no RF (`role=app`, `gateway` or `bridge`) publishes one instance with no frequencies.

**SRV.** The SRV record names the host the station runs on, and its A and AAAA records give the addresses. The port is the station's own UDP port where it has one that others use; otherwise it is 0, which means there is nothing to connect to. A publisher MUST NOT put a TCP service's port here: an API belongs in `api` ([section 3](#3-txt-record)).

**Subtypes.** Each instance is also registered under one subtype per mode it works and one for its role, so a reader can browse for exactly what it wants:

- `_dmr._sub._amateur-radio._udp` lists every station working DMR
- `_repeater._sub._amateur-radio._udp` lists every repeater

Mode and role tokens ([section 4](#4-registries)) never share a name, so the two kinds of subtype never collide.

**Instance names** are for people. They are UTF-8, at most 63 bytes, in the user's own language and script. The RECOMMENDED form is the callsign, the station's own label, then the main mode, such as `MW0MWZ Car DMR` or `JA1XYZ 札幌 D-STAR`. Readers MUST NOT parse instance names: everything a program needs is in the TXT record. A name already taken on the network is renamed as RFC 6762 section 9 describes, e.g. `MW0MWZ Car DMR (2)`.

## 3. TXT record

The TXT record carries the station's details as `key=value` strings, one per string, per RFC 6763 section 6.

### Rules

- `txtvers` MUST be the first string.
- Keys are lower-case ASCII, at most 9 characters. Readers compare them without regard to case.
- Values are printable ASCII. Lists are comma-separated, with no spaces.
- A key whose value is not known is left out. Readers MUST treat a missing key as unknown, never as zero or off.
- Readers MUST ignore keys and tokens they do not know, so later versions never break earlier readers.
- A single string is at most 255 bytes. The whole record SHOULD stay under 400 bytes and MUST stay under 1300, so that it fits in one packet.
- Only the keys below belong in this record. Vendor data goes in the vendor's own record ([section 8](#8-vendor-records-alongside)).

### Keys

| Key | Required | Value | Example |
| --- | --- | --- | --- |
| `txtvers` | Yes | Version of this specification | `txtvers=1` |
| `role` | Yes | What the station is ([section 4](#4-registries)) | `role=hotspot` |
| `call` | Yes | Callsign, as issued, with any prefix or suffix | `call=EA8/MW0MWZ` |
| `modes` | Yes | Modes worked on this channel; with no RF, the modes used over networks ([section 4](#4-registries)) | `modes=dmr,ysf` |
| `id` | No | DMR / CCS7 ID | `id=2345678` |
| `sw` | No | Software and version, as `name/version` | `sw=Pi-Star/2026.12.01.2` |
| `rf` | With RF | The radio's state: `starting`, `on`, `held`, `off` or `fault` (below) | `rf=on` |
| `rfsince` | No | Seconds since `rf` last changed | `rfsince=120` |
| `heldmodes` | With modes held | The modes taken off the air by the loop check while the others stay on ([section 5](#tie-break)) | `heldmodes=dmr` |
| `heldby` | With `rf=held` or `heldmodes` | The stations it gave way to, each as `call/mac` (`mac` left out when not known), comma-separated | `heldby=MW0MWZ/b827eb12a4f0` |
| `rx` | With RF | Receive frequency, integer Hz | `rx=439475000` |
| `tx` | With RF | Transmit frequency, integer Hz; the same as `rx` for simplex | `tx=430475000` |
| Access keys | Per mode | Each mode's access details ([section 4](#4-registries)) | `dmrcc=1` |
| `logins` | No | Network logins, for ID clash checks (below) | `logins=dmr/BM/2345678/3600` |
| `up` | With RF | Seconds since the station started | `up=86400` |
| `joined` | With RF | Seconds since the station joined the network this record is sent on | `joined=3600` |
| `mac` | With RF | Hardware address of the interface this record is sent on: 12 lower-case hex digits, no separators | `mac=b827eb12a4f0` |
| `loc` | No | Maidenhead locator, 4 or 6 characters | `loc=IO81` |
| `api` | No | Where a richer description is served, as `scheme:port/path` | `api=https:443/api/station` |

"With RF" means required for a station that has RF (`role` of `hotspot`, `repeater` or `radio`), and left out otherwise.

**`rf`** says what the station's radio is doing, and why when it is not on the air:

| Value | Meaning | On the air? |
| --- | --- | --- |
| `starting` | About to go on the air, checking its neighbours first ([section 5](#going-on-air)) | Not yet, but counts in others' checks |
| `on` | On the air | Yes |
| `held` | Off the air because the loop check made it give way on every mode; `heldby` names the station | No |
| `off` | Off the air by choice: turned off by its user, or not configured for RF | No |
| `fault` | Meant to be on the air but cannot be: the modem or radio is missing or not responding | No |

The record stays whatever the state, so readers still see the station. A station that is `held`, `off` or `fault` takes no part in others' loop checks.

A station that gave way on some of its modes only stays `rf=on`, and lists the modes it took off the air in `heldmodes`. It neither transmits nor receives them, so they take no part in others' loop checks; `modes` still lists every mode the channel is set up for. `rfsince`, counted like `up` (below), tells how long the station has been in its state, so readers can spot one that keeps changing.

**`up`, `joined` and `mac`** decide which of two stations gives way ([section 5](#tie-break)). `joined` and `mac` belong to the network interface the record is sent on, so a station on Wi-Fi and Ethernet sends each network its own values.

**`joined`** counts from when the interface first had an address on this network. It carries on counting through a DHCP renewal, a new address on the same network, a Wi-Fi roam between access points of the same network, and a link that drops and comes back within 60 seconds. It starts again from 0 when the interface comes up on another network (another Wi-Fi network name, or another default gateway), or after the link has been down for more than 60 seconds. Otherwise a renewal or a roam would make the house hotspot look newer than a car hotspot that has just arrived.

`up`, `joined` and `rfsince` are counted at the moment the record is sent. A reader turns them into points in time when the record arrives: started at (time received − `up`), joined at (time received − `joined`). Publishers send the current values whenever the record is sent, and need not announce just because the seconds have moved on. A publisher that cannot keep them current, such as a fixed service file, leaves them out.

**`logins`.** A comma-separated list, one entry per network login, each `mode/network/id/age`:

- `mode`: a mode token ([section 4](#4-registries))
- `network`: the network's short name, with no `/` or `,`
- `id`: the ID logged in with
- `age`: seconds since that login came up

Two stations logged in to the same network with the same ID clash, wherever they are: this check is not limited to the link. Whichever logged in later (the smaller `age`) is the one that SHOULD change. When the list would push the record over its limits, the oldest logins are left out first.

## 4. Registries

Tokens are lower-case ASCII letters and digits. New tokens and keys are added by a change to this specification ([CONTRIBUTING.md](CONTRIBUTING.md)); until then, a publisher MUST NOT invent its own.

### Roles

`role`, one per instance.

| Token | A station that… |
| --- | --- |
| `hotspot` | Links its own low-power RF to networks for its operator: simplex or duplex. |
| `repeater` | Serves other users on RF, usually duplex, with or without networks. |
| `radio` | Is a transceiver or SDR application that works RF directly. |
| `app` | Has no RF: a client used to make QSOs over the network, such as a phone or desktop app. |
| `gateway` | Has no RF of its own and links stations to networks, such as a reflector gateway. |
| `bridge` | Has no RF of its own and converts between modes, such as DMR to YSF. |

### Modes

`modes`, and one subtype each.

| Token | Mode | Access keys |
| --- | --- | --- |
| `dstar` | D-STAR | `dstarmod`: module, `A` to `Z` |
| `dmr` | DMR | `dmrcc`: Colour Code, `0` to `15`; `dmrts`: timeslots on air, `1`, `2` or `1,2` |
| `ysf` | System Fusion (C4FM) | None defined |
| `p25` | P25 Phase 1 | `p25nac`: NAC, 3 hex digits, e.g. `293` |
| `nxdn` | NXDN | `nxdnran`: RAN, `0` to `63` |
| `m17` | M17 | `m17can`: channel access number, `0` to `15` |
| `dpmr` | dPMR | None defined |
| `pocsag` | POCSAG paging (transmit only) | `pocsagtx`: its own transmit frequency, integer Hz, when it differs from `tx` |
| `aprs` | APRS (AX.25 packet) | None defined |
| `fm` | Analogue FM | `fmctcss`: CTCSS tone in Hz, e.g. `88.5`; `fmdcs`: DCS code and polarity, e.g. `023N`; `fmburst`: toneburst in Hz, e.g. `1750` |

An access key is published only for a mode in `modes`, and only when the value is set. An FM key is published only when access needs that signal. Decimal values always use `.`, whatever the publisher's locale.

## 5. Behaviour

### Publishing

- A publisher MUST keep `rf`, `rx`, `tx`, `modes` and the access keys accurate: other stations act on them.
- When any of them changes, the publisher MUST announce the new TXT record at once, as RFC 6762 section 8.4 describes.
- When the station's radio stops, `rf` becomes `held`, `off` or `fault`, whichever says why. The instance stays until the software stops, which sends goodbye packets (TTL 0, RFC 6762 section 10.1).
- A station with RF SHOULD publish its PTR, SRV and TXT records with a TTL of 120 seconds, rather than the 4500 seconds RFC 6762 section 10 suggests, where its mDNS software allows it. A station that loses power sends no goodbye, and with the longer TTL its record stays in other stations' caches for 75 minutes.
- A station on several networks publishes on each of them.

### Reading

- One instance seen on several interfaces is one station.
- mDNS gateways, reflectors and VPNs can relay records between networks, so a record alone says nothing about distance. A station is **on the link** when at least one address of its SRV host (an IPv4 address, or an IPv6 address other than link-local) is within a prefix of the interface its record arrived on. Any other station was relayed.
- A reader shows every station it hears, relayed or not, but acts only on stations on the link ([loop and overlap check](#loop-and-overlap-check)). A club's network or VPN that relays mDNS can carry hundreds of stations, many of them on the same popular hotspot frequencies and many kilometres away.
- A record that expires without a goodbye means the station has gone, or the network path to it has.
- **A held station checks that the winner is still there.** A station held by another MUST query for the winner's record at least once a minute. When two queries at least 10 seconds apart get no answer, it treats the winner as gone, as RFC 6762 section 10.5 describes, whatever the record's TTL, and runs the check again. A winner that loses power then frees the stations it held within about 90 seconds, not 75 minutes.

### What the check cannot see

The check works only between stations that publish this record, on a network that carries multicast. Many do not: guest networks that keep devices apart, some mesh Wi-Fi systems, a phone's mobile hotspot. Hearing no records means "unknown", never "clear": a reader MUST NOT tell its user that a frequency is clear because it heard no stations.

### Loop and overlap check

RECOMMENDED for every station with RF. [docs/loop-check.md](docs/loop-check.md) draws it as a decision tree and explains it with worked examples. The check uses only what is in the records, so every station that follows it reaches the same answer. [test-vectors/loop-check.json](test-vectors/loop-check.json) holds cases every implementation SHOULD pass, and [examples/loopcheck.py](examples/loopcheck.py) is a reference implementation that passes them.

Only stations with `rf=on` or `rf=starting` count, and only the modes in `modes` that are not in `heldmodes`; below, "every mode" means those. A station's transmit frequencies are `tx`, carrying every mode except `pocsag`, and `pocsagtx` when it is set, carrying `pocsag`. Its receive frequency is `rx`, receiving every mode except `pocsag`. A station whose only mode is `pocsag` receives nothing.

**Overlap.** Two frequencies overlap when they are less than 12.5 kHz apart.

**Heard.** A transmission on a mode is heard by a receiver when the receiver would decode it:

| Mode | Heard when |
| --- | --- |
| `dmr` | `dmrcc` is the same |
| `nxdn` | `nxdnran` is the same, or either is 0 |
| `p25` | `p25nac` is the same |
| Every other mode | Always |

A missing access key counts as the same: when in doubt, it can loop. `dmrts` plays no part: two DMR stations on the same frequency and Colour Code can loop whatever timeslots they use.

Each station checks both directions: its transmit frequencies on the other's receive frequency, and the other's transmit frequencies on its own. The worst case found decides:

| Case | Condition | Result |
| --- | --- | --- |
| Loop | A transmit frequency overlaps a receive frequency, and a mode on it is heard. | One station MUST stay off the air ([tie-break](#tie-break)), with the exceptions below. |
| RF overlap | A transmit frequency overlaps a receive frequency, but no mode on it is heard. | Warn the user. |
| Paging clash | Two transmit frequencies overlap, and one of them carries `pocsag`. | Warn the user. |

A loop with a station that was relayed ([reading](#reading)) is a warning, not a hold: the station tells its user, and stays on the air. Its user MAY choose to act on that station as if it were on the link.

A repeater serves other people, and taking it off the air is the bigger harm. By default, a repeater that loses a tie-break warns its user and stays on the air; giving way by itself is its user's choice. A hotspot or radio always gives way to a repeater (tie-break step 1).

A loop cannot be dismissed as a whole: the stations would loop. The user MAY ignore one particular station, named by `call` and `mac`, such as one they know is out of RF range; the check then leaves that station out until the user takes it back. An RF overlap or a paging clash warning MAY be dismissed.

### Tie-break

When two stations would loop, exactly one stays on the air. Both run these steps on the same records, so both reach the same answer. The first step that tells them apart decides:

1. **A repeater wins.** A station with `role=repeater` stays on; a station with any other role gives way to it.
2. **On the air wins.** A station with `rf=on` stays on; one with `rf=starting` stays off.
3. **Joined first wins.** The station that joined the network earlier stays on. This comes first: a station arriving on the network, such as a car hotspot joining the house Wi-Fi, gives way to the one already there, however long it has been running.
4. **Started first wins.** The station that started earlier (the larger `up`) stays on.
5. **Highest MAC wins.** The station with the higher `mac`, compared as 12 hex digits, stays on.
6. **Highest instance name wins.** Compared byte by byte. Instance names are unique on a network, so this step always decides.

Steps 3 and 4 decide only when both stations publish the key and the two times are more than 10 seconds apart; otherwise the next step decides. Step 5 decides only when both publish `mac`.

The station that gives way takes off the air only the modes that loop: those heard on the overlapping frequency, in either direction. When that is every mode it works, it publishes `rf=held`; otherwise it stays `rf=on` and lists them in `heldmodes`. A DMR and System Fusion hotspot next to a DMR-only one keeps System Fusion on the air. Either way, it publishes `heldby`, tells its user which station it gave way to, and checks again when that station's record changes, goes or stops answering ([reading](#reading)). It never stays held by a station it can no longer hear.

So that two stations do not keep swapping, a station that gave way stays off the air on those modes for at least 30 seconds, even if the winner goes sooner, and comes back through `rf=starting` ([going on air](#going-on-air)). A station that is already on the air and loses a tie-break, for instance to a station that joined earlier and was off until now, goes off the air.

### Going on air

1. Publish the record with `rf=starting`.
2. Query for `_amateur-radio._udp.local.`, again 1 second later, and collect the answers and any other records heard for at least 5 seconds. Stations answer a query at once; waiting only for their own announcements can miss a station that announced before this one was listening.
3. Run the loop check against every station heard.
4. No loop, or the tie-break says stay on: publish `rf=on` and transmit. Otherwise publish `rf=held` and `heldby`.
5. Run the check again whenever a neighbour's record arrives, changes or goes, and whenever the station's own frequencies, modes or access keys change.

## 6. Internationalisation

The record works the same in every country and ITU region. Programs read ASCII; people read their own language.

| Topic | Rule |
| --- | --- |
| Instance names | UTF-8, in any language and script. |
| Keys, tokens and values | ASCII, so any software can parse them. |
| Callsigns | As the licensing authority issues them, with `/` prefixes and suffixes (`EA8/MW0MWZ`, `MW0MWZ/P`, `MW0MWZ/MM`), special-event callsigns and any length. No format is assumed. |
| Numbers | Integers with no separators. Frequencies are integer Hz, and decimals use `.`, never `,`. |
| Time | Relative seconds only (`up`, login ages): no time zones, clocks or date formats. |
| Location | Maidenhead locator, used worldwide. |
| Band plans | Never assumed. Whether a frequency is allowed differs by country and ITU region; the record states frequencies and nothing more. |
| Modes and access | Regional modes (dPMR, NXDN) and regional FM access (CTCSS, DCS, 1750 Hz toneburst) are all covered. |

The specification is written in English. Translations are welcome; the English text is the reference.

## 7. Security and privacy

mDNS has no authentication: anyone on the network can publish any record. The record is advice, never authority.

- A reader MUST NOT grant access, change configuration or trust a host because of a record.
- A forged record can at most keep a station off the air, take one off, or make it warn its user. The check fails safe: it can stop a transmitter, never start one. Only a sender on the same link can do even that by default, and never to a repeater unless its user chose it ([section 5](#loop-and-overlap-check)).
- Readers MUST check every value: lengths, ranges and tokens. A value out of range is treated as unknown.

**Privacy.** Callsign, ID and frequencies are already public on the air. `mac` is already visible to every device on the same local network; it is used only as the last tie-break, and MUST be the address of the interface the record is sent on. Location is not public, so `loc` is optional, at most 6 characters (a square of about 5 by 2.5 km), and SHOULD be off unless the user turns it on. A publisher SHOULD let its user leave out `sw`, which tells everyone on the network which software version runs and so which known flaws it has, and `logins`. Serial numbers, other interfaces' addresses and network passwords never go in the record.

## 8. Vendor records alongside

Software MAY publish its own record next to this one, under its own service type, for anything that is its own: its API, certificate fingerprint, management details. The station's on-air details belong in `_amateur-radio._udp`, so every reader finds them in one place.

A reader that also understands a vendor's record SHOULD treat the two as one station when they come from the same host.

## 9. Examples

**A simplex DMR and System Fusion hotspot**, on air, logged in to two DMR networks:

```
Instance:  MW0MWZ Shack DMR._amateur-radio._udp.local.
Subtypes:  _dmr, _ysf, _hotspot
SRV:       0 0 0 pi-star.local.
TXT:       txtvers=1 role=hotspot call=MW0MWZ modes=dmr,ysf id=2345678
           sw=Pi-Star/2026.12.01.2 rf=on rx=438800000 tx=438800000
           dmrcc=1 dmrts=2 logins=dmr/BM/234567801/7200,dmr/TGIF/234567801/7180
           up=86400 joined=86380 mac=b827eb12a4f0
```

**A dual-radio hotspot**: two RF channels on one host, so two instances, each with its own frequencies and modes:

```
Instance:  G4XYZ Loft DMR._amateur-radio._udp.local.
Subtypes:  _dmr, _hotspot
SRV:       0 0 0 g4xyz-loft.local.
TXT:       txtvers=1 role=hotspot call=G4XYZ modes=dmr id=2350001 rf=on
           rx=438612500 tx=438612500 dmrcc=1 dmrts=2 up=3600 joined=3590
           mac=b827eb3399c1

Instance:  G4XYZ Loft M17._amateur-radio._udp.local.
Subtypes:  _m17, _hotspot
SRV:       0 0 0 g4xyz-loft.local.
TXT:       txtvers=1 role=hotspot call=G4XYZ modes=m17 rf=on
           rx=433475000 tx=433475000 m17can=0 up=3600 joined=3590
           mac=b827eb3399c1
```

**A duplex repeater** working D-STAR, DMR and FM, with CTCSS access on FM:

```
Instance:  GB3XX Repeater._amateur-radio._udp.local.
Subtypes:  _dstar, _dmr, _fm, _repeater
SRV:       0 0 0 gb3xx.local.
TXT:       txtvers=1 role=repeater call=GB3XX modes=dstar,dmr,fm
           sw=MMDVM-Host/20261201 rf=on rx=430875000 tx=438475000
           dstarmod=B dmrcc=3 dmrts=1,2 fmctcss=77.0 up=604800 joined=604790
           mac=dca6320b51c7 loc=IO81
```

**A car hotspot that gave way** to the first example when it joined the same network:

```
Instance:  MW0MWZ Car DMR._amateur-radio._udp.local.
Subtypes:  _dmr, _hotspot
SRV:       0 0 0 car-pi.local.
TXT:       txtvers=1 role=hotspot call=MW0MWZ modes=dmr id=2345678
           sw=Pi-Star/2026.12.01.2 rf=held rfsince=40
           heldby=MW0MWZ/b827eb12a4f0 rx=438800000 tx=438800000 dmrcc=1
           dmrts=2 up=10800 joined=45 mac=dca6320c88e1
```

**A DMR and System Fusion hotspot that gave way on DMR only**, to a DMR-only hotspot on the same frequency and Colour Code, and keeps System Fusion on the air:

```
Instance:  M0ABC Shack DMR._amateur-radio._udp.local.
Subtypes:  _dmr, _ysf, _hotspot
SRV:       0 0 0 m0abc-shack.local.
TXT:       txtvers=1 role=hotspot call=M0ABC modes=dmr,ysf id=2351234
           rf=on heldmodes=dmr heldby=G4XYZ/b827eb3399c1 rx=438800000
           tx=438800000 dmrcc=1 dmrts=2 up=7200 joined=30 mac=dca6320d1e22
```

Its System Fusion still lands on the other hotspot's receiver, which does not decode it: an RF overlap, which both warn about.

**A phone app** with no RF:

```
Instance:  M0ABC Phone._amateur-radio._udp.local.
Subtypes:  _dmr, _m17, _app
SRV:       0 0 0 m0abc-phone.local.
TXT:       txtvers=1 role=app call=M0ABC modes=dmr,m17 id=2351234
           sw=ExampleApp/3.2 logins=dmr/BM/2351234/600
```

The app has no `rf`, `rx` or `tx`: its `modes` says which networks it talks, and it takes no part in the loop check.

## 10. IANA considerations and versioning

**Service name.** `amateur-radio` is not registered yet. It is to be registered in the [Service Name and Transport Protocol Port Number Registry](https://www.iana.org/assignments/service-names-port-numbers/) under [RFC 6335](https://www.rfc-editor.org/rfc/rfc6335), with:

| Field | Value |
| --- | --- |
| Service name | `amateur-radio` |
| Transport protocol | `udp` |
| Port | None |
| Description | Amateur radio station discovery |
| Reference | This specification |
| Defined TXT keys | `txtvers`, `role`, `call`, `modes`, `id`, `sw`, `rf`, `rfsince`, `heldmodes`, `heldby`, `rx`, `tx`, `logins`, `up`, `joined`, `mac`, `loc`, `api`, and the access keys of section 4 |

**Versioning.** `txtvers` changes only when a change would mislead an earlier reader. New keys, mode tokens and role tokens do not change it: earlier readers ignore what they do not know. A reader that finds a `txtvers` it does not know MUST NOT act on the record (no loop check), but MAY show it.

## 11. Open questions

These are open for discussion in the [issues](https://github.com/MW0MWZ/amateur-radio-discovery/issues):

- Who registers the name with IANA.
- Whether `m17` receivers decode only their own `m17can`; until confirmed, M17 is always heard.
- Whether a `p25` receiver set to accept any NAC (`F7E`) should be published, so it counts as hearing every NAC.
- One 12.5 kHz spacing for every mode, or a channel width per mode (6.25 kHz for D-STAR and NXDN, wider for FM).
- Whether `dpmr` needs an access key (dPMR colour code). `ysf` needs none: a receiver that squelches on DG-ID still counts as hearing every DG-ID, so YSF is always heard, which errs on the safe side.
