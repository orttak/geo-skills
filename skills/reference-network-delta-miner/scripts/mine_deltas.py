"""Raw OSM against a surveyed or curated network of the same area: what would have to change, as distributions.

  python mine_deltas.py xodr  <name> <osm.xml[.gz]> <map.xodr>               -o out/<name>.json
  python mine_deltas.py joins <name> <osm.xml[.gz]> <net.xml|patch.nod.xml>  -o out/<name>.json
  python mine_deltas.py report out/*.json                                    -o out/DELTAS.md
  python mine_deltas.py selftest

xodr  (OpenDRIVE): connector lengths inside and between reference junctions; setback from the surveyed stop line and from
      the lane end to the first OSM junction node; lane counts 5 to 100 m upstream; turn pocket length; cycle lane position.
joins (SUMO): which OSM nodes a person or a curated net merged into one junction, and how far apart they are.

No coordinate leaves the report, only distances, counts and shares. Right-hand traffic. Needs numpy, shapely, pyproj and
osmnet.py of the sibling skill osm-junction-consolidation.
"""
import argparse
import gzip
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from pyproj import CRS, Transformer
from shapely import STRtree
from shapely.geometry import LineString, MultiPoint, Point

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "osm-junction-consolidation" / "scripts"))
import osmnet as O  # noqa: E402

UP = (5, 10, 20, 30, 45, 60, 80, 100)      # m upstream of the stop line where lanes are counted
LIMIT = 80                                  # longest connector looked at
BINS = (5, 10, 15, 20, 25, 30, 35, 40, 50, 60, 80)
MIN_LANE = 2.0                              # m; a narrower driving lane is a taper, not a lane
STOP = {"294"}                              # sign code of the stop line (Germany). Other countries: --stop
CYCLE = {"cycleway", "path", "footway"}


# ---------------------------------------------------------------- OpenDRIVE
def _f(e, *k):
    return [float(e.get(x, 0) or 0) for x in k]


