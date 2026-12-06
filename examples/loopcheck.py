#!/usr/bin/env python3
"""Reference loop and overlap check (SPEC.md section 5).

check(a, b) takes two stations as seen at the same moment: each a dict of
the record's TXT keys (strings, as received) plus "name" (the instance
name) and "link" (True when the station is on the link, SPEC.md
"Reading"). It returns what station a should do about station b.

Run it with no arguments to check it against test-vectors/loop-check.json.
"""

import json
import os
import sys

SPACING = 12500  # Hz: two frequencies overlap when less than this apart


def ints(s, key):
    try:
        return int(s[key])
    except (KeyError, ValueError):
        return None


def modes(s):
    held = set(filter(None, s.get("heldmodes", "").split(",")))
    return [m for m in filter(None, s.get("modes", "").split(",")) if m not in held]


def counts(s):
    return s.get("rf") in ("on", "starting")


def transmits(s):
    """[(frequency, modes)] for a station's transmitters."""
    ms, tx, out = modes(s), ints(s, "tx"), []
    if tx is not None and [m for m in ms if m != "pocsag"]:
        out.append((tx, [m for m in ms if m != "pocsag"]))
    if "pocsag" in ms:
        f = ints(s, "pocsagtx")
        f = tx if f is None else f
        if f is not None:
            out.append((f, ["pocsag"]))
    return out


def receives(s):
    """(frequency, modes) for a station's receiver, or None."""
    ms, rx = [m for m in modes(s) if m != "pocsag"], ints(s, "rx")
    return (rx, ms) if rx is not None and ms else None


def same(a, b, key):
    """A missing key counts as the same."""
    return key not in a or key not in b or a[key].lower() == b[key].lower()


def heard(mode, tx, rx):
    if mode == "dmr":
        return same(tx, rx, "dmrcc")
    if mode == "nxdn":
        return same(tx, rx, "nxdnran") or tx.get("nxdnran") == "0" or rx.get("nxdnran") == "0"
    if mode == "p25":
        return same(tx, rx, "p25nac")
    return True


def looking(tx, rx):
    """Modes tx's transmitters loop into rx's receiver, and whether any overlap."""
    r, loops, overlap = receives(rx), set(), False
    if r is None:
        return loops, overlap
    for f, ms in transmits(tx):
        if abs(f - r[0]) < SPACING:
            overlap = True
            loops |= {m for m in ms if m in r[1] and heard(m, tx, rx)}
    return loops, overlap


def tie_break(a, b):
    """("a" or "b" stays on, the step that decided)."""
    ra, rb = a.get("role") == "repeater", b.get("role") == "repeater"
    if ra != rb:
        return ("a" if ra else "b"), 1
    if a.get("rf") != b.get("rf"):
        return ("a" if a.get("rf") == "on" else "b"), 2
    for step, key in ((3, "joined"), (4, "up")):
        x, y = ints(a, key), ints(b, key)
        if x is not None and y is not None and abs(x - y) > 10:
            return ("a" if x > y else "b"), step  # more seconds ago = earlier
    if "mac" in a and "mac" in b and a["mac"].lower() != b["mac"].lower():
        return ("a" if int(a["mac"], 16) > int(b["mac"], 16) else "b"), 5
    return ("a" if a["name"].encode() > b["name"].encode() else "b"), 6


def check(a, b):
    if not (counts(a) and counts(b)):
        return {"result": "clear"}
    ab, oab = looking(a, b)
    ba, oba = looking(b, a)
    loops = ab | ba
    if loops:
        if not b.get("link", True):
            return {"result": "loop-relayed"}
        stays, step = tie_break(a, b)
        loser = b if stays == "a" else a
        if loser.get("role") == "repeater":
            give = {"warns": True}
        elif set(modes(loser)) <= loops:
            give = {"rf": "held"}
        else:
            give = {"heldmodes": sorted(m for m in modes(loser) if m in loops)}
        return {"result": "loop", "stays_on": stays, "decided_by": step, "other": give}
    if oab or oba:
        return {"result": "rf-overlap"}
    for f, ms in transmits(a):
        for g, ns in transmits(b):
            if abs(f - g) < SPACING and ("pocsag" in ms or "pocsag" in ns):
                return {"result": "paging-clash"}
    return {"result": "clear"}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "..", "test-vectors", "loop-check.json")) as f:
        cases = json.load(f)["cases"]
    bad = 0
    for c in cases:
        for a, b, expect in ((c["a"], c["b"], c["expect"]), (c["b"], c["a"], flip(c["expect"]))):
            got = check(a, b)
            if got != expect:
                bad += 1
                print("FAIL", c["name"], "as", a["name"], "got", got, "want", expect)
    print(f"{len(cases)} cases, both ways: {'all pass' if not bad else str(bad) + ' failed'}")
    return 1 if bad else 0


def flip(e):
    """The same answer, seen from the other station."""
    e = dict(e)
    if "stays_on" in e:
        e["stays_on"] = "b" if e["stays_on"] == "a" else "a"
    return e


if __name__ == "__main__":
    sys.exit(main())
