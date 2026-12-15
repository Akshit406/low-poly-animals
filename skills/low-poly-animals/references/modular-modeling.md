# Modular modeling from concept art

Use this approach for a detailed low-poly pet. Work from the new animal's anatomy. The approved Gravemantle Badger illustrates the level of craftsmanship and a way to test it.

## Decide what needs to be thick

Use X for width, Y for body length and Z for height when practical. Set the floor at zero and use a consistent height unit. Place a few labeled landmarks on the references. For each major section, record its center, full width, depth, top and bottom, plus the joint or plate it meets. Mark dimensions inferred from an obscured view.

- In side view, trace the spine, belly clearance, snout tip and stop, shoulder and hip centers, elbow, wrist, knee, hock, heel, toes and tail sweep. Measure horizontal distances from a shared origin.
- In front and back, separate **limb thickness** from **stance width**. For a paired leg, half the difference between its outer and inner edges gives its radius. Their midpoint gives its lateral position. If the wrist is too thick, reduce the radius. If both edges miss in the same direction, translate the joint and refit the chain.
- At the same longitudinal station, take the torso's vertical limits from the side and lateral limits from the top or a visible end view. Hide the shell to judge the ribcage. Compare the chest, waist and rump at their own widest sections. A thick shoulder can flow into a narrow wrist, then flare outward again into a broad grounded paw.
- Check whether the drawings can describe one solid. For consistent orthographic views, front width/height divided by side length/height should agree with top width/length. When the drawings disagree, choose the view that best describes the disputed part and document the compromise. Keep the hero image in charge of expression and depth ordering.

## Construct and fit separate pieces