class Xodr:
    def __init__(self, path, stop=STOP):
        root = ET.parse(path).getroot()
        geo = root.find("header/geoReference")
        txt = re.sub(r"^!?\[CDATA\[|\]\]$", "", (geo.text or "").strip()) if geo is not None else ""
        off = root.find("header/offset")
        self.shift = _f(off, "x", "y") if off is not None else [0.0, 0.0]
        self.crs = CRS.from_user_input(txt)
        self.roads, self.stops = {}, []
        for r in root.iter("road"):
            lk = {}
            for k in ("predecessor", "successor"):
                e = r.find(f"link/{k}")
                if e is not None:
                    lk[k] = (e.get("elementType"), e.get("elementId"), e.get("contactPoint"))
            secs = []
            for sc in r.findall("lanes/laneSection"):
                secs.append((float(sc.get("s")), {int(ln.get("id")): (ln.get("type"), [_f(w, "sOffset", "a", "b", "c", "d") for w in ln.findall("width")])
                                                  for ln in sc.iter("lane") if int(ln.get("id"))}))
            self.roads[r.get("id")] = {
                "len": float(r.get("length")), "j": None if r.get("junction") == "-1" else r.get("junction"), "link": lk, "secs": secs,
                "plan": [(*_f(g, "s", "x", "y", "hdg", "length"), g[0].tag, g[0].attrib) for g in r.findall("planView/geometry")],
                "off": [_f(o, "s", "a", "b", "c", "d") for o in r.findall("lanes/laneOffset")]}
            self.stops += [(r.get("id"), float(s.get("s"))) for s in r.iter("signal") if s.get("type") in stop]
        self.conn = [(j.get("id"), c.get("incomingRoad"), c.get("connectingRoad"), c.get("contactPoint"))
                     for j in root.iter("junction") for c in j.iter("connection")]

    def pose(self, rid, s):
        R = self.roads[rid]
        s = min(max(s, 0.0), R["len"])
        s0, x, y, h, L, kind, a = ([g for g in R["plan"] if g[0] <= s + 1e-9] or R["plan"][:1])[-1]
        ds = min(max(s - s0, 0.0), L)
        if kind == "line":
            return x + ds * math.cos(h), y + ds * math.sin(h), h
        if kind in ("arc", "spiral"):
            k0 = float(a.get("curvature", a.get("curvStart", 0)))
            dk = 0.0 if kind == "arc" else (float(a["curvEnd"]) - k0) / L
            t = np.linspace(0, ds, 2 * max(int(ds), 4) + 1)
            th = h + k0 * t + dk * t * t / 2
            w = np.ones_like(t)  # Simpson
            w[1:-1:2], w[2:-1:2] = 4, 2
            w *= (t[1] - t[0]) / 3
            return x + float((w * np.cos(th)).sum()), y + float((w * np.sin(th)).sum()), float(th[-1])
        if kind == "paramPoly3":
            p = ds if a.get("pRange") == "arcLength" else ds / L
            u, v = (sum(float(a[c + q]) * p ** i for i, c in enumerate("abcd")) for q in "UV")
            du, dv = (sum(i * float(a[c + q]) * p ** (i - 1) for i, c in enumerate("abcd") if i) for q in "UV")
        else:  # poly3: u is approximated by the arc length
            u, v = ds, sum(float(a[c]) * ds ** i for i, c in enumerate("abcd"))
            du, dv = 1.0, sum(i * float(a[c]) * ds ** (i - 1) for i, c in enumerate("abcd") if i)
        return x + u * math.cos(h) - v * math.sin(h), y + u * math.sin(h) + v * math.cos(h), h + math.atan2(dv, du)

    def lanes(self, rid, s, d):
        """Lanes travelled in direction d (+1 along s), from the reference line outwards: (type, width, centre offset t)."""
        R = self.roads[rid]
        s0, L = ([x for x in R["secs"] if x[0] <= s + 1e-6] or R["secs"][:1])[-1]

        def ev(rows, x):
            return next((a + b * (x - o) + c * (x - o) ** 2 + e * (x - o) ** 3 for o, a, b, c, e in reversed(rows) if o <= x + 1e-9), 0.0)
        t, out = ev(R["off"], s), []
        for lid in sorted((k for k in L if (k < 0) == (d > 0)), key=abs):
            w = max(ev(L[lid][1], s - s0), 0.0)
            out.append((L[lid][0], w, t - w / 2 if lid < 0 else t + w / 2))
            t = t - w if lid < 0 else t + w
        return out

    def up(self, rid, d, back):
        """Station `back` metres upstream of the end a vehicle travelling in direction d reaches. None past the road chain."""
        for _ in range(60):
            L = self.roads[rid]["len"]
            if back <= L:
                return rid, (L - back if d > 0 else back), d
            lk = self.roads[rid]["link"].get("predecessor" if d > 0 else "successor")
            if lk is None or lk[0] != "road" or lk[1] not in self.roads:
                return None
            back -= L
            rid, d = lk[1], (1 if lk[2] == "end" else -1)
        return None

    def approaches(self):
        """{(incoming road, direction, junction): stop line position relative to the lane end (+ inside the junction), or None}"""
        out = defaultdict(list)
        for rid, R in self.roads.items():
            if R["j"] is None:
                for k, d in (("successor", 1), ("predecessor", -1)):
                    lk = R["link"].get(k)
                    if lk and lk[0] == "junction":
                        out[(rid, d, lk[1])] += []
        at = {(i, d): (i, d, j) for i, d, j in out}
        by = defaultdict(set)
        for j, inc, con, cp in self.conn:
            for d in (1, -1):
                if (inc, d, j) in out:
                    by[(con, cp)].add((inc, d, j))
        for rid, s in self.stops:
            R = self.roads[rid]
            if R["j"] is None:
                d = 1 if R["len"] - s < s else -1
                if (rid, d) in at:
                    out[at[(rid, d)]].append(-(R["len"] - s if d > 0 else s))
            else:
                cp = "start" if s <= R["len"] / 2 else "end"
                for a in by[(rid, cp)]:
                    out[a].append(s if cp == "start" else R["len"] - s)
        return {k: (float(np.median(v)) if v else None) for k, v in out.items()}

    def hulls(self):
        P = defaultdict(list)
        for rid, R in self.roads.items():
            if R["j"]:
                for s in {min(s, R["len"]) for s in np.arange(0, R["len"] + 4, 4.0)}:
                    x, y, h = self.pose(rid, s)
                    P[R["j"]] += [(x - c * math.sin(h), y + c * math.cos(h)) for d in (1, -1) for ty, w, c in self.lanes(rid, s, d) if ty == "driving" and w > 1]
        return {j: MultiPoint(p).convex_hull.buffer(8) for j, p in P.items() if len(p) > 2}


