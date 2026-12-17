---
name: aerial-street-imagery
description: Turn photographs into measured evidence about a known object. Use when an orthophoto, oblique aerial image, street-level image or texture is used to find, count, place or check windows, doors, lanes, markings, kerbs or surfaces; when choosing a detector, segmenter or vision-language model; or when an image has to be tied to a building, facade or road.
---

Image reasoning **proposes**; geometry is **measured** by tools. A model that looks at pixels may say what is there. Where it is, in metres, comes from a camera model and a measuring tool. A language model never supplies a coordinate, a size, or a yes or no on a single object.

## 1. Tie the image to the object through a camera model

An image is a candidate for an object only through a camera: calibrated matrix, solved pose, UV mapping of a texture, or a georeferenced raster. Nearness of the published camera position proves nothing: street-image positions were off by 10 to 14 m, enough to show the neighbouring building, and most "on the carriageway" cameras stood on a sidewalk.

Confirm identity by projecting known geometry (model edges, footprint, kerb lines) into the image and seeing it land. Where the pose is poor, solve it again from control points measured in a trusted view; keep some points out of the solution and report where they land.

Done when each image has a camera model named and a projection check with a residual, or is set aside as unregistered. An unregistered image carries no metric claim.

## 2. Decide what the image can show

**Usable** means geometrically visible and photographically readable. Compute visibility (in frame, facing the camera, not hidden by the model and its neighbours), then look at the image: trees, vehicles, shadow, blur and compression make a visible surface unreadable. Ray casting called a facade fully visible that trees hid in every view.

State the **effective** resolution at the object, measured, against what the question needs: an object needs 3 to 5 pixels across its smallest side to be found and 10 or more for an outline. Upsampling and super-resolution add no detail and lowered detector recall. A nadir image shows roofs and ground, never facades.

Done when each image-object pair is marked usable, partly usable with the usable extent, or unusable with the reason.

## 3. Register with a bounded search

Fine alignment between image and model is searched inside a bound smaller than half the repeat distance of the pattern: a wider search locks onto the next window bay, the next storey or the JPEG block grid and reports a confident wrong shift. Report the residual and the width of the score plateau as uncertainty. Never widen the search to obtain a registration.

Read [REGISTRATION.md](REGISTRATION.md) for the statuses and the measured bounds.

## 4. Detect on native pixels, with a detector that was scored

Run detectors on the original image crop; rectified and resampled inputs cut recall. Take the threshold from a development set and score on a held-out labelled sample that was not used for tuning. Filter detections to the target surface: on a hidden wall a detector finds real objects that belong to the surface behind it.

Read [DETECTORS.md](DETECTORS.md) for what was measured, and for what a vision-language model may be asked.

## 5. Measure in the object's frame

Map boxes and masks into the object frame (facade plane, corridor strip) with the camera model. A box is a proposal: detector and model boxes include frames and sills, so centres are reliable and sizes are not. Take an edge as measured when two independent sources place it within a stated distance; otherwise it is estimated, with its interval, or unresolved.

## 6. Fuse per physical surface, keep absence honest

- The unit is the physical surface; images stay separate. Two boxes of one image never merge; agreement needs two independent **channels** (different flight strip, different sensor, or the source's own texture).
- Two answers from the same model on the same image family are one source.
- An observation binds only what it showed: that side, that extent, that direction of travel.
- Not seen is not absent. An occluded region, an empty mask, a "cannot tell" and a missing image are never negative evidence. Existing objects are not removed for being unseen.
- Repetition tells you where to look. It never creates an object.

Done when every candidate is matched, observed-only, modelled-only, occluded, unregistered or conflicting, and each status names its images.

## 7. Record provenance

Every observation names its image id, capture date, camera model, method, tool or model with version, prompt, and reading error. An image counts as analysed only when a model opened its pixels and a record of what it saw exists. Deliver a reconstruction with a page that shows, per element, the images it came from, and mark every value a person or agent set by hand.

To decide which source wins a conflict, call the Skill tool with "data-source-priority". To place openings on a building, call the Skill tool with "building-lod3-facades". If `LOCAL.md` exists here, read it for local imagery and models.
