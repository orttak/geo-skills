"""Where do sidewalks and cycle ways in OSM break, double or hang in the air? Reads OSM, writes a local copy.

  python osm_paths.py <osm.xml[.gz]> --crs EPSG:25832 -o out/             audit
  python osm_paths.py apply <osm> --crs ... -o out/ --links out/links.json   draw the links a reviewer set to "accept"
  python osm_paths.py selftest

out/paths.json     findings by code, components per mode
out/links.json     link proposals, decision "open": set "accept" or "reject" with a reason, then run apply
out/repaired.osm   local copy for the optional link-review step; M2 findings are proposals

Codes: M1 drawn beside the street and also tagged on it. M2 drawn, the street does not say so. M3 tagged separate, nothing drawn.
M4 a cycle way ends for cyclists. M5 a crossing way that joins no walkway at one end. M6 separate cycle way without oneway.
T1 an end within 3 m of another way. T2 two ways cross at one level without a common node. T3 the same two nodes joined twice.
Right-hand traffic.
"""
import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from shapely import STRtree
from shapely.geometry import LineString, Point

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "osm-junction-consolidation" / "scripts"))
import osmnet as O  # noqa: E402
from osm_junctions import write_osm  # noqa: E402

PATHS = {"footway", "path", "cycleway", "pedestrian", "steps"}
ALL = O.CARS | PATHS | {"track", "busway"}
SIDE = 20.0          # m from the street line in which a parallel way counts as its sidewalk or cycle way
SNAP = 3.0           # m; an end this close to another way is nearly always a drawing gap
REACH = 15.0         # m; longest link proposed from a cycle way end to a carriageway
WALLS = ("building", "railway", "waterway")
DOOR = {"entrance", "door", "ferry", "indoor", "level"}        # ends that are meant to be ends
BARRIER = {"fence", "wall", "hedge", "retaining_wall", "guard_rail", "city_wall"}


def rides(t):
    """May a cyclist use this way? yes / no / unknown, from tags only. National defaults are not in OSM."""
    b, h = t.get("bicycle"), t["highway"]
    if b in ("no", "use_sidepath", "dismount", "private"):
        return "no"
    if b in ("yes", "designated", "permissive", "destination") or h == "cycleway":
        return "yes"
    if h in ("motorway", "motorway_link", "footway", "pedestrian", "steps", "busway"):
        return "no"
    if h in ("trunk", "trunk_link", "path") or t.get("access") in ("no", "private") or t.get("vehicle") == "no":
        return "unknown"
    return "yes"


def walks(t):
    if t.get("foot") in ("no", "private", "use_sidepath") or t["highway"] in ("motorway", "motorway_link", "busway"):
        return False
    return t["highway"] != "cycleway" or t.get("foot") in ("yes", "designated", "permissive")


def kind(t):
    """What a separately drawn way is: cycle, foot, both, or None for a street."""
    if t["highway"] not in PATHS or t["highway"] == "steps":
        return None
    c = t["highway"] == "cycleway" or t.get("bicycle") in ("designated", "yes")
    return "both" if c and walks(t) and (t["highway"] != "cycleway") else "cycle" if c else "foot"


def side_tag(t, key, side):
    return t.get(f"{key}:{side}") or t.get(f"{key}:both") or {None: None, "both": "yes", "left": "no", "right": "no", side: "yes"}.get(t.get(key), t.get(key))


def components(net, ok):
    par = {}

    def find(x):
        while par.setdefault(x, x) != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    use = [g for g in net.segs if ok(g["tags"])]
    for g in use:
        par[find(g["a"])] = find(g["b"])
    size = Counter()
    for g in use:
        size[find(g["a"])] += g["len"]
    tot = sum(size.values()) or 1
    return {"length_km": round(tot / 1000, 1), "components": len(size), "largest_share": round(max(size.values(), default=0) / tot, 3), "components_over_100_m": sum(v > 100 for v in size.values())}


