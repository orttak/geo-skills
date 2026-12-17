"""Find the OSM nodes that are one junction, and where its approaches really end. Reads OSM, writes a local copy.

  python osm_junctions.py <osm.xml[.gz]> --crs EPSG:25832 -o out/      audit; writes the four files below
  python osm_junctions.py selftest

out/junctions.json   groups (accepted), proposals (need evidence), setbacks per approach, restrictions at risk, counts
out/repaired.osm     the input with junction=intersection on the inner pieces of accepted groups (osm2streets collapses them)
out/join.nod.xml     accepted groups as <join> elements for netconvert (-n)
out/summary.txt      the counts

Nothing is moved or deleted. The thresholds are empirical priors (see SKILL.md); recalibrate them with mine_deltas.py.
"""
import argparse
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from xml.sax.saxutils import quoteattr

import osmnet as O

ACCEPT = {"tagged": 60.0, "crossing": 20.0, "slip": 15.0}   # m of street between two nodes of one junction, by structure
PROPOSE = {"crossing": 50.0, "slip": 50.0, "none": 25.0}     # longer or unstructured: a question, not a merge
WIDTH = 60.0                                                 # m; an accepted group never grows wider than this
SIGNAL = 45.0                                                # m upstream in which a signal node is used to estimate the stop line
PRIOR = {"lane_end": (11, 16, 27), "stop_line": (12, 20, 29)}  # m P10 / P50 / P90 at crossings, surveyed


def group(net, accept=ACCEPT, width=WIDTH):
    """Accepted groups (shortest connector first, width limited) and the open proposals."""
    of, mem, inner, prop = {}, {}, defaultdict(list), []
    for c in sorted(net.connectors(60), key=lambda c: c["len"]):
        ev = O.evidence(net, c)
        if ev == "roundabout" or any(b or t or la != "0" for la, b, t in (net.level(s) for s, _ in c["segs"])):
            continue
        u, v = c["u"], c["v"]
        a, b = of.get(u, u), of.get(v, v)
        A, B = mem.get(a, [a]), mem.get(b, [b])
        if c["len"] <= accept.get(ev, 0):
            w = max((math.dist(net.xy[x], net.xy[y]) for x in A for y in B), default=0)
            if a == b or w <= width:
                if a != b:
                    mem[a] = A + B
                    mem.pop(b, None)
                    of.update(dict.fromkeys(mem[a], a))
                    inner[a] += inner.pop(b, [])
                inner[a].append((c, ev))
                continue
            prop.append((c, ev, f"accepted structure, but the group would be {w:.0f} m wide"))
        elif c["len"] <= PROPOSE.get(ev, 0):
            prop.append((c, ev, "length or structure outside the accepted range"))
    prop = [p for p in prop if of.get(p[0]["u"], p[0]["u"]) != of.get(p[0]["v"], p[0]["v"])]
    return mem, inner, prop


def setbacks(net, mem):
    """One row per approach of a crossing: where the approach ends, read from a signal node, else a prior range."""
    of, J, out = {n: g for g, m in mem.items() for n in m}, net.junction_nodes(), []
    for n in J:
        arms = net.at[n]
        for s, leaves_a in arms:
            g = net.segs[s]
            t, fwd = g["tags"], not leaves_a            # fwd: traffic towards n runs along the way
            ow = O.oneway(t)
            if ow and (ow == 1) != fwd:
                continue
            far = g["a"] if fwd else g["b"]
            if n in of and of.get(far) == of[n]:
                continue                                # inner piece: no approach
            cross = max((O.angle(net.bearing(s, leaves_a), net.bearing(x, a), 180) for x, a in arms if x != s), default=0)
            if cross < 60:
                continue                                # fork or merge: nothing to stop for
            run, sig, seg, f, end = 0.0, None, g, fwd, n
            while run < SIGNAL and sig is None:         # walk upstream, over two-arm nodes only
                refs, pts = (seg["refs"][::-1], seg["xy"][::-1]) if f else (seg["refs"], seg["xy"])
                for k in range(len(refs)):
                    run += math.dist(pts[k - 1], pts[k]) if k else 0
                    tg = net.nodes[refs[k]][2]
                    if run <= SIGNAL and tg.get("highway") == "traffic_signals" and (tg.get("traffic_signals:direction") or tg.get("direction")) in (None, "both", "forward" if f else "backward"):
                        sig = (run, refs[k])
                        break
                up = seg["a"] if f else seg["b"]
                nxt = [(x, a) for x, a in net.at[up] if net.segs[x] is not seg]
                if sig or len(nxt) != 1:
                    break
                seg, f, end = net.segs[nxt[0][0]], not nxt[0][1], up
            ctl = sig is not None or any(net.nodes[x][2].get("highway") == "traffic_signals" for x in mem.get(of.get(n), [n]))
            row = {"way": g["way"], "towards_node": n, "group": of.get(n), "cross_angle": round(cross), "signalised": ctl, "piece_m": round(g["len"], 1)}
            if sig and sig[0] > 2:
                row |= {"estimated_stop_line_m": round(sig[0], 1), "source": f"signal node {sig[1]}", "state": "inferred"}
            else:
                row |= {"range_m": PRIOR["stop_line" if ctl else "lane_end"], "source": "prior: needs image, survey or kerb line", "state": "unresolved"}
            out.append(row)
    return out