# ---------------------------------------------------------------- matching
class Snap:
    """Nearest OSM segment a vehicle at (x, y) with heading h (deg) can be travelling on."""

    def __init__(self, net):
        self.net, self.geo = net, [LineString(g["xy"]) for g in net.segs]
        self.tree = STRtree(self.geo)

    def __call__(self, x, y, h, reach=15.0, turn=30.0, both=False):
        p, best = Point(x, y), None
        for i in self.tree.query(p.buffer(reach)):
            g = self.geo[i]
            d = g.distance(p)
            if d > reach:
                continue
            q = g.project(p)
            a, b = g.interpolate(max(q - 2, 0)), g.interpolate(min(q + 2, g.length))
            b0 = math.degrees(math.atan2(b.y - a.y, b.x - a.x))
            ow = 0 if both else O.oneway(self.net.segs[i]["tags"])
            for fwd in (True, False):
                if ow and (ow == 1) != fwd:
                    continue
                dev = O.angle(b0 if fwd else b0 + 180, h)
                if dev <= turn and (best is None or d + dev / 10 < best[0]):
                    best = (d + dev / 10, int(i), fwd, q)
        return best and best[1:]

    def ahead(self, seg, fwd, q, J, limit=80.0):
        """Metres to the first junction node downstream, that node, and metres to a traffic_signals node on the way."""
        n, sig, g = self.net, None, self.net.segs[seg]
        base = -q if fwd else q - g["len"]
        for _ in range(40):
            run, refs, pts = base, g["refs"] if fwd else g["refs"][::-1], g["xy"] if fwd else g["xy"][::-1]
            for k in range(1, len(refs)):
                run += math.dist(pts[k - 1], pts[k])
                t = n.nodes[refs[k]][2]
                if run > -15 and sig is None and t.get("highway") == "traffic_signals":
                    if (t.get("traffic_signals:direction") or t.get("direction")) in (None, "both", "forward" if fwd else "backward"):
                        sig = run
            base += g["len"]
            node = g["b"] if fwd else g["a"]
            if base > limit:
                return None
            if node in J:
                return base, node, sig
            nxt = [e for e in n.at[node] if e[0] != seg]
            if len(nxt) != 1:
                return None
            seg, fwd = nxt[0]
            g = n.segs[seg]
        return None


def cls(t):
    h = t["highway"].replace("_link", "")
    return "major" if h in ("motorway", "trunk", "primary", "secondary") else "tertiary" if h == "tertiary" else "minor"


def connector_rows(net, label):
    """One row per street piece of up to LIMIT m between two junction nodes; label(u, v) -> True, False or None (not judged)."""
    out = []
    for c in net.connectors(LIMIT):
        same = label(c["u"], c["v"])
        if same is not None:
            graded = any(b or t or la != "0" for la, b, t in (net.level(s) for s, _ in c["segs"]))
            out.append({"len": round(c["len"], 1), "evidence": O.evidence(net, c), "same": same, "graded": graded})
    return out