def audit(net):
    F, links = [], []
    lines = [LineString(g["xy"]) for g in net.segs]
    tree = STRtree(lines)
    walls = [LineString([net.xy[r] for r in refs]) for refs, t in net.ways.values() if len(refs) > 1 and (any(t.get(k, "no") != "no" for k in WALLS) or t.get("barrier") in BARRIER)]
    wall = STRtree(walls)
    blocked = lambda g: any(walls[i].crosses(g) for i in wall.query(g))  # noqa: E731
    xs, ys = zip(*(p for g in net.segs for p in g["xy"]))
    x0, x1, y0, y1 = min(xs) + 30, max(xs) - 30, min(ys) + 30, max(ys) - 30

    # beside the street: drawn against tagged
    drawn = Counter()
    for i, g in enumerate(net.segs):
        t, ln = g["tags"], lines[i]
        if t["highway"] not in O.STREETS or t["highway"].startswith("motorway") or ln.length < 40:
            continue
        for side in ("left", "right"):
            hit = {"foot": [], "cycle": []}
            stations = np.arange(15, ln.length - 15, 10)
            for s in stations:
                p, q = ln.interpolate(s), ln.interpolate(s + 0.5)
                dx, dy = (q.x - p.x) / 0.5, (q.y - p.y) / 0.5
                sg = 1 if side == "left" else -1
                ray = LineString([(p.x - sg * 0.5 * dy, p.y + sg * 0.5 * dx), (p.x - sg * SIDE * dy, p.y + sg * SIDE * dx)])
                h0, got = math.degrees(math.atan2(dy, dx)), {"foot": None, "cycle": None}
                for d, k in sorted((x.distance(p), int(k)) for k in tree.query(ray, predicate="intersects") if k != i for x in [lines[k].intersection(ray)]):
                    if net.level(i) != net.level(k):
                        continue
                    if net.segs[k]["tags"]["highway"] in O.STREETS:
                        break                               # the next street begins here
                    z = lines[k]
                    r = z.project(p)
                    a, b = z.interpolate(max(r - 2, 0)), z.interpolate(min(r + 2, z.length))
                    if O.angle(math.degrees(math.atan2(b.y - a.y, b.x - a.x)), h0, 180) > 20 or net.segs[k]["tags"].get("footway") == "crossing":
                        continue
                    for m in ("foot", "cycle"):
                        if kind(net.segs[k]["tags"]) in (m, "both") and got[m] is None:
                            got[m] = k
                for m in hit:
                    hit[m].append(got[m])
            for m, key in (("foot", "sidewalk"), ("cycle", "cycleway")):
                share, said = sum(k is not None for k in hit[m]) / max(len(hit[m]), 1), side_tag(t, key, side)
                row = {"way": g["way"], "from_node": g["a"], "to_node": g["b"], "highway": t["highway"], "side": side, "mode": m, "tag": said, "drawn_share": round(share, 2), "length_m": round(ln.length)}
                if said is None and share > 0 and "sidepath" not in t.get("foot" if m == "foot" else "bicycle", ""):
                    samples = [{"station_m": float(s), "path_way": net.segs[k]["way"]}
                               for s, k in zip(stations, hit[m]) if k is not None]
                    F.append({"code": "M2", **row, "matched_samples": samples})
                if share >= 0.8:
                    drawn[m] += 1
                    if said in ("yes", "track", "left", "right"):
                        F.append({"code": "M1", **row, "drawn_ways": sorted({net.segs[k]["way"] for k in hit[m] if k is not None})})
                elif said == "separate" and share <= 0.2:
                    F.append({"code": "M3", **row})

    # ends
    deg, bike = Counter(), defaultdict(list)
    for i, g in enumerate(net.segs):
        for n in (g["a"], g["b"]):
            deg[n] += 1
            if rides(g["tags"]) != "no":
                bike[n].append(i)
    for n in deg:
        (s, _), x, y = net.at[n][0], *net.xy[n]
        if not (x0 < x < x1 and y0 < y < y1) or net.nodes[n][2].get("noexit") == "yes" or DOOR & net.nodes[n][2].keys() or net.nodes[n][2].get("amenity") == "parking_entrance":
            continue
        free, rid = deg[n] == 1, [i for i in bike[n] if rides(net.segs[i]["tags"]) == "yes" and net.segs[i]["tags"]["highway"] in PATHS]
        stop = len(bike[n]) == 1 and bool(rid)
        if not free and not stop:
            continue
        own = rid[0] if stop else s
        if {"indoor", "level"} & net.segs[own]["tags"].keys() or net.segs[own]["tags"].get("service") in ("driveway", "parking_aisle", "drive-through"):
            continue
        p = Point(x, y)
        cand = sorted((lines[k].distance(p), int(k)) for k in tree.query(p.buffer(REACH)) if n not in net.segs[k]["refs"] and net.level(k) == net.level(own) and not {"indoor", "level"} & net.segs[k]["tags"].keys())
        close = [(d, k) for d, k in cand if d <= SNAP and not blocked(LineString([p, lines[k].interpolate(lines[k].project(p))]))]
        if free and close:
            F.append({"code": "T1", "node": n, "way": net.segs[own]["way"], "highway": net.segs[own]["tags"]["highway"], "distance_m": round(close[0][0], 2), "to_way": net.segs[close[0][1]]["way"]})
        if stop:
            F.append({"code": "M4", "node": n, "way": net.segs[own]["way"], "free_end": free, "designated": net.segs[own]["tags"]["highway"] == "cycleway" or net.segs[own]["tags"].get("bicycle") == "designated", "goes_on_only_for": sorted({net.segs[i]["tags"]["highway"] for i, _ in net.at[n]} - {"cycleway"}) if not free else None})
        if free and net.segs[own]["tags"].get("footway") == "crossing":
            F.append({"code": "M5", "node": n, "way": net.segs[own]["way"]})
        ok = next(((d, k) for d, k in (close if not stop else cand) if not stop or rides(net.segs[k]["tags"]) == "yes"), None)
        if ok and (free or stop):
            d, k = ok
            q = lines[k].interpolate(lines[k].project(p))
            seg = LineString([p, q])
            over = [int(j) for j in tree.query(seg, predicate="crosses") if j not in (k, own) and n not in net.segs[j]["refs"]]
            if not blocked(seg) and not over:
                links.append({"from_node": n, "from_way": net.segs[own]["way"], "to_way": net.segs[k]["way"], "to_highway": net.segs[k]["tags"]["highway"], "length_m": round(d, 2), "mode": "bicycle" if stop else "any",
                              "class": "drawing gap" if d <= SNAP else "change to the carriageway", "x": round(q.x, 2), "y": round(q.y, 2), "decision": "open", "reason": ""})

    # crossings without a node, doubled pieces, direction of cycle ways
    pair = defaultdict(list)
    for i, g in enumerate(net.segs):
        pair[frozenset((g["a"], g["b"]))].append(i)
        if g["tags"]["highway"] == "cycleway" and "oneway" not in g["tags"]:
            F.append({"code": "M6", "way": g["way"], "length_m": round(g["len"])})
        for k in tree.query(lines[i], predicate="crosses"):
            h = net.segs[k]
            if k > i and net.level(i) == net.level(k) and not set(g["refs"]) & set(h["refs"]) and not any("indoor" in z["tags"] or "level" in z["tags"] for z in (g, h)):
                F.append({"code": "T2", "ways": [g["way"], h["way"]], "highways": sorted((g["tags"]["highway"], h["tags"]["highway"]))})
    for v in pair.values():
        for a, b in zip(v, v[1:]):
            if lines[a].hausdorff_distance(lines[b]) < 0.5:
                F.append({"code": "T3", "ways": [net.segs[a]["way"], net.segs[b]["way"]]})
    return F, links, drawn


