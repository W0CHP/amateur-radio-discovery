# Loop prevention

When two stations can hear each other on the same mode, they can form a loop: what one transmits, the other receives and sends to the network, which sends it back. This page explains how stations use their records to stop that before it happens, and how they agree which one stays on the air.

## The problem

You have a hotspot at home on 438.800 MHz DMR, and another in the car on the same frequency. You drive home and the car hotspot joins the house Wi-Fi. Both are now on the same network and the same frequency: each transmits into the other's receiver, and every call loops.

## The check in one sentence

**If your transmitter lands on another station's receiver, or theirs on yours, on a mode that receiver would decode, one of you must stay off the air, and the records say which.**

## The decision tree

Each station runs this for every neighbour. Steps 1 to 4 below explain each box.

```mermaid
flowchart TD
    start(["A neighbour's record arrives or changes,<br/>or this station is about to go on air"])
    state{"Is their <code>rf</code> <b>on</b> or <b>starting</b>,<br/>and are they not ignored?"}
    overlap{"Is either station's <code>tx</code> or <code>pocsagtx</code><br/>within 12.5 kHz of the other's <code>rx</code>?"}
    paging{"Are two transmit frequencies within<br/>12.5 kHz, one carrying <code>pocsag</code>?"}
    heard{"Would that receiver decode<br/>a mode on it? (step 2)"}
    clear(["Clear: both stay on"])
    pagewarn(["Paging clash: both stay on, warn the user"])
    rfwarn(["RF overlap: both stay on, warn the user"])
    relayed{"Is the other station on the link?"}
    loopwarn(["Loop through a relay: both stay on, warn the user"])
    loop[["Loop: exactly one station stays on"]]
    t0{"1. Exactly one of them a <b>repeater</b>?"}
    t1{"2. One <b>on</b>, the other <b>starting</b>?"}
    t2{"3. Both publish <code>joined</code>,<br/>more than 10 s apart?"}
    t3{"4. Both publish <code>up</code>,<br/>more than 10 s apart?"}
    t4{"5. Both publish <code>mac</code>,<br/>and they differ?"}
    w0(["The <b>repeater</b> stays on"])
    w1(["The one <b>on</b> stays on"])
    w2(["The one that <b>joined first</b> stays on"])
    w3(["The one that <b>started first</b> stays on"])
    w4(["The <b>highest</b> <code>mac</code> stays on"])
    w5(["The <b>highest</b> instance name stays on"])
    held(["The other publishes <code>rf=held</code> and <code>heldby</code>,<br/>and checks again when the winner changes, leaves<br/>or stops answering. A repeater that lost<br/>warns its user instead, unless told to act"])

    start --> state
    state -- "No: held, off or fault" --> clear
    state -- Yes --> overlap
    overlap -- No --> paging
    paging -- Yes --> pagewarn
    paging -- No --> clear
    overlap -- Yes --> heard
    heard -- No --> rfwarn
    heard -- Yes --> relayed
    relayed -- No --> loopwarn
    relayed -- Yes --> loop
    loop --> t0
    t0 -- Yes --> w0
    t0 -- No --> t1
    t1 -- Yes --> w1
    t1 -- No --> t2
    t2 -- Yes --> w2
    t2 -- No --> t3
    t3 -- Yes --> w3
    t3 -- No --> t4
    t4 -- Yes --> w4
    t4 -- No --> w5
    w0 --> held
    w1 --> held
    w2 --> held
    w3 --> held
    w4 --> held
    w5 --> held
```

## Step 1: do the frequencies overlap?

Two frequencies **overlap** when they are less than 12.5 kHz apart. Check both directions:

- your `tx` (and `pocsagtx`) against their `rx`
- their `tx` (and `pocsagtx`) against your `rx`

Only stations with `rf=on` or `rf=starting` count: one that is `held`, `off` or `fault` is not on the air. Leave out any mode listed in `heldmodes`: the station has stopped it. POCSAG is transmit only: it never counts as received.

## Step 2: would the receiver decode it?

On the overlapping frequency, take the modes both stations work, and ask whether the receiver would decode each one:

| Mode | Decoded when |
| --- | --- |
| DMR | Same Colour Code (`dmrcc`) |
| NXDN | Same RAN (`nxdnran`), or either is 0 |
| P25 | Same NAC (`p25nac`) |
| D-STAR, YSF, M17, FM and the rest | Always |

A missing access key counts as the same: when in doubt, assume it can loop. Timeslots don't matter: DMR on the same frequency and Colour Code can loop whichever slots the two stations use.

## Step 3: what is it?

| What you found | It is | Result |
| --- | --- | --- |
| Overlap, and a mode is decoded | A loop | One station stays off the air: step 4 decides which. The user cannot turn this off, but can ignore one particular station they know is out of range. |
| The same, with a station heard only through a relay | A loop, through a relay | Both stay on. Warn the user. |
| Overlap, but nothing is decoded | RF overlap | Both stay on. Warn the user; they may dismiss it. |
| Two transmitters overlap, one paging with POCSAG | Paging clash | Both stay on. Warn the user: pages will be garbled. |
| No overlap | Clear | Both stay on. |

## Step 4: who stays on?

Both stations run the same steps on the same records, so both reach the same answer. The first step that tells them apart decides:

