# Changelog

Changes to the specification, newest first.

## Proposed

- A held station queries the winner's record at least once a minute and treats it as gone after two unanswered queries; publishers with RF use a 120-second TTL where they can.
- Only stations on the link can make another give way; a loop through a relay is a warning. A repeater wins the tie-break over other roles (new step 1), and a repeater that loses warns its user by default. Users may ignore one particular station.
- `heldmodes`: a station gives way on the modes that loop and keeps the rest on the air; `heldby` may name more than one station.
- A starting station queries before the check; hearing no stations means unknown, never clear.
- `joined` defined: what restarts it and what does not.
- A station that gave way stays off for at least 30 seconds and comes back through `rf=starting`; `dmrts` plays no part in the check; users may leave out `sw` and `logins`; a dual-radio example; YSF needs no access key.
- Test cases for the loop check, and a reference implementation.

## Version 1, draft (2026-12-01)

- `rf` states `held` and `fault` alongside `starting`, `on` and `off`; `rfsince`; `heldby`.
- `joined` and `mac`; the loop check's "heard" rules (DMR Colour Code, NXDN RAN, P25 NAC); the tie-break order (on air, joined, up, MAC, instance name); going on air.
- First public draft: service type `_amateur-radio._udp`, one instance per RF channel, mode and role subtypes, the TXT keys, mode and role registries, publishing and reading rules, the loop and overlap check, internationalisation, and security and privacy.