def run(osm, crs, outdir):
    net = O.Net(osm, crs, ALL)
    F, links, drawn = audit(net)
    D = Path(outdir)
    D.mkdir(parents=True, exist_ok=True)
    by = Counter(f["code"] for f in F)
    cross = [n for n, (_, _, t) in net.nodes.items() if t.get("highway") == "crossing"]
    kerb = [n for n in net.nodes if "kerb" in net.nodes[n][2]]
    cyc = {g["way"] for g in net.segs if g["tags"]["highway"] == "cycleway"}
    counts = {"street_sides_with_drawn_sidewalk": drawn["foot"], "street_sides_with_drawn_cycle_way": drawn["cycle"],
              **{f"{c}_{m}": sum(f["code"] == c and f["mode"] == m for f in F) for c in ("M1", "M2", "M3") for m in ("foot", "cycle")}, **{k: by[k] for k in ("M4", "M5", "T1", "T2", "T3")},
              "cycle_ways": len(cyc), "M6_cycle_ways": len({f["way"] for f in F if f["code"] == "M6"}), "crossing_nodes": len(cross), "crossing_nodes_with_kerb_or_island_tag": sum(any(k.startswith(("kerb", "crossing:island", "tactile_paving")) for k in net.nodes[n][2]) for n in cross), "kerb_nodes": len(kerb),
              "link_proposals": len(links), "T1_by_highway": dict(Counter(f["highway"] for f in F if f["code"] == "T1")), "M4_free_ends": sum(f["code"] == "M4" and f["free_end"] for f in F), "M4_designated": sum(f["code"] == "M4" and f["designated"] for f in F),
              "components": {"car": components(net, lambda t: t["highway"] in O.CARS), "bicycle": components(net, lambda t: rides(t) == "yes"), "cycle ways alone": components(net, lambda t: kind(t) in ("cycle", "both")), "foot": components(net, walks)}}
    (D / "paths.json").write_text(json.dumps({"counts": counts, "findings": F}, indent=1), encoding="utf-8")
    (D / "links.json").write_text(json.dumps(links, indent=1), encoding="utf-8")
    write_osm(osm, D / "repaired.osm", net, {})
    back = O.Net(D / "repaired.osm", crs, ALL)
    assert back.nodes.keys() == net.nodes.keys() and back.ways.keys() == net.ways.keys() and back.rels == net.rels, "the copy differs from the input in more than tags"
    return counts, F, links


