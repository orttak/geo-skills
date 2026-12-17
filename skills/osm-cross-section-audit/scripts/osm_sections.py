"""Are the lane and width tags of OSM streets consistent with each other, and with surveyed polygons? Reads OSM, writes a local copy.

  python osm_sections.py <osm.xml[.gz]> --crs EPSG:25832 -o out/ [--carriageway SRC] [--buildings SRC] [--parcels SRC]
  python osm_sections.py selftest

SRC is path[::layer[::where]], any vector file geopandas reads, e.g. surfaces.gpkg::areas::"use IN ('carriageway')".
out/sections.json   findings by code, measured widths per piece
out/repaired.osm    the input plus `lanes` on short untagged pieces between two pieces that agree (the only automatic repair)

Codes: S1 no lanes tag on a main street. S2 odd total, direction split unknown. S3 total and directions contradict.
S4 turn:lanes entries differ from the lane count. S5 turn:lanes reach further back than a turn pocket. S6 a short piece
disagrees with both neighbours. S7 width tag impossible for the count. S8 surveyed width contradicts the count.
S9 the implied carriageway runs into a building or off the road parcels. S10 the line lies beside its carriageway.
S11 two opposite lines in one undivided carriageway.
"""
import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "osm-junction-consolidation" / "scripts"))
import osmnet as O  # noqa: E402
from osm_junctions import write_osm  # noqa: E402

MAIN = {c + s for c in ("motorway", "trunk", "primary", "secondary", "tertiary") for s in ("", "_link")}
LANE = (2.5, 3.25, 3.75)   # m narrowest, usual, widest motor lane: a prior, take the national design guide where it is known
CYCLE, PARK = 1.5, 2.0     # m strip widths taken off a kerb-to-kerb width
POCKET = 70.0              # m; nine of ten surveyed turn pockets were shorter
SHORT = 30.0               # m; piece length in which a lone lane count is suspect
CLEAR = 20.0               # m from a junction node in which no width is read
STEP = 10.0                # m between cuts


def extras(t):
    """Strips on the carriageway beside the motor lanes: (cycle lanes, parking lanes)."""
    cyc = sum(t.get(f"cycleway:{s}", t.get("cycleway:both", t.get("cycleway") if s == "right" or not O.oneway(t) else None)) == "lane" for s in ("left", "right"))
    park = sum(t.get(f"parking:{s}", t.get("parking:both")) in ("lane", "on_kerb", "half_on_kerb") for s in ("left", "right"))
    return cyc, park


def total(t):
    """Motor lanes over both directions, None when a direction is undecided. A shared single lane counts once."""
    a, b = O.lanes(t, True), O.lanes(t, False)
    if a[0] is None or b[0] is None:
        return O._int(t.get("lanes"))
    return 1 if a[1] == "one shared lane" else a[0] + b[0]