def restrictions(net, inner):
    """Turn restrictions that touch an inner piece: a merge can drop them without a word. Each must be checked afterwards."""
    own, out = defaultdict(set), []
    for g, cs in inner.items():
        for c, _ in cs:
            for s, _ in c["segs"]:
                own[net.segs[s]["way"]].add(g)
    for r, (mem, t) in net.rels.items():
        if t.get("type", "").startswith("restriction"):
            hit = {role: ref for ty, ref, role in mem if ty == "way" and ref in own}
            if hit:
                out.append({"relation": r, "restriction": t.get("restriction"), "inner_members": hit, "groups": sorted(set().union(*(own[w] for w in hit.values())))})
    return out


def write_osm(src, dst, net, tag):
    """The input with extra tags: {way id: [(refs, {k: v} or {})...]} pieces replace the way. Everything else is copied."""
    import gzip
    f = gzip.open(src, "rt", encoding="utf-8") if str(src).endswith(".gz") else open(src, encoding="utf-8")
    with f:
        text = f.read()
    new = max([0, *(int(w) for w in net.ways if w.lstrip("-").isdigit())]) + 1_000_000_000

    def one(m):
        nonlocal new
        w = re.search(r'\bid=["\'](-?\d+)', m.group(0)).group(1)
        if w not in tag:
            return m.group(0)
        parts = []
        for k, (refs, extra) in enumerate(tag[w]):
            t = {**net.ways[w][1], **extra, **({"geotwin:split_from": w} if len(tag[w]) > 1 else {})}
            i = w if k == 0 else str(new := new + 1)
            parts.append(f'<way id="{i}" version="1">' + "".join(f'<nd ref="{r}"/>' for r in refs) + "".join(f"<tag k={quoteattr(a)} v={quoteattr(b)}/>" for a, b in t.items()) + "</way>")
        return "\n".join(parts)
    Path(dst).write_text(re.sub(r"<way\b.*?</way>", one, text, flags=re.S), encoding="utf-8")


def pieces(net, inner):
    """Ways with an inner piece, cut so that only the piece gets the tag. A way a restriction names is never cut."""
    named = {ref for mem, _ in net.rels.values() for ty, ref, _ in mem if ty == "way"}
    mark, out, held = {s for cs in inner.values() for c, _ in cs for s, _ in c["segs"]}, {}, []
    by = defaultdict(list)
    for i, g in enumerate(net.segs):
        by[g["way"]].append((i in mark, g["refs"]))
    for w in {net.segs[s]["way"] for s in mark}:
        runs = []
        for hit, refs in by[w]:
            if runs and runs[-1][0] == hit:
                runs[-1][1] += refs[1:]
            else:
                runs.append([hit, list(refs)])
        if len(runs) > 1 and w in named:
            held.append(w)
            continue
        out[w] = [(r, {"junction": "intersection", "geotwin:source": "osm-junction-consolidation"} if hit else {}) for hit, r in runs]
    return out, held


def run(osm, crs, outdir):
    net = O.Net(osm, crs)
    mem, inner, prop = group(net)
    sb, rs = setbacks(net, mem), restrictions(net, inner)
    tag, held = pieces(net, inner)
    D = Path(outdir)
    D.mkdir(parents=True, exist_ok=True)
    desc = lambda c, ev: {"nodes": [c["u"], c["v"]], "length_m": round(c["len"], 1), "evidence": ev, "ways": sorted({net.segs[s]["way"] for s, _ in c["segs"]})}  # noqa: E731
    doc = {"groups": [{"id": g, "nodes": sorted(m), "width_m": round(max(math.dist(net.xy[a], net.xy[b]) for a in m for b in m), 1), "because": [desc(c, e) for c, e in inner[g]]} for g, m in sorted(mem.items())],
           "proposals": [{**desc(c, e), "why_open": w} for c, e, w in prop], "setbacks": sb, "restrictions_at_risk": rs, "ways_not_tagged_because_a_restriction_names_them": held}
    n = Counter(len(m) for m in mem.values())
    doc["counts"] = {"street_junction_nodes": len(net.junction_nodes()), "groups": len(mem), "nodes_in_groups": sum(k * v for k, v in n.items()), "largest_group_nodes": max(n, default=0),
                     "proposals": len(prop), "approaches": len(sb), "approaches_with_observed_stop_line": 0,
                     "signalised_approaches_without": sum(r["signalised"] for r in sb),
                     "approaches_with_signal_estimate": sum(r["state"] == "inferred" for r in sb),
                     "signalised_approaches_without_estimate": sum(r["signalised"] and r["state"] != "inferred" for r in sb), "restrictions": sum(t.get("type", "").startswith("restriction") for _, t in net.rels.values()), "restrictions_at_risk": len(rs)}
    (D / "junctions.json").write_text(json.dumps(doc, indent=1), encoding="utf-8")
    (D / "join.nod.xml").write_text("<nodes>\n" + "".join(f'  <join nodes="{" ".join(sorted(m))}"/>\n' for _, m in sorted(mem.items())) + "</nodes>\n", encoding="utf-8")
    write_osm(osm, D / "repaired.osm", net, tag)
    back = O.Net(D / "repaired.osm", crs)  # read back: same nodes, same relations, same street length, same junction nodes
    total = lambda m: round(sum(g["len"] for g in m.segs), 2)  # noqa: E731
    assert back.nodes.keys() == net.nodes.keys() and back.rels == net.rels and total(back) == total(net) and back.junction_nodes() == net.junction_nodes(), "the copy differs from the input in more than tags"
    txt = "\n".join(f"{k}: {v}" for k, v in doc["counts"].items())
    (D / "summary.txt").write_text(txt, encoding="utf-8")
    return doc