def apply(osm, crs, outdir, links):
    """Draw accepted links: a new node on the target way where the link meets it, and a short way with provenance."""
    from pyproj import Transformer
    net, L = O.Net(osm, crs, ALL), [k for k in json.loads(Path(links).read_text(encoding="utf-8")) if k["decision"] == "accept"]
    if any(not k["reason"] for k in L):
        raise SystemExit("every accepted link needs a reason: what on the ground confirms it")
    tr = Transformer.from_crs(crs, 4326, always_xy=True)
    top = max(int(i) for i in [*net.nodes, *net.ways] if i.lstrip("-").isdigit()) + 2_000_000_000
    refs, add = {}, []
    for n, k in enumerate(L):
        w, node = k["to_way"], str(top + 2 * n)
        r = refs.setdefault(w, list(net.ways[w][0]))
        at = min(range(len(r) - 1), key=lambda i: LineString([net.xy[r[i]], net.xy[r[i + 1]]]).distance(Point(k["x"], k["y"])))
        near = min((r[at], r[at + 1]), key=lambda i: math.dist(net.xy[i], (k["x"], k["y"])))
        if math.dist(net.xy[near], (k["x"], k["y"])) < 0.5:
            node = near
        else:
            r.insert(at + 1, node)
            net.xy[node] = (k["x"], k["y"])
            lon, lat = tr.transform(k["x"], k["y"])
            add.append(f'<node id="{node}" version="1" lat="{lat:.8f}" lon="{lon:.8f}"/>')
        t = {"highway": "cycleway", "cycleway": "link"} if k["mode"] == "bicycle" else {a: b for a, b in net.ways[k["from_way"]][1].items() if a in ("highway", "foot", "bicycle", "access", "vehicle", "motor_vehicle", "segregated")}
        add.append(f'<way id="{top + 2 * n + 1}" version="1"><nd ref="{k["from_node"]}"/><nd ref="{node}"/>' + "".join(f"<tag k={O_q(a)} v={O_q(b)}/>" for a, b in {**t, "geotwin:source": "osm-multimodal-continuity link", "geotwin:reason": k["reason"]}.items()) + "</way>")
    D = Path(outdir) / "linked.osm"
    write_osm(osm, D, net, {w: [(r, {})] for w, r in refs.items()})
    s = D.read_text(encoding="utf-8")
    nodes, ways = "\n".join(a for a in add if a.startswith("<node")), "\n".join(a for a in add if a.startswith("<way"))
    i, j = s.index("<way"), s.rindex("</way>") + 6
    D.write_text(s[:i] + nodes + "\n" + s[i:j] + "\n" + ways + s[j:], encoding="utf-8")
    return {"drawn": len(L), "file": str(D), "components_before": components(net, lambda t: rides(t) == "yes"), "components_after": components(O.Net(D, crs, ALL), lambda t: rides(t) == "yes")}