1. Establish a common centerline, ground plane and neutral stance. Use named collections for the body, paired limbs, feet, face, appendages and armor. Set pivots where parts really rotate. Keep a clean source assembly through revisions.
2. Shape each mass with a small number of custom cross-sections. For a torso, place loops along the body at the throat, chest peak, ribcage, waist, hip and rump. For limbs, follow the joint chain. Put a loop at each change in slope, a narrower one at a crease and support loops on either side of a flexing joint. Offset the centers to show the lean of the limb. Change the radii independently.
3. In a scripted Blender build, a practical section is a ring of 8–12 points around two local perpendicular axes. For angle t, offset the center by the first axis times rx × f(cos t) and the second times ry × f(sin t), where f(u) = sign(u) × |u|^p. An exponent of 1 gives an ellipse. Around 0.65–0.85 gives broad, squared planes. Use custom points for a ridge, brow, undercut or asymmetrical muzzle. Bridge matching indices with quads, preserve ring orientation through bends and check face normals. Cap closed pieces. Keep open borders only where continuous skin will be bridged.
4. Fit the foreleg and hind leg independently. Give a weight-bearing paw a sole, knuckle arch, individual digits and seated tapered claws where the design calls for them. Inspect the underside and the contact line. The body must read as supported with all armor hidden.
5. Carve the socket beneath an overhanging brow. Seat the eye inside a dark rim. Shape the muzzle wedge, nose, separate lower jaw, cheek planes and folded ear rim. Place stripes on the actual surface. Check both eyes at the intended angle and during a head turn. If one clips, inspect the occluding face, lens depth and brow before changing the camera.
6. Follow the body with thick fitted shell sections. Build the top plane, sloped side, turned edge and recessed underside. Vary their size down the back. Keep a visible shadow break between neighboring plates. Recess each glow channel into the supporting piece and assign it to the same bone. Check that no strip floats, doubles or cuts through another plate when the joint moves.
7. Spend triangles on silhouette changes, facial planes, joints and contacts. Use texture for repeating relief. Give continuous flesh clean connected topology at soft bends. Preserve separate rigid shells at real pivots. See [surface relief and baking](reference-matching.md#surface-relief-and-baking) and [rigging and weights](rigging-and-weights.md).

## Diagnose the next correction

Render neutral clay under even light, first without the shell, then assembled. Use reference-aligned orthographic cameras, white backgrounds, full silhouettes and a separate hero view. Overlay contours at uniform scale. Keep the cameras and registration fixed across revisions. Compare the actual cross-sections as well as the outlines.

| Observation | Inspect and adjust |
| --- | --- |
| Side profile works, front looks thin | Measure chest width and the inner and outer leg edges separately. Change the affected X radii or spacing. |
| The body looks like one block | Find the missing taper at a joint, the belly gap or the step between plates. Rebuild the local transition in clay. |
| The creature looks shorter or younger than the art | Check muzzle projection, head-to-chest ratio, leg clearance and stance. Compare the perspective camera against neutral orthographic views. |
| The far leg disappears | Check chest depth, foot position, shoulder height and the viewing angle. Verify the neutral stance before making a separate hero pose. |
| A glowing line interrupts the face | Disable emission, locate the supporting surface, then reseat the channel or adjust the guard's overlap. |
| A measurement improves but the face still feels wrong | Compare eye spacing, brow angle, ear roots, cheek break and jaw in close-ups. A bounding box cannot test expression. |

After a correction, recheck the opposite side, front, top and underside where available. Refit the pivots and repeat the movement tests after any change to limb lengths.

## Preserve the rig through assembly

Use a duplicate for the joined game mesh. Keep one shared armature in the source file. Preserve transforms, bone names, per-vertex weights, UVs, face materials and normals. When combining via code, transform vertices into the destination object's local space. Join compatible geometry into one object while retaining independently moving shells. Weld only corresponding borders intended to flex together. Avoid a global merge by distance across digits or seams.

Keep separate view layers for editable components and the joined mesh so neither renders over the other. Reopen the saved file. Check neutral, diagonal paw lift, crouch, jaw opening, head turn, tail sweep, armor motion, intermediate poses and reset as applicable. Compare evaluated world-space vertices by their source mapping when available. For a retopologized mesh, compare surfaces, contacts and silhouettes instead. Check normalized weights and texture fidelity separately. Leave the rig neutral with any concept stance saved as an optional pose.

## Measure a Blender assembly

Run the bundled [measurement script](../scripts/measure_parts.py) with Blender in background mode. This PowerShell example uses the approved model. Set $skill to the installed skill directory and $model to the blend file. Replace the Blender executable with its full path if it is outside PATH.

```powershell
blender -b --factory-startup --disable-autoexec "$model" --python-exit-code 2 --python "$skill/scripts/measure_parts.py" -- --layer "Editable components" --collection "01 · Editable mesh components" --joined-layer "Game mesh" --joined-object "Gravemantle Badger · Atlas asset"
```

Choose the actual pet collection and layer for each new project. Exclude helper meshes, the floor and duplicate variants. Omit both joined options to measure just the components. Add `--frame 12` for a frame of the active action. The script prints JSON after `PET_MEASUREMENTS` and leaves the file unchanged.

Sizes and box centers use percentages of the evaluated assembly's height. The origin is the floor center of its bounds. Use the neutral pose for proportions. A rotated part's world box includes its lean. Inspect local cross-sections to distinguish lean from thickness. For a simple join, check counts and the maximum bidirectional nearest-vertex distance. This catches displaced geometry even if indices changed. Coincident vertices can hide differences in connectivity or weights. Check those separately and test poses at multiple frames.

## Approved example

In the full repository, look in `examples/gravemantle-badger/` for `gravemantle-badger-modular.blend` and the matching `-comparison.png`, `-clay.png`, `-views.png` and `-game.png` files. Use the modular version as the quality example when available. The technique also works without these files.

The accepted build measured 88.1 units wide and 167.1 long at 100 units tall. Its front and side drawings agreed with those bounds. The top drawing implied a slimmer body. Retaining the broad front silhouette was a deliberate choice. The table shows the width of one component in the neutral assembly.

| Region | Width as a percentage of overall height | Shape cue |
| --- | ---: | --- |
| Ribcage | 55.7 | Broad support under the mantle |
| Front shoulder muscle | 33.9 | Largest part of the foreleg |
| Front wrist | 24.8 | Narrows below the shoulder |
| Front knuckle arch | 27.6 | Flares back out at ground contact |
| Rear haunch | 30.0 | Heavy upper hind limb |
| Rear hock | 17.5 | Visible break above the paw |
| Rear knuckle arch | 22.1 | Smaller than the front paw |

The 83 pieces, 9,172 triangles, 45 bones and four 1024 px maps describe this asset. Derive the new pet's proportions, segmentation and budget from its own brief. Retain the shallow square relief and full-body coverage for this project even when earlier concept art shows circular knobs.

For further examples, see [Ryan King Art's dog modeling chapter](https://www.youtube.com/watch?v=_eqb5BtYMqA&t=4033s) and [the separate body and facial blockout in Forgotten Story](https://80.lv/articles/forgotten-story-sculpting-stylized-characters).