1. **A repeater wins.** A repeater stays on; a hotspot or radio gives way to it.
2. **On the air wins.** `rf=on` beats `rf=starting`.
3. **Joined first wins.** The station that joined the network earlier (`joined`) stays on. A newcomer gives way to the station already there.
4. **Started first wins.** The station running longer (`up`) stays on.
5. **Highest MAC wins.** The higher `mac` stays on.
6. **Highest instance name wins.** Names are unique on a network, so this always decides.

Steps 3 and 4 only count when both stations publish the key and the times are more than 10 seconds apart. Step 5 only counts when both publish `mac`.

A repeater that loses (to another repeater) warns its user and stays on the air, unless its user has told it to give way by itself.

To compare times, turn the seconds into moments when the record arrives: joined at = time received − `joined`, started at = time received − `up`.

The station that gives way stops only the modes that loop. If that is all of them, it publishes `rf=held`; if not, it stays `rf=on` and lists the stopped modes in `heldmodes`, so a DMR and System Fusion hotspot next to a DMR-only one keeps System Fusion. Either way it publishes `heldby` naming the station it gave way to, tells its user which station it gave way to, and checks again when that station changes or leaves.

A station that loses power sends no goodbye, so the held station does not wait for one: it asks for the winner's record at least once a minute, and when two asks at least 10 seconds apart go unanswered, it treats the winner as gone. A dead winner frees the stations it held within about 90 seconds.

## Going on air

1. Publish `rf=starting`.
2. Ask for every station's record (an mDNS query), ask again a second later, and listen for at least 5 seconds.
3. Run the check against every station heard.
4. If clear, or the tie-break says stay on, publish `rf=on` and transmit. Otherwise publish `rf=held` and `heldby`.
5. Run the check again whenever a neighbour arrives, changes or leaves, or your own settings change.

## Examples

All frequencies in MHz. [test-vectors/loop-check.json](../test-vectors/loop-check.json) has these and more as test cases, with the answer each station must reach; [examples/loopcheck.py](../examples/loopcheck.py) checks itself against them.

| You | Them | Result |
| --- | --- | --- |
| DMR CC1, simplex 438.800 | DMR CC1, simplex 438.800 | Loop |
| DMR CC1, simplex 438.800 | DMR CC2, simplex 438.800 | RF overlap: CC2 is not decoded by a CC1 receiver |
| DMR CC1, simplex 438.800 | YSF, simplex 438.800 | RF overlap: no mode in common |
| DMR CC1, simplex 438.800 | DMR, no `dmrcc`, simplex 438.800 | Loop: an unknown Colour Code counts as the same |
| DMR CC1, simplex 438.800 | DMR CC1, simplex 438.825 | Clear: 25 kHz apart |
| DMR CC1, simplex 438.800 | DMR CC1, simplex 438.805 | Loop: 5 kHz apart |
| DMR CC1, duplex rx 430.875 / tx 438.475 | DMR CC1, simplex 430.875 | Loop: their transmitter is on your receiver. If you are the repeater, you stay on |
| DMR CC1, simplex 438.800 | DMR CC1, `rf=off` | Clear: their radio is off |
| DMR CC1, simplex 438.800 | DMR CC1, `rf=held` | Clear: they have already given way |

## The car comes home

The house hotspot started an hour ago, and joined the Wi-Fi as it did. The car hotspot has been running for 3 hours on mobile data, and has just joined the Wi-Fi. Both are on the air, on the same frequency and Colour Code: a loop.

1. Neither is a repeater: no decision.
2. Both are `rf=on`: no decision.
3. The house hotspot joined the network an hour ago; the car hotspot joined just now. **The house hotspot stays on, and the car hotspot gives way.**

The car hotspot now publishes `rf=held heldby=<house hotspot's call/mac>`, so anyone looking can see it is off the air and why. When the house hotspot leaves or goes off the air, the car hotspot checks again and comes back on.

Through the tree, as the car hotspot sees it:

| Box | Answer | Why |
| --- | --- | --- |
| Is their `rf` on or starting? | Yes | The house hotspot is `rf=on` |
| Is a `tx` within 12.5 kHz of the other's `rx`? | Yes | Both are on 438.800 |
| Would that receiver decode a mode on it? | Yes | DMR on both, both Colour Code 1 |
| Is the other station on the link? | Yes | The house hotspot's address is on the house network |
| Loop | | One must give way |
| 1. Exactly one of them a repeater? | No | Both are hotspots |
| 2. One on, the other starting? | No | Both are `rf=on` |
| 3. Both publish `joined`, more than 10 s apart? | Yes | The house joined an hour ago, the car 45 s ago |
| The one that joined first stays on | The house | The car publishes `rf=held` and `heldby` |

The house hotspot walks the same tree with the same records, reaches the same answer, and stays on.

Uptime alone would have picked the wrong one: the car hotspot has been running longer.

## What it cannot see

The check works only between stations that publish a record, on a network that passes multicast. Guest Wi-Fi that keeps devices apart, some mesh systems and a phone's hotspot pass none. So hearing nobody means "don't know", not "all clear": never tell the user a frequency is clear because no station was heard.

## Why it fails safe

mDNS has no authentication, so a record could be forged. The worst a forged record can do is keep a station off the air, or take one off. It can never put one on the air, so the check can only make things safer.

Only a station on the same link can take another off the air. A record relayed from another network, by an mDNS reflector or a VPN, only warns: a club network that relays mDNS cannot take members' hotspots off the air across a county because many of them use the same few frequencies. And a repeater only warns its user unless they choose otherwise, so one record cannot take a repeater off the air.