# ---------------------------------------------------------------- modes
def run_xodr(name, osm, xodr, stop):
    X = Xodr(xodr, stop)
    N, C = O.Net(osm, X.crs), O.Net(osm, X.crs, CYCLE)
    for net in (N, C):
        if any(X.shift):
            net.xy = {k: (x - X.shift[0], y - X.shift[1]) for k, (x, y) in net.xy.items()}
            for g in net.segs:
                g["xy"] = [(x - X.shift[0], y - X.shift[1]) for x, y in g["xy"]]
    C.segs = [g for g in C.segs if g["tags"]["highway"] == "cycleway" or g["tags"].get("bicycle") in ("designated", "yes")]
    J, S, SC, hulls = N.junction_nodes(), Snap(N), Snap(C), X.hulls()
    inside, per = defaultdict(set), defaultdict(list)
    for n in J:
        p = Point(N.xy[n])
        for j, h in hulls.items():
            if h.contains(p):
                inside[n].add(j)
                per[j].append(n)

    def label(u, v):
        return None if len(inside[u]) != 1 or len(inside[v]) != 1 else inside[u] == inside[v]
    out = {"name": name, "mode": "xodr", "reference_junctions": len(hulls),
           "osm_junction_nodes_per_reference_junction": dict(sorted(Counter(len(per[j]) for j in hulls).items())),
           "connectors": connector_rows(N, label), "approaches": []}

    def at(rid, s, d):
        """Centres of the driving lanes of one direction, and a point and heading in their middle."""
        x, y, h = X.pose(rid, s)
        dr = [c for ty, w, c in X.lanes(rid, s, d) if ty == "driving" and w >= MIN_LANE]
        c = sum(dr) / len(dr) if dr else 0.0
        return len(dr), x - c * math.sin(h), y + c * math.cos(h), math.degrees(h) + (0 if d > 0 else 180)

    def osm_lanes(x, y, h):
        m = S(x, y, h)
        if m is None:
            return None, "no match", None
        t = N.segs[m[0]]["tags"]
        tl = O.turn_lanes(t, m[1])
        return (*O.lanes(t, m[1]), None if tl is None else len(tl))
    for (rid, d, j), rel in X.approaches().items():
        n_end, x, y, h = at(rid, X.roads[rid]["len"] if d > 0 else 0.0, d)
        if not n_end:
            continue  # nobody enters the junction here
        m = S(x, y, h)
        row = {"junction": j, "stop_rel": None if rel is None else round(rel, 2), "matched": m is not None}
        out["approaches"].append(row)
        if m is None:
            continue
        seg, fwd, q = m
        row["class"] = cls(N.segs[seg]["tags"])
        f = S.ahead(seg, fwd, q, J)
        if f:
            dist, node, sig = f
            arms = [(O.angle(N.bearing(s, a), h, 180), N.segs[s]["tags"]) for s, a in N.at[node]]
            xn = [t for b, t in arms if b >= 30]
            row |= {"lane_end_setback": round(dist, 1), "osm_signal_to_node": None if sig is None else round(dist - sig, 1), "node_in_junction": node in per[j],
                    "nodes_in_junction": len(per[j]), "cross_angle": round(max(b for b, _ in arms)),
                    "cross_class": min((cls(t) for t in xn), key=("major", "tertiary", "minor").index, default=None)}
            if rel is not None:
                row["stop_setback"] = round(dist - rel, 1)
                if sig is not None:
                    row["osm_signal_to_stop"] = round(sig - rel, 1)
        back0, prof = 0.0 if rel is None else max(-rel, 0.0), []
        for b in np.arange(2.5, 201, 2.5):
            u = X.up(rid, d, back0 + b)
            p = u and at(*u)
            if not p or not p[0]:
                break
            prof.append((float(b), *p, u))
        if not prof:
            continue
        n0 = max(p[1] for p in prof if p[0] <= 10)
        row |= {"seen_upstream": prof[-1][0], "ref_lanes_at_line": n0, "ref_pocket_length": next((p[0] for p in prof if p[1] < n0 and p[0] > 10), None)}
        ap = [(p[0], osm_lanes(*p[2:5])[0]) for p in prof[::2]]
        n1 = next((a for _, a in ap if a is not None), None)
        row["osm_pocket_length"] = next((b for b, a in ap if a is not None and a < n1), None)
        row["lanes"], row["bike"] = {}, {}
        for b in UP:
            p = next((p for p in prof if p[0] >= b), None)
            if p:
                o = osm_lanes(*p[2:5])
                row["lanes"][str(b)] = {"ref": p[1], "osm": o[0], "rule": o[1], "turn": o[2]}
        for b in (5, 30, 60):
            p = next((p for p in prof if p[0] >= b), None)
            if p is None:
                continue
            kinds = [ty for ty, w, _ in X.lanes(*p[5]) if (ty == "biking" and w >= 0.8) or (ty == "driving" and w >= MIN_LANE)]
            pos = None
            if "biking" in kinds:
                pos = "between car lanes" if kinds.index("biking") < max((i for i, t in enumerate(kinds) if t == "driving"), default=-1) else "outside the car lanes"
            x, y, h = p[2:5]
            m, tag = S(x, y, h), None
            if m:
                t, side = N.segs[m[0]]["tags"], "right" if m[1] else "left"
                tag = t.get(f"cycleway:{side}") or t.get("cycleway:both") or t.get("cycleway")
            a = math.radians(h)
            row["bike"][str(b)] = {"ref": pos, "osm_tag": tag, "osm_separate_way": SC(x + 4 * math.sin(a), y - 4 * math.cos(a), h, 10, 25, both=True) is not None}
    return out


