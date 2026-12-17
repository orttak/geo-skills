# Planning questions

Ask these before new spatial work starts. Find the facts yourself; put the decisions to the user. A question left open is written down as open.

| Topic | Question | Why it decides the work |
|---|---|---|
| Frame | Which CRS and vertical reference does the output carry? | every input is brought to it once, at the reader |
| Data model | Is the claim about a raster, a 2D layer, a 2.5D surface, a 3D solid, a semantic model or a graph? | it fixes the measure and the validator |
| Level of detail | Which LoD and which geometry role answers the question? | one object can carry several geometries |
| Authority | Which source decides which attribute, and as of which date? | conflicts are settled by attribute and date, never by averaging |
| Reference | What is the independent reference, and what exactly does it define? | two references with different definitions cannot be scored as one |
| Tolerance | Which tolerances apply, and where does each come from? | a tolerance without a source is a guess |
| Measure | How will "correct" be measured, in which model, with which denominator? | written before the run, so the result cannot choose it |
| Unit of work | One building, one corridor, one junction, one tile? | a slice that runs end to end, gates included |
| Out of scope | What is deliberately left out? | a scope stated late is rework |
| Protected data | Which inputs and frozen outputs are read-only? | work happens on copies |
| Done | Which gate, run on the written output, says it is done? | an export that finished is not a result |