def O_q(s):
    from xml.sax.saxutils import quoteattr
    return quoteattr(str(s))


def selftest():
    import tempfile
    from pyproj import Transformer
    tr = Transformer.from_crs(25832, 4326, always_xy=True)
    P = {1: (0, 0), 2: (200, 0), 3: (0, -8), 4: (200, -8), 5: (0, 8), 6: (120, 8), 7: (60, -30), 8: (60, 30), 9: (300, 300), 10: (-100, -100), 11: (200, 60), 12: (200, -60), 13: (201, -9.5), 14: (290, -9.5)}
    W = {1: ((1, 2), dict(highway="secondary", oneway="yes", sidewalk="right")), 2: ((3, 4), dict(highway="footway", footway="sidewalk")), 3: ((5, 6), dict(highway="cycleway")), 4: ((7, 8), dict(highway="footway")),
         5: ((10, 9), dict(highway="track", layer="5")), 6: ((11, 2, 4, 12), dict(highway="residential")), 7: ((13, 14), dict(highway="footway"))}
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "a.osm").write_text("<osm>" + "".join('<node id="%d" lon="%.9f" lat="%.9f"/>' % (i, *tr.transform(*p)) for i, p in P.items()) + "".join(
            f'<way id="{w}">' + "".join(f'<nd ref="{n}"/>' for n in ns) + "".join(f'<tag k="{k}" v="{v}"/>' for k, v in tg.items()) + "</way>" for w, (ns, tg) in W.items()) + "</osm>")
        c, F, L = run(t / "a.osm", "EPSG:25832", t / "o")
        rep = O.read(t / "o/repaired.osm")[1]["1"][1]
        z = next(k for k in L if k["from_node"] == "6")
        assert z["class"] == "change to the carriageway" and z["to_way"] == "1" and z["length_m"] == 8.0, L
        z |= {"decision": "accept", "reason": "dropped kerb in the image"}
        (t / "o/links.json").write_text(json.dumps(L))
        a = apply(t / "o/repaired.osm", "EPSG:25832", t / "o", t / "o/links.json")
    got = Counter(f["code"] for f in F)
    assert c["M1_foot"] == 1 and c["M2_foot"] == 0 and c["M2_cycle"] >= 1, c        # sidewalk drawn and tagged; cycle way covers 120 of 200 m
    partial = next(f for f in F if f["code"] == "M2" and f["way"] == "1" and f["mode"] == "cycle")
    assert partial["side"] == "left" and partial["drawn_share"] < 0.8
    assert all(s["path_way"] == "3" and s["station_m"] <= 120 for s in partial["matched_samples"])
    assert got["T2"] == 3 and got["T1"] == 1 and c["M6_cycle_ways"] == 1, got       # way 4 over 1, 2 and 3; way 7 ends 1 m beside way 6
    assert "cycleway:left" not in rep and a["drawn"] == 1 and a["components_after"]["components"] == a["components_before"]["components"] - 1, a
    print("selftest ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("osm", nargs="+")
    ap.add_argument("--crs", help="metric CRS of the area, e.g. EPSG:25832")
    ap.add_argument("-o", "--out", default="out")
    ap.add_argument("--links")
    a = ap.parse_args()
    if a.osm == ["selftest"]:
        sys.exit(selftest())
    if not a.crs or (a.osm[0] == "apply") != bool(a.links) or len(a.osm) != (2 if a.links else 1):
        ap.error("give one OSM file and --crs; apply also needs --links")
    print(json.dumps(apply(a.osm[1], a.crs, a.out, a.links) if a.links else run(a.osm[0], a.crs, a.out)[0], indent=1))