def tags_only(net):
    F, fill = [], {}
    add = lambda code, g, **k: F.append({"code": code, "way": g["way"], "highway": g["tags"]["highway"], **k})  # noqa: E731
    seen = set()
    for i, g in enumerate(net.segs):
        t, w = g["tags"], g["way"]
        if w not in seen:
            seen.add(w)
            length = sum(math.dist(net.xy[a], net.xy[b]) for a, b in zip(net.ways[w][0], net.ways[w][0][1:]))
            L, f, b = (O._int(t.get(k)) for k in ("lanes", "lanes:forward", "lanes:backward"))
            if t["highway"] in MAIN and "lanes" not in t and f is None and b is None:
                add("S1", g, length_m=round(length))
            if None not in (L, f, b) and L != f + b + (O._int(t.get("lanes:both_ways")) or 0):
                add("S3", g, lanes=L, forward=f, backward=b)
            elif O.lanes(t, True)[1].startswith("odd"):
                add("S2", g, lanes=L)
            for fw in (True, False):
                tl, (n, rule) = O.turn_lanes(t, fw), O.lanes(t, fw)
                if tl is None:
                    continue
                side = "forward" if fw else "backward"
                if n is not None and len(tl) != n:
                    bl = (t.get(f"bicycle:lanes:{side}") or (t.get("bicycle:lanes") if O.oneway(t) else None) or "").split("|")
                    cyc = sum(x == "designated" for x in bl) or extras(t)[0]
                    add("S4", g, side=side, lanes=n, entries=len(tl), explained_by="cycle lane entries" if len(tl) - n == cyc and cyc else None)
                if length > POCKET:
                    add("S5", g, side=side, length_m=round(length), entries=len(tl))
            try:
                wd = float(t["width"].replace(" m", ""))
            except (KeyError, ValueError):
                wd = None
            n = total(t)
            if wd and n:
                c, p = extras(t)
                each = (wd - c * CYCLE - p * PARK) / n
                if not LANE[0] - 0.25 <= each <= 5.5:
                    add("S7", g, width=wd, lanes=n, left_per_lane=round(each, 1), cycle_lanes=c, parking_lanes=p)
        if g["len"] <= SHORT:
            side = []
            for node, leaves_a in ((g["a"], True), (g["b"], False)):
                best = [s for s, a in net.at[node] if s != i and O.angle(net.bearing(s, a), net.bearing(i, leaves_a)) >= 150 and net.segs[s]["tags"]["highway"] == t["highway"] and O.oneway(net.segs[s]["tags"]) == O.oneway(t)]
                side.append(net.segs[best[0]]["tags"].get("lanes") if len(best) == 1 else None)
            if side[0] and side[0] == side[1] != t.get("lanes"):
                free = "lanes" not in t and not any(k.startswith(("lanes:", "turn:lanes")) for k in t)
                whole = len(net.at[g["a"]]) and g["refs"] == net.ways[w][0]
                add("S6", g, lanes=t.get("lanes"), neighbours=side[0], length_m=round(g["len"], 1), repaired=bool(free and whole), pocket="turn:lanes" in " ".join(t))
                if free and whole:
                    fill[w] = [(g["refs"], {"lanes": side[0], "geotwin:source": "osm-cross-section-audit S6"})]
    return F, fill


def load(src, crs, box):
    import geopandas as gpd
    path, layer, where = [*src.split("::"), None, None][:3]
    # shortcut: the box filter is applied in the file's own CRS, so a file in another CRS is read whole; reproject big files first
    info = gpd.read_file(path, layer=layer, rows=1)
    if info.crs is None:
        raise ValueError(f'{src}: missing source CRS. Identify the source CRS before measuring this layer.')
    same = info.crs == crs
    d = gpd.read_file(path, layer=layer, where=where, **({"bbox": box} if same else {}))
    d = d.to_crs(crs)
    out = [p for g in d.geometry if g is not None for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.geom_type == "Polygon"]
    if not out:
        raise SystemExit(f"{src}: no polygon in the area. Check layer, filter and CRS: an empty source would pass every check unseen.")
    return out


