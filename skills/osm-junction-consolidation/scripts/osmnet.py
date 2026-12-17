"""OSM XML -> metric street graph. Shared by the four OSM skills; standard library plus numpy and pyproj.

Nothing here repairs or guesses: every derived value carries the rule that produced it.
"""
import gzip
import math
import xml.etree.ElementTree as ET
from collections import defaultdict

from pyproj import Transformer

ROADS = ("motorway", "trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "living_street", "road")
STREETS = {c for r in ROADS for c in (r, r + "_link")}
CARS = STREETS | {"service"}
NO = {"no", "none"}


def read(path):
    """nodes {id: (lon, lat, tags)}, ways {id: (refs, tags)}, relations {id: (members, tags)}. .osm or .osm.gz."""
    nodes, ways, rels = {}, {}, {}
    f = gzip.open(path) if str(path).endswith(".gz") else open(path, "rb")
    with f:
        root = None
        for ev, e in ET.iterparse(f, events=("start", "end")):
            if root is None:
                root = e
            if ev == "start" or e.tag not in ("node", "way", "relation"):
                continue
            tags = {t.get("k"): t.get("v") for t in e.findall("tag")}
            if e.tag == "node":
                nodes[e.get("id")] = (float(e.get("lon")), float(e.get("lat")), tags)
            elif e.tag == "way":
                ways[e.get("id")] = ([n.get("ref") for n in e.findall("nd")], tags)
            else:
                rels[e.get("id")] = ([(m.get("type"), m.get("ref"), m.get("role")) for m in e.findall("member")], tags)
            root.clear()
    for way, (refs, _) in ways.items():
        missing = [ref for ref in refs if ref not in nodes]
        if missing:
            raise ValueError(f'Incomplete extract: way {way} references missing nodes {missing}. Obtain complete ways before analysis.')
    return nodes, ways, rels


def oneway(tags):
    """1 along the way, -1 against it, 0 both directions."""
    v = tags.get("oneway")
    if v in ("yes", "true", "1"):
        return 1
    if v in ("-1", "reverse"):
        return -1
    if v is None and (tags.get("junction") in ("roundabout", "circular") or tags.get("highway") in ("motorway", "motorway_link")):
        return 1
    return 0


def _int(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def lanes(tags, forward=True):
    """(count, rule) of motor-traffic lanes in one direction; count None when the tags do not decide it.

    `lanes` excludes cycle lanes and includes bus lanes (OSM wiki, Key:lanes); consumers may read it as a minimum.
    """
    ow, side, other = oneway(tags), "forward" if forward else "backward", "backward" if forward else "forward"
    if ow and (ow == 1) != forward:
        return 0, "oneway"
    total, own, opp = _int(tags.get("lanes")), _int(tags.get(f"lanes:{side}")), _int(tags.get(f"lanes:{other}"))
    if own is not None:
        return own, f"lanes:{side}"
    if total is None:
        return None, "no lanes tag"
    if ow:
        return total, "lanes on a one-way"
    both = _int(tags.get("lanes:both_ways")) or 0
    if opp is not None:
        return max(total - opp - both, 0), f"lanes minus lanes:{other}"
    if total == 1:
        return 1, "one shared lane"
    if (total - both) % 2 == 0:
        return (total - both) // 2, "even split"
    return None, "odd total, no direction split"


def turn_lanes(tags, forward=True):
    v = tags.get("turn:lanes:forward" if forward else "turn:lanes:backward")
    if v is None and oneway(tags) == (1 if forward else -1):
        v = tags.get("turn:lanes")
    return None if v is None else v.split("|")


class Net:
    """Ways cut at shared nodes. segs: dicts a, b (node ids), way, tags, xy, len, refs. at: node -> [(seg index, leaves at a)]."""

    def __init__(self, path, crs, classes=STREETS):
        self.nodes, self.ways, self.rels = read(path)
        tr = Transformer.from_crs(4326, crs, always_xy=True)
        ids = list(self.nodes)
        xs, ys = tr.transform([self.nodes[i][0] for i in ids], [self.nodes[i][1] for i in ids])
        self.xy = dict(zip(ids, zip(xs, ys)))
        self.classes = classes
        kept = {w: v for w, v in self.ways.items() if v[1].get("highway") in classes and len(v[0]) > 1 and v[1].get("area") != "yes"}
        use = defaultdict(int)
        for refs, _ in kept.values():
            for k, r in enumerate(refs):
                use[r] += 1 + (k in (0, len(refs) - 1))
        self.segs, self.at = [], defaultdict(list)
        for w, (refs, tags) in kept.items():
            cut = [k for k, r in enumerate(refs) if k in (0, len(refs) - 1) or use[r] > 1]
            for i, j in zip(cut, cut[1:]):
                pts = [self.xy[r] for r in refs[i:j + 1]]
                n = len(self.segs)
                self.segs.append({"a": refs[i], "b": refs[j], "way": w, "tags": tags, "xy": pts, "refs": refs[i:j + 1],
                                  "len": sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))})
                self.at[refs[i]].append((n, True))
                self.at[refs[j]].append((n, False))

    def junction_nodes(self):
        """Nodes where three or more street ends meet. Not a junction: a candidate member of one."""
        return {n for n, e in self.at.items() if len(e) >= 3}

    def bearing(self, seg, from_a, reach=15.0):
        """Direction (deg, counter-clockwise from east) in which a segment leaves one of its ends, over the first metres."""
        p = self.segs[seg]["xy"] if from_a else self.segs[seg]["xy"][::-1]
        q = next((x for x in p if math.dist(p[0], x) >= reach), p[-1])
        return math.degrees(math.atan2(q[1] - p[0][1], q[0] - p[0][0])) % 360

    def level(self, seg):
        t = self.segs[seg]["tags"]
        return t.get("layer", "0"), t.get("bridge", "no") != "no", t.get("tunnel", "no") != "no"

    def connectors(self, limit):
        """Street chains between two junction nodes, no longer than `limit` m, passing only two-arm nodes.
        Each: u, v, len, segs [(segment index, travelled a to b)]."""
        J, out = self.junction_nodes(), {}
        for u in J:
            for first in self.at[u]:
                (s, ab), L, chain, seen = first, 0.0, [], {u}
                while True:
                    g = self.segs[s]
                    L += g["len"]
                    chain.append((s, ab))
                    v = g["b"] if ab else g["a"]
                    if L > limit or v in seen:
                        v = None
                        break
                    if v in J:
                        break
                    seen.add(v)
                    nxt = [e for e in self.at[v] if e[0] != s]
                    if len(nxt) != 1:
                        v = None
                        break
                    s, ab = nxt[0]
                if v is not None and v != u:
                    out.setdefault(frozenset(x for x, _ in chain), {"u": u, "v": v, "len": L, "segs": chain})
        return list(out.values())