def groups(path):
    """Merged node sets of a curated network, its single junctions, and the nodes a person kept out of merges."""
    f = gzip.open(path) if str(path).endswith(".gz") else open(path, "rb")
    merged, single, apart = [], set(), []
    with f:
        for _, e in ET.iterparse(f):
            if e.tag == "join":
                merged.append(e.get("nodes").split())
            elif e.tag == "joinExclude":
                apart += e.get("nodes").split()
            elif e.tag == "junction" and e.get("type") not in ("internal", None):
                i = e.get("id")
                ids = re.findall(r"\d{5,}", i)
                if i.startswith("cluster") and "#" not in i and len(ids) >= 2:
                    merged.append(ids)
                elif i.isdigit():
                    single.add(i)
            if e.tag in ("edge", "junction", "connection", "tlLogic"):
                e.clear()
    return merged, single, apart


def special_lanes(path):
    """Bus-only and bicycle-only lanes of a SUMO net: do they reach a junction, or end before it?"""
    f = gzip.open(path) if str(path).endswith(".gz") else open(path, "rb")
    edges, arms = {}, defaultdict(set)
    with f:
        for _, e in ET.iterparse(f):
            if e.tag == "edge":
                if e.get("function") is None:
                    L = [set((ln.get("allow") or "").split()) for ln in sorted(e.findall("lane"), key=lambda x: int(x.get("index")))]
                    edges[e.get("id")] = (e.get("from"), e.get("to"), L, float(e.find("lane").get("length")))
                    arms[e.get("from")].add(e.get("to"))
                    arms[e.get("to")].add(e.get("from"))
                e.clear()
    out = {}
    for kind, ok in (("bus", lambda a: "bus" in a and not a & {"passenger", "private"}), ("bicycle", lambda a: a == {"bicycle"})):
        c, ends = Counter(), [x for x in edges.values() if any(map(ok, x[2])) and not all(map(ok, x[2]))]
        for u, v, L, _ in ends:
            nxt = [x for x in edges.values() if x[0] == v and x[1] != u]
            here = "at a junction" if len(arms[v]) >= 3 else "mid-block"
            c[("continues " if any(any(map(ok, x[2])) for x in nxt) else "ends ") + here] += 1
            k = max(i for i, a in enumerate(L) if ok(a))
            c["car lane on its right" if any(not ok(a) and a != {"pedestrian"} and a != {"bicycle"} for a in L[:k]) else "at the kerb side"] += 1
        out[kind] = {"edges": len(ends), **dict(c)}
    return out


def run_joins(name, osm, net, crs):
    N = O.Net(osm, crs)
    J = N.junction_nodes()
    merged, single, apart = groups(net)
    of = {n: k for k, g in enumerate(merged) for n in g}
    rows = []
    for g in merged:
        known = [n for n in g if n in N.xy]
        if len(known) < 2:
            continue
        P = [N.xy[n] for n in known]
        left, gap, tree = set(range(1, len(P))), 0.0, {0}
        while left:  # minimum spanning tree: its longest edge is the reach a chaining rule needs
            d, k = min((math.dist(P[i], P[k]), k) for i in tree for k in left)
            gap = max(gap, d)
            tree.add(k)
            left.discard(k)
        rows.append({"nodes": len(g), "known": len(known), "junction_nodes": sum(n in J for n in known),
                     "signal_nodes": sum(N.nodes[n][2].get("highway") == "traffic_signals" for n in known),
                     "width": round(max(math.dist(a, b) for a in P for b in P), 1), "longest_gap": round(gap, 1)})

    def label(u, v):
        if u in of and v in of:
            return of[u] == of[v]
        return False if (u in of or u in single) and (v in of or v in single) else None
    return {"name": name, "mode": "joins", "merged_groups": len(merged), "kept_apart_by_hand": len(apart), "groups": rows, "connectors": connector_rows(N, label),
            "special_lanes": {} if ".nod." in str(net) else special_lanes(net)}