def selftest():
    """Two dual carriageways (12 m apart) crossing, signals 20 m before; a side street 18 m further that must stay apart."""
    import tempfile
    from pyproj import Transformer
    tr, P, W = Transformer.from_crs(25832, 4326, always_xy=True), {}, []

    def nd(x, y, **t):
        i = str(len(P) + 1)
        P[i] = (x, y, {k: v for k, v in t.items()})
        return i
    sw, se, ne, nw = nd(0, 0), nd(12, 0), nd(12, 12), nd(0, 12)
    s = {"highway": "traffic_signals"}
    e_sig, side = nd(-20, 0, **s), nd(30, 0)
    ow = {"highway": "primary", "oneway": "yes", "lanes": "2"}
    W += [([nd(-100, 0), e_sig, sw, se, side, nd(100, 0)], ow), ([nd(100, 12), ne, nw, nd(-100, 12)], ow), ([nd(0, 100), nw, sw, nd(0, -100)], ow), ([nd(12, -100), se, ne, nd(12, 100)], ow),
          ([side, nd(30, -90)], {"highway": "residential"})]
    rel = '<relation id="1"><member type="way" ref="1" role="from"/><member type="node" ref="2" role="via"/><member type="way" ref="4" role="to"/><tag k="type" v="restriction"/><tag k="restriction" v="no_left_turn"/></relation>'
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "a.osm"
        T = lambda d: "".join(f'<tag k="{k}" v="{v}"/>' for k, v in d.items())  # noqa: E731
        f.write_text("<osm>" + "".join('<node id="%s" lon="%.9f" lat="%.9f">%s</node>' % (i, *tr.transform(x, y), T(tg)) for i, (x, y, tg) in P.items())
                     + "".join(f'<way id="{k}">' + "".join(f'<nd ref="{n}"/>' for n in ns) + T(tg) + "</way>" for k, (ns, tg) in enumerate(W, 1)) + rel + "</osm>")
        incomplete = Path(t) / "incomplete.osm"
        incomplete.write_text('<osm><node id="1" lat="0" lon="0"/><node id="3" lat="0" lon="1"/><way id="4"><nd ref="1"/><nd ref="2"/><nd ref="3"/></way></osm>')
        try:
            O.read(incomplete)
        except ValueError as exc:
            assert "way 4" in str(exc) and "'2'" in str(exc)
        else:
            raise AssertionError("missing middle node was bridged")
        d = run(f, "EPSG:25832", Path(t) / "o")
        rep = O.read(Path(t) / "o/repaired.osm")[1]
    assert [g["nodes"] for g in d["groups"]] == [sorted([sw, se, ne, nw])], d["groups"]
    assert [sorted(p["nodes"]) for p in d["proposals"]] == [sorted([se, side])], d["proposals"]
    seen = [r for r in d["setbacks"] if r["state"] == "inferred"]
    assert len(seen) == 1 and seen[0]["estimated_stop_line_m"] == 20.0 and seen[0]["towards_node"] == sw, seen
    assert len(d["restrictions_at_risk"]) == 1 and sorted(d["ways_not_tagged_because_a_restriction_names_them"]) == ["1", "4"]
    assert sorted(len(r) for r, tg in rep.values() if tg.get("junction") == "intersection") == [2, 2], "only the two inner pieces"
    print("selftest ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("osm")
    ap.add_argument("--crs", help="metric CRS of the area, e.g. EPSG:25832")
    ap.add_argument("-o", "--out", default="out")
    a = ap.parse_args()
    if a.osm == "selftest":
        sys.exit(selftest())
    if not a.crs:
        ap.error("--crs is required")
    print(json.dumps(run(a.osm, a.crs, a.out)["counts"], indent=1))