def angle(a, b, mod=360):
    d = abs(a - b) % mod
    return min(d, mod - d)


def evidence(net, c):
    """Why a connector would be internal to one junction. Structure only, no distance: the caller applies the distance.

    roundabout  a piece is tagged junction=roundabout or circular
    tagged      a piece is tagged junction=intersection
    crossing    at both ends a street runs straight through across the connector, and the two are parallel (dual carriageway)
    slip        a *_link or a one-way piece that closes a triangle with a third node (channelised turn, traffic island)
    """
    tags = [net.segs[s]["tags"] for s, _ in c["segs"]]
    if any(t.get("junction") in ("roundabout", "circular") for t in tags):
        return "roundabout"
    if any(t.get("junction") == "intersection" for t in tags):
        return "tagged"

    def through(node, seg, from_a):
        own, oth = net.bearing(seg, from_a), [net.bearing(s, a) for s, a in net.at[node] if s != seg]
        return [x % 180 for i, x in enumerate(oth) for y in oth[i + 1:] if angle(x, y) >= 150 and angle(x, own, 180) >= 30]
    (s0, d0), (s1, d1) = c["segs"][0], c["segs"][-1]
    if any(angle(x, y, 180) <= 25 for x in through(c["u"], s0, d0) for y in through(c["v"], s1, not d1)):
        return "crossing"
    near = lambda n: {e: s for s, a in net.at[n] for e in [net.segs[s]["b"] if a else net.segs[s]["a"]] if net.segs[s]["len"] <= 60}  # noqa: E731
    nu, nv = near(c["u"]), near(c["v"])
    for w in set(nu) & set(nv) - {c["u"], c["v"]}:
        tri = [net.segs[nu[w]]["tags"], net.segs[nv[w]]["tags"], *tags]
        if any(oneway(t) or t["highway"].endswith("_link") for t in tri):
            return "slip"
    return "none"