# ---------------------------------------------------------------- report
def q(v, dec=0):
    v = [x for x in v if x is not None]
    return f"{len(v)}: " + " / ".join(f"{x:.{dec}f}" for x in np.percentile(v, [10, 25, 50, 75, 90])) if v else "-"


def table(head, rows):
    return "\n".join(["| " + " | ".join(map(str, head)) + " |", "|" + "---|" * len(head), *("| " + " | ".join(map(str, r)) + " |" for r in rows)]) + "\n"


def pct(k, n):
    return f"{100 * k / n:.0f} % ({k} of {n})" if n else "-"


def share(rows, key):
    return pct(sum(bool(key(r)) for r in rows), len(rows))


def report(docs):
    X, G = [d for d in docs if d["mode"] == "xodr"], [d for d in docs if d["mode"] == "joins"]
    out = ["# OSM against reference: deltas\n", "Quantiles are written `count: P10 / P25 / P50 / P75 / P90`. All values are empirical priors of these areas and dates, not constants.\n",
           "## 1. Street piece between two junction nodes: is it inside one junction?\n"]
    ev = ("crossing", "slip", "roundabout", "none")
    for title, ds in (("surveyed OpenDRIVE junctions", X), ("curated SUMO networks", [d for d in G if any(not c["same"] for c in d["connectors"])])):
        rows = [c for d in ds for c in d["connectors"] if not c["graded"]]
        if not rows:
            continue
        T, lo = [], 0
        for hi in BINS:
            b = [r for r in rows if lo < r["len"] <= hi]
            T.append([f"{lo} to {hi} m", share(b, lambda r: r["same"]), *(share([r for r in b if r["evidence"] == e], lambda r: r["same"]) for e in ev)])
            lo = hi
        out += [f"Share inside one junction, {title} ({', '.join(d['name'] for d in ds)}):\n", table(["length", "all", *ev], T),
                table(["map", "up to 15 m", "15 to 35 m", "35 to 80 m"], [[d["name"], *(share([c for c in d["connectors"] if a < c["len"] <= b], lambda r: r["same"]) for a, b in ((0, 15), (15, 35), (35, 80)))] for d in ds])]
    if G:
        out += ["## 2. Node groups merged in curated networks\n", table(["network", "groups", "nodes", "width m", "longest gap between neighbours m", "wider than 60 m", "members that are no street junction node"],
                [[d["name"], len(d["groups"]), q([g["nodes"] for g in d["groups"]]), q([g["width"] for g in d["groups"]]), q([g["longest_gap"] for g in d["groups"]]), sum(g["width"] > 60 for g in d["groups"]),
                  pct(sum(g["known"] - g["junction_nodes"] for g in d["groups"]), sum(g["known"] for g in d["groups"]))] for d in G])]
    sp = [(d["name"], k, v) for d in G for k, v in d.get("special_lanes", {}).items() if v["edges"]]
    if sp:
        col = ("ends at a junction", "ends mid-block", "continues at a junction", "continues mid-block", "at the kerb side", "car lane on its right")
        out += ["Bus-only and bicycle-only lanes of the curated networks, by edge:\n", table(["network", "lane", "edges", *col], [[n, k, v["edges"], *(v.get(c, 0) for c in col)] for n, k, v in sp])]
    if not X:
        return "\n".join(out)
    A = [dict(a, map=d["name"]) for d in X for a in d["approaches"] if a["matched"]]
    ok = [a for a in A if a.get("node_in_junction")]
    st = [a for a in ok if a.get("stop_setback") is not None]
    sel = [("all", lambda a: True), *((f"map {d['name']}", lambda a, n=d["name"]: a["map"] == n) for d in X),
           *((f"approach {c}", lambda a, c=c: a["class"] == c) for c in ("major", "tertiary", "minor")),
           *((f"crossing street {c}", lambda a, c=c: a["cross_class"] == c) for c in ("major", "tertiary", "minor")),
           ("one OSM node in the junction", lambda a: a["nodes_in_junction"] == 1), ("two or more OSM nodes", lambda a: a["nodes_in_junction"] >= 2),
           ("first node is a fork or merge (no arm at 60 deg or more)", lambda a: a["cross_angle"] < 60), ("first node is a crossing (arm at 60 deg or more)", lambda a: a["cross_angle"] >= 60),
           ("OSM signal node on the approach", lambda a: (a["osm_signal_to_node"] or 0) > 2), ("OSM signal on the junction node, or none", lambda a: (a["osm_signal_to_node"] or 0) <= 2)]
    out += ["## 3. Setback: metres from the surveyed line to the first OSM junction node\n",
            table(["approaches", "stop line", "end of the surveyed lane"], [[k, q([a["stop_setback"] for a in st if f(a)]), q([a["lane_end_setback"] for a in ok if f(a)])] for k, f in sel])]
    sg = [a["osm_signal_to_stop"] for a in st if a.get("osm_signal_to_stop") is not None and a["osm_signal_to_node"] > 2]
    out += [f"OSM signal node drawn before the junction node, against the surveyed stop line (+ = beyond the line): {q(sg, 1)} m; within 3 m {pct(sum(abs(x) <= 3 for x in sg), len(sg))}, within 5 m {pct(sum(abs(x) <= 5 for x in sg), len(sg))}.\n",
            "## 4. Lanes upstream of the line: OSM tags against the survey\n"]
    for title, f in (("approaches with a surveyed stop line", lambda a: a["stop_rel"] is not None), ("all approaches", lambda a: True)):
        T = []
        for b in UP:
            r = [a["lanes"][str(b)] for a in A if f(a) and str(b) in a.get("lanes", {})]
            k, t = [x for x in r if x["osm"] is not None], [x for x in r if x["turn"] is not None]
            T.append([f"{b} m", len(r), pct(len(k), len(r)), share(k, lambda x: x["osm"] == x["ref"]), share(k, lambda x: x["osm"] < x["ref"]), share(k, lambda x: x["osm"] > x["ref"]), pct(len(t), len(r)), share(t, lambda x: x["turn"] == x["ref"])])
        out += [f"{title}:\n", table(["upstream", "cases", "count decided by OSM tags", "same", "OSM fewer", "OSM more", "turn:lanes present", "turn:lanes entries = surveyed lanes"], T)]
    P = [a for a in A if a.get("seen_upstream", 0) >= 60]
    R = [a for a in P if a["ref_pocket_length"]]
    out += [f"Approaches seen for 60 m or more: {len(P)}. With a pocket (more lanes at the line than further up) in the survey: {pct(len(R), len(P))}; length {q([a['ref_pocket_length'] for a in R])} m. OSM has a lane drop too in {share(R, lambda a: a['osm_pocket_length'])} of them; OSM minus survey length {q([a['osm_pocket_length'] - a['ref_pocket_length'] for a in R if a['osm_pocket_length']])} m.\n",
            "## 5. Cycle lanes at the approach\n"]
    T = []
    for b in ("5", "30", "60"):
        r = [a["bike"][b] for a in A if b in a.get("bike", {})]
        for pos in ("between car lanes", "outside the car lanes", None):
            z = [x for x in r if x["ref"] == pos]
            T.append([f"{b} m", pos or "no cycle lane in the survey", len(z), share(z, lambda x: x["osm_tag"] and x["osm_tag"] not in O.NO | {"separate"}), share(z, lambda x: x["osm_tag"] == "separate"),
                      share(z, lambda x: x["osm_separate_way"]), share(z, lambda x: not x["osm_separate_way"] and x["osm_tag"] in O.NO | {None})])
    return "\n".join([*out, table(["upstream", "survey", "cases", "OSM: lane or track tag on the road", "OSM: tag says separate", "OSM: parallel cycle way drawn", "OSM: nothing"], T)])