def surveyed(net, crs, carriageway, buildings, parcels):
    """Cuts across every mid-block piece, against the polygons that were given."""
    import numpy as np
    from shapely import STRtree, make_valid, union_all
    from shapely.geometry import LineString, Point
    J, F, W = net.junction_nodes(), [], []
    xs, ys = zip(*(p for g in net.segs for p in g["xy"]))
    box = (min(xs) - 30, min(ys) - 30, max(xs) + 30, max(ys) + 30)
    P = {k: [make_valid(p) for p in load(s, crs, box)] if s else None for k, s in (("road", carriageway), ("building", buildings), ("parcel", parcels))}
    T = {k: STRtree(v) for k, v in P.items() if v}
    near = lambda k, g: [P[k][i] for i in T[k].query(g, predicate="intersects")] if k in T else []  # noqa: E731
    lines = [LineString(g["xy"]) for g in net.segs]
    LT = STRtree(lines)
    for i, g in enumerate(net.segs):
        t, ln = g["tags"], lines[i]
        if any(net.level(i)[1:]) or net.level(i)[0] != "0":
            continue                                       # bridge, tunnel, other level: flat polygons say nothing
        a, b = (CLEAR if n in J else 2.0 for n in (g["a"], g["b"]))
        if ln.length - a - b < STEP:
            continue
        n, (cyc, park) = total(t), extras(t)
        rows = []
        for s in np.arange(a, ln.length - b, STEP):
            p, q = ln.interpolate(s), ln.interpolate(s + 0.5)
            dx, dy = (q.x - p.x) / 0.5, (q.y - p.y) / 0.5
            cut = LineString([(p.x - 20 * dy, p.y + 20 * dx), (p.x + 20 * dy, p.y - 20 * dx)])
            if "road" in T:
                u = union_all([x.buffer(0.05) for x in near("road", cut)]).intersection(cut) if near("road", cut) else None
                parts = [x for x in getattr(u, "geoms", [u]) if x is not None and x.length > 1]
                if parts:
                    c = min(parts, key=lambda x: x.distance(p))
                    other = [int(k) for k in LT.query(c, predicate="intersects") if k != i and O.oneway(net.segs[k]["tags"]) and O.oneway(t) and net.segs[k]["way"] != g["way"]
                             and O.angle(net.bearing(int(k), O.oneway(net.segs[k]["tags"]) == 1), net.bearing(i, O.oneway(t) == 1)) >= 150]
                    rows.append((c.length - 0.1, c.distance(p), bool(other)))
                else:
                    rows.append((None, None, False))
        ok = [r for r in rows if r[0] is not None]
        if "road" in T:
            if len(ok) >= max(2, len(rows) / 2):
                w, off = float(np.median([r[0] for r in ok])), float(np.median([r[1] for r in ok]))
                spread = float(np.percentile([r[0] for r in ok], 75) - np.percentile([r[0] for r in ok], 25))
                W.append({"way": g["way"], "from": g["a"], "to": g["b"], "width_m": round(w, 1), "spread_m": round(spread, 1), "cuts": len(ok), "lanes_tag": n})
                if off > 1.0:
                    F.append({"code": "S10", "way": g["way"], "highway": t["highway"], "offset_m": round(off, 1)})
                if sum(r[2] for r in ok) > len(ok) / 2:
                    F.append({"code": "S11", "way": g["way"], "highway": t["highway"], "width_m": round(w, 1)})
                elif n and spread <= 1.5:
                    lo, hi = n * LANE[0], n * LANE[2] + cyc * 2.0 + park * 2.5 + 0.5
                    if w < lo or w > hi + LANE[0]:
                        F.append({"code": "S8", "way": g["way"], "highway": t["highway"], "width_m": round(w, 1), "lanes": n, "cycle_lanes": cyc, "parking_lanes": park,
                                  "says": "too narrow for the count" if w < lo else "room for at least one more lane or an untagged strip"})
            elif rows:
                F.append({"code": "S10", "way": g["way"], "highway": t["highway"], "offset_m": None, "note": "no surveyed carriageway at most cuts"})
        half = (ok and float(np.median([r[0] for r in ok])) or (n or 2) * LANE[1] + cyc * CYCLE + park * PARK) / 2
        mid = LineString([ln.interpolate(s) for s in np.linspace(a, ln.length - b, max(int(ln.length / 5), 2))])
        rib = mid.buffer((n or 2) * LANE[1] / 2 if not ok else half, cap_style="flat")
        hit = union_all(near("building", rib)).intersection(rib).area if near("building", rib) else 0.0
        out = rib.difference(union_all(near("parcel", rib))).area / rib.area if "parcel" in T else 0.0
        if hit > 1 or out > 0.05:
            F.append({"code": "S9", "way": g["way"], "highway": t["highway"], "building_m2": round(hit, 1), "outside_parcels_share": round(out, 2), "width_from": "survey" if ok else "tags"})
    return F, W


def run(osm, crs, outdir, carriageway=None, buildings=None, parcels=None):
    net = O.Net(osm, crs)
    F, fill = tags_only(net)
    W = []
    if carriageway or buildings or parcels:
        F2, W = surveyed(net, crs, carriageway, buildings, parcels)
        F += F2
    D = Path(outdir)
    D.mkdir(parents=True, exist_ok=True)
    ways, by = {g["way"] for g in net.segs}, defaultdict(set)
    for f in F:
        by[f["code"]].add(f["way"])
    main = {w for w in ways if net.ways[w][1]["highway"] in MAIN}
    turn = {w for w in ways if any(k.startswith("turn:lanes") for k in net.ways[w][1])}
    counts = {"street_ways": len(ways), "main_street_ways": len(main), "ways_with_turn_lanes": len(turn), "ways_with_width": sum("width" in net.ways[w][1] for w in ways), "measured_pieces": len(W),
              **{k: len(v) for k, v in sorted(by.items())}, "S4_explained_by_cycle_lanes": len({f["way"] for f in F if f["code"] == "S4" and f["explained_by"]}), "repaired_S6": len(fill)}
    (D / "sections.json").write_text(json.dumps({"counts": counts, "findings": F, "widths": W}, indent=1), encoding="utf-8")
    write_osm(osm, D / "repaired.osm", net, fill)
    back = O.Net(D / "repaired.osm", crs)
    assert back.nodes.keys() == net.nodes.keys() and back.ways.keys() == net.ways.keys() and back.rels == net.rels, "the copy differs from the input in more than tags"
    return counts, F, W


