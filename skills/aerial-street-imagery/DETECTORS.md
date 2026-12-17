# Detectors, segmenters and vision-language models

Last verified: 2026-12-15. What was measured here, on aerial obliques, 20 cm orthophotos and street images. Review when a model below is replaced. Weights can carry a licence different from the code: check both.

## Division of work

| Component | Does | Never |
|---|---|---|
| Detector, segmenter | localises pixels: boxes and masks | names legal use; produces metres |
| Metric tool (raster and geometry library with the camera model) | turns masks and boxes into metres, with uncertainty | calls a model |
| Vision-language model | describes configuration: counts per row, order, which side, what covers the view | gives coordinates or sizes; decides; confirms a single object |
| Agent | chooses tools, compares, looks at every image a change depends on, keeps conflicts open | writes a coordinate; settles a contradiction silently |

## Detection and segmentation, measured

| Model | Task | Result | Notes |
|---|---|---|---|
| Grounding DINO base, prompt "window", native crops | windows on facades | held-out precision 0.84, recall 0.93; with two or more photos 0.88 and 0.92 | threshold 0.26 taken from the development set; on rectified input recall fell to 0.34 |
| Grounding DINO base, prompt "car." | vehicles on orthophotos | good in sun | misses dark cars in building shadow: 0 of about 9 in one row |
| OWLv2 | windows | weak, top score 0.26 | not used |
| YOLO-World | windows on aerial images | about zero | not used |
| SAM 2.1, point prompt on the road axis | road surface | returns the **visible free surface** between parked cars, not kerb to kerb; leaks into paved areas of similar tone; can be stable and wrong on a marking strip | accept only inside a known envelope; a width under 2.55 m is not a carriageway |
| SAM 2.1, box prompts from a detector | vehicle masks | works | combine with the free surface; the outer edge is then inferred, not seen |
| Real-ESRGAN 2x before detection | super-resolution | recall 0.89 to 0.23 | do not upsample |
| A model trained on lidar-intensity or another sensor's rasters | kerbs on RGB orthophotos | 0 found | check what the training input was before trying |

One box over two neighbouring windows is common on coarse images: split or drop such boxes before sizes are taken. A door detection without its own benchmark is a proposal only.

## What a vision-language model may be asked

| Ask | Do not ask |
|---|---|
| how many openings per storey; how many storeys | where a window is, in pixels or metres |
| which side has parking; what stands between kerb and wall | how wide a lane is |
| is this facade behind trees; is the target in view | is this one box a window (small models answered yes to everything, or no to everything) |
| where does the camera stand: carriageway, cycle path, sidewalk | lane counts and arrows at distance (wrong more often than right) |
| rank candidate images for a target | the legal meaning of a sign from its look |

Measured: models of 7 to 9 billion parameters could not ground single windows on coarse obliques and invented grids and dormers; they were reliable for the storey count. A 35 billion parameter model counted car lanes differently from a careful reviewer in 9 of 18 image-piece pairs. Agreement of two models is not ground truth.

## Contract for a vision-language call

- One image, one named target, one question. An "across the road" view counts the crossing road.
- One ordered list of elements as the answer. Derive every summary (sides, counts, parking location) in code from that list: a model asked for both contradicted itself in 26 of 29 answers, and in 4 of 29 once the summary fields were removed.
- A flat schema with short string fields. Nested arrays of enumerations collapsed into whitespace under strict schema output; long free-text fields were cut off at the token limit and left invalid JSON.
- Temperature 0, fixed seed. Side readings changed between samples at temperature 0.3.
- No example phrases in the prompt: they came back verbatim.
- The model's own confidence is not stored as evidence.
- The plain image, without the model geometry or the existing inventory drawn on it.
- Record model, runtime, date, prompt and schema version with every answer.

## Before training anything

Under about 50 objects, mark them by hand. Where official footprints or surveyed surfaces exist, use them and detect only what changed. A split between training and test images is by area or scene, never by random crop: neighbouring crops are near duplicates.