def selftest():
    """A straight 100 m road into a junction, stop line 2 m before its end, OSM node 12 m beyond the end, a pocket of 40 m."""
    import tempfile

    def lane(i, ty, w):
        return f'<lane id="{i}" type="{ty}"><width sOffset="0" a="{w}" b="0" c="0" d="0"/></lane>'
    xo = f"""<OpenDRIVE><header><geoReference><![CDATA[EPSG:25832]]></geoReference></header>
    <road id="1" length="100" junction="-1"><link><successor elementType="junction" elementId="9"/></link>
    <planView><geometry s="0" x="500000" y="5900000" hdg="0" length="100"><line/></geometry></planView>
    <lanes><laneSection s="0"><right>{lane(-1, "driving", 3)}</right></laneSection>
    <laneSection s="60"><right>{lane(-1, "driving", 3)}{lane(-2, "biking", 1.5)}{lane(-3, "driving", 3)}</right></laneSection></lanes>
    <signals><signal s="98" t="0" type="294"/></signals></road>
    <road id="2" length="30" junction="9"><link><predecessor elementType="road" elementId="1" contactPoint="end"/></link>
    <planView><geometry s="0" x="500100" y="5900000" hdg="0" length="30"><arc curvature="0.02"/></geometry></planView>
    <lanes><laneSection s="0"><right>{lane(-1, "driving", 3)}</right></laneSection></lanes></road>
    <junction id="9"><connection id="0" incomingRoad="1" connectingRoad="2" contactPoint="start"/></junction></OpenDRIVE>"""
    tr = Transformer.from_crs(25832, 4326, always_xy=True)
    osm = ["<osm>"]
    for i, p in {1: (499900, 5900000), 2: (500112, 5900000), 3: (500112, 5900080), 4: (500112, 5899920)}.items():
        osm.append('<node id="%d" lon="%.9f" lat="%.9f"/>' % (i, *tr.transform(*p)))
    for w, (a, b) in {1: (1, 2), 2: (3, 2), 3: (2, 4)}.items():
        osm.append(f'<way id="{w}"><nd ref="{a}"/><nd ref="{b}"/><tag k="highway" v="secondary"/><tag k="lanes" v="2"/></way>')
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "a.xodr").write_text(xo)
        (Path(t) / "a.osm").write_text("".join(osm) + "</osm>")
        d, X = run_xodr("t", Path(t) / "a.osm", Path(t) / "a.xodr", STOP), Xodr(Path(t) / "a.xodr")
    (a,) = d["approaches"]
    assert abs(a["lane_end_setback"] - 12) < 0.2 and abs(a["stop_setback"] - 14) < 0.2, a
    assert abs(a["ref_pocket_length"] - 40) <= 2.5 and a["ref_lanes_at_line"] == 2, a
    assert a["lanes"]["5"] == {"ref": 2, "osm": 1, "rule": "even split", "turn": None} and a["lanes"]["60"]["ref"] == 1, a
    assert a["bike"]["5"]["ref"] == "between car lanes" and a["bike"]["60"]["ref"] is None, a
    x, y, h = X.pose("2", 30)  # arc against its closed form
    assert abs(x - (500100 + math.sin(0.6) / 0.02)) < 1e-4 and abs(y - (5900000 + (1 - math.cos(0.6)) / 0.02)) < 1e-4 and abs(h - 0.6) < 1e-9
    report([d])
    print("selftest ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=("xodr", "joins", "report", "selftest"))
    ap.add_argument("args", nargs="*")
    ap.add_argument("-o", "--out")
    ap.add_argument("--crs", default="EPSG:25832", help="metric CRS for joins mode")
    ap.add_argument("--stop", default=",".join(STOP), help="signal types that are stop lines, comma separated")
    a = ap.parse_args()
    if a.mode == "selftest":
        sys.exit(selftest())
    if not a.out:
        ap.error("-o is required")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    if a.mode == "report":
        Path(a.out).write_text(report([json.loads(Path(p).read_text(encoding="utf-8")) for p in a.args]), encoding="utf-8")
    else:
        res = run_xodr(*a.args, set(a.stop.split(","))) if a.mode == "xodr" else run_joins(*a.args, a.crs)
        Path(a.out).write_text(json.dumps(res), encoding="utf-8")
        print(a.args[0], {k: (len(v) if isinstance(v, list) else v) for k, v in res.items()})