def selftest():
    import tempfile
    from pyproj import Transformer
    from shapely.geometry import box, mapping
    tr = Transformer.from_crs(25832, 4326, always_xy=True)
    X = {1: 0, 2: 100, 3: 115, 4: 250, 5: 400}
    pr = {"highway": "primary", "oneway": "yes"}
    W = {1: ((1, 2), {**pr, "lanes": "2"}), 2: ((2, 3), pr), 3: ((3, 4), {**pr, "lanes": "2", "turn:lanes": "left|through|right", "cycleway:right": "lane"}), 4: ((4, 5), {**pr, "lanes": "2", "width": "4"}),
         5: ((6, 7), {"highway": "residential", "lanes": "3"})}
    P = {**{i: (x, 0) for i, x in X.items()}, 6: (0, 200), 7: (90, 200)}
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "a.osm").write_text("<osm>" + "".join('<node id="%d" lon="%.9f" lat="%.9f"/>' % (i, *tr.transform(x, y)) for i, (x, y) in P.items()) + "".join(
            f'<way id="{w}">' + "".join(f'<nd ref="{n}"/>' for n in ns) + "".join(f'<tag k="{k}" v="{v}"/>' for k, v in tg.items()) + "</way>" for w, (ns, tg) in W.items()) + "</osm>")

        def gj(name, polys):
            (t / name).write_text(json.dumps({"type": "FeatureCollection", "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:EPSG::25832"}}, "features": [{"type": "Feature", "properties": {}, "geometry": mapping(p)} for p in polys]}))
            return str(t / name)
        c, F, Wd = run(t / "a.osm", "EPSG:25832", t / "o", gj("road.geojson", [box(0, -5.5, 250, 5.5), box(250, -2, 400, 2)]), gj("b.geojson", [box(300, 1, 310, 9)]), gj("p.geojson", [box(-10, -20, 420, 20), box(-10, 190, 100, 210)]))
        import geopandas as gpd
        unknown = t / "unknown.shp"
        gpd.GeoDataFrame(geometry=[box(0, 0, 10, 10)]).to_file(unknown)
        try:
            load(str(unknown), "EPSG:25832", (0, 0, 20, 20))
        except ValueError as exc:
            assert "missing source CRS" in str(exc)
        else:
            raise AssertionError("unknown CRS was accepted for measurement")
        rep = O.read(t / "o/repaired.osm")[1]
    codes = {(f["code"], f["way"]) for f in F}
    assert {("S1", "2"), ("S6", "2"), ("S4", "3"), ("S5", "3"), ("S7", "4"), ("S8", "4"), ("S8", "1"), ("S9", "4"), ("S2", "5")} <= codes, codes
    assert next(f for f in F if f["code"] == "S4")["explained_by"] == "cycle lane entries"
    assert rep["2"][1]["lanes"] == "2" and "lanes" not in pr and c["repaired_S6"] == 1
    assert next(w for w in Wd if w["way"] == "1")["width_m"] == 11.0
    print("selftest ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("osm")
    ap.add_argument("--crs", help="metric CRS of the area, e.g. EPSG:25832")
    ap.add_argument("-o", "--out", default="out")
    for k in ("carriageway", "buildings", "parcels"):
        ap.add_argument(f"--{k}")
    a = ap.parse_args()
    if a.osm == "selftest":
        sys.exit(selftest())
    if not a.crs:
        ap.error("--crs is required")
    print(json.dumps(run(a.osm, a.crs, a.out, a.carriageway, a.buildings, a.parcels)[0], indent=1))
