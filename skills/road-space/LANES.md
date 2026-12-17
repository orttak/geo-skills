# Lane, junction and connection rules

Each rule answers a root cause found on a real network. Distances are the values that held on one city's backbone; treat them as starting values.

## Reading evidence

| Rule | Root cause it answers |
|---|---|
| Evidence binds only the direction of travel it was read or seen for | a one-direction image observation applied to both directions harmed the other |
| Official strips within about 15 m of a junction node are not read; a count needs two agreeing mid-block cuts; a pocket needs two consecutive cuts outside the margin | overlapping strips in a junction area gave a second turn lane that does not exist |
| An official count that differs from the declared one by three or more is a contaminated cut (squares, parallel roads): images decide | readings of five to seven lanes on a two-lane street |
| On a one-way, take the contiguous strip run nearest the map line; on a two-way, the group to the traveller's right | divided roads share one official axis; map lines are offset |
| Edge-level lane counts are never the sole basis of a change | they omit pockets and can have no strips behind them |
| A count change needs one adequate observation of that direction on that piece: official mid-block strips, or reviewed imagery whose computed coverage reaches most of the piece, looking along the road, with lane types resolved | image-only counts from a model harmed more than they fixed (7 against 4); two model answers are not coverage |
| An observation that covers part of a piece is a question of where to split, never a change to the whole piece | a count from the approach was applied to the whole piece |
| A camera 20 to 45 m back counts the neighbouring stretch; an across view counts the crossing road | image-only changes that contradicted the adjacent piece |
| Bus-only lanes are counted apart from car lanes; a count increase where the source declares bus or cycle lanes needs semantic evidence | a bus lane entered as a car lane |

## Lanes

| Rule | Root cause it answers |
|---|---|
| Lane index is local order in one piece. Lane identity is a persistent id carried across count changes on the side the evidence states | one added lane re-pointed most lane references |
| The side on which a lane begins cannot be read from lane counts. Turn designations at the boundary decide it; where nothing does, keep the default as provisional and record the other alignment as an alternative | the widening side was wrong for lanes that begin in 32 of 72 cases |
| Declared turn designations with one entry per lane are processed before pockets; a later rule never silently erases an earlier designation | pockets erased designations |
| Where OSM draws the signal node before the junction node, read it as the stop line (88 % within 3 m on 139 surveyed lines); elsewhere the approach end is unknown, not at the node | converters cut approaches back by 7 m where surveyed lanes end at 17 m |
| Empty designation entries beyond the declared lane count are not car lanes | cycle lanes became car lanes |
| A pocket never reduces the lane count. Where its turn is not a movement at the end node, only the count is applied | 20 of 28 pockets had no matching movement at that node |
| A lane designation is attached to the node where the turn is made; at an earlier node of the same junction the lane goes straight | turn tags read at every short piece end although they describe the next junction |
| Surface, use and direction are separate: a parking bay and a parking lane are different objects; parking never silently takes or adds travel width | a width tag divided over travel and parking strips gave four lanes of 1.4 m |

## Junctions and movements

| Rule | Root cause it answers |
|---|---|
| A shared node is not a junction. Junction groups are candidates; one connecting street is right almost always, chaining them transitively is not | a 29-node chain 247 m long |
| A large group can still be one junction: check against the official signal installation before calling it an error | a 32-node group was one signal installation |
| What makes traffic flow is entry, merge and alternative links, not lane identity. Keep relation kinds apart: successor, entry, merge, lane change, crossing | the strict set alone left most teleports |
| The functional link set is for export. Composed through a multi-node junction it was right about half the time | 441 of 847 |
| Physically possible, legally permitted and accepted-per-mode movements are three sets. A car movement a sign forbids stays a physical connection with a per-mode permission; bicycles may still use it | a removed movement erased the physical connection |
| A sign restricts an approach by position before the node and azimuth along the approach. Several different movement signs on one approach are lane signs: take the union of what they allow | intersecting them removed every movement |
| A verified legal restriction is applied even when it strands a lane; the lane's function is then recorded as unresolved, never repaired by keeping the prohibited movement | the graph was treated as protected |
| The inside of a junction is drawn as one line per movement; map fragments inside it keep their identity with a status | 153 map fragments stood where 75 movements run |
| A connector drawn through streets outside the model fakes a connection | 11 of 13 overlaps and 54 planner routes |
| A geometric finding carries information only where the geometry was not derived from the relation it tests | a verifier found nothing on geometry generated from the graph |

## Foot and cycle

| Rule | Root cause it answers |
|---|---|
| Foot connection: ends within 1 m, or a path over measured walkable surface, or a mapped crossing an official object or a current image supports, or a side street of limited width | proximity bridging invented crossings over main carriageways |
| Cycle connection: the official cycle network continues, or ends meet, or a rideable surface lies ahead, or the car connection on shared lanes | cycle dead ends at every junction |
| An official cycle network brings its own nodes: take its topology as delivered | it was cut to fit map pieces, so its nodes no longer marked real branches |
| A sidewalk modelled as an offset lane and a separate footway that meets the road's node do not touch. Join them by shared node | no contact between offset and mapped footways |
| Station passages and underpasses carry level or indoor tags, not always a layer tag | wrong crossings at grade |
| Where a cycle facility ends and the carriageway admits bicycles, add a provisional transition to the carriageway | facility ends became dead ends |
| Reversal is applied once: where the builder already stores lane geometry in travel direction, do not flip "backward" lanes again | every backward cycle lane was reversed |

## Building the network

| Rule | Root cause it answers |
|---|---|
| A map's segmentation is not the physical segmentation: chain pieces into continuous roads before reasoning about lanes | 19 m pieces |
| Rebuild the whole network for each proposal when it takes milliseconds, and diff by identity; classify each change as in scope, propagated or distant | fixed-radius scopes hid distant effects |
| Generators need decided inputs: lane count, side, stations, widths, correspondence, movements and the junction mouth. They do not reconstruct | a generator was asked to discover structure |
| One validation issue can make a generator refuse every export: a 1 mm width mismatch at a section join was enough. Equalise at joins before export | all exports failed on one issue |
| Self-loop roads break a simulator import. Restrict them in the export, keep them in the model | dropping them from the model lost surveyed samples |
| Junction mouths come from where the surveyed carriageway opens at the kerb returns | mouths from block overlap made most connectors undrawable |
