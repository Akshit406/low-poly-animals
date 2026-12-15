---
name: low-poly-animals
description: Design, model, rig, animate, and critique original low-poly animals and alien pets for Roblox. Use for matching concept art in Blender, sculpting separate body parts, full-body stud textures, Tripo cleanup, weight painting, gait, articulated armor, and emotes.
---

# Low Poly Animals

Use the creature's brief, approved art and latest finish preference. Preserve the requested species, expression, limb count and permanent features. Start at the stage the user needs.

- For a new model, a likeness correction or Gravemantle-quality detail, use the [modular modeling and proportion guide](references/modular-modeling.md). It includes measured examples, a Blender measurement tool and the approved badger benchmark.
- For supplied artwork, also use [reference matching and clay review](references/reference-matching.md). For a skinning problem, use [rigging and weights](references/rigging-and-weights.md). For tutorial chapters and the Frostback Ram example, see [video findings](references/video-findings.md).
- For a working Blender example, use the [Sunvault Scorpion recipe](references/sunvault.md). The [build script](scripts/sunvault/build.py) reproduces the original model and checks both animated exports. For a new creature, derive the anatomy from its own references.

## Shape the animal before the finish

1. Establish a shared ground line and scale. Measure placement and thickness separately. Trace the side profile, set widths in front view, and check depth and overlap in three-quarter and overhead views. Resolve conflicting drawings explicitly.
2. Build the major masses as editable pieces. Shape the skull, muzzle, chest, pelvis, each limb segment, feet and tail independently. Vary cross-sections at muscle peaks, narrow joints and planted contacts. Mirror symmetrical forms and preserve the intended asymmetry. Keep enough geometry at bends to support the pose.
3. Check the unarmored body in neutral clay. Add fitted plates, facial features and articulated details at their real attachment points. Review the face, paws, joint gaps and plate order close up, then inspect at gameplay size.
4. For a reference match, render the available views, overlay the contours, correct the largest local discrepancy and render again. Judge the expression and internal shapes even when the outline agrees. If the user requests clay approval first, hand over that comparison and wait before finishing or rigging. Otherwise keep iterating through the requested deliverable.
5. For an existing Tripo mesh, inspect its topology, pivots and texture. Preserve useful work. Reconstruct fused or distorted regions separately and check them against the same references.

## Establish the brick finish

- **Cover the full exterior with the dotted LEGO brick texture.** Include the forehead, cheeks, muzzle, ears, torso, legs, paw pads, claws, tail, belly, underside, armor and other appendages in concept prompts and on the model. Keep small lenses and thin luminous seams clear where needed.
- For this style, default to **shallow, beveled square studs** in the local surface color. Honor a specific request for a different finish. Follow each panel's planes, adjust pitch on small features and check the relief under grazing light. Use the [surface guide](references/reference-matching.md#surface-relief-and-baking) for materials and baking.
- Use broad readable color blocks, deep seams at physical boundaries and restrained idle glow. Inspect clean white-background renders, including the underside. Keep temporary effects out of modeling references.

## Bind and test

- Fit pivots to the revised anatomy. Give front and rear legs their own bend directions. Use paw IK where contacts matter. Attach rigid pieces to their carrying bones and blend only through flexible tissue. Remove weight spill, normalize and test before making clips.
- Check paw lifts, compression, extension, turns, jaw movement and the deepest requested emote pose. Inspect midpoints and the return to rest. Correct stretching, slipping, flipping or clipping at the cause.
- Preserve the editable assembly. For a joined game version, duplicate and combine compatible parts while retaining pivot ownership, vertex groups and UVs. Check the evaluated assembly against the joined mesh in neutral and moving poses. The [measurement tool](scripts/measure_parts.py) can compare unchanged geometry across layers. See the modular guide for its limits.

## Animate and deliver

- Make separate named actions for requested clips. For an idle, maintain contacts or a stable hover and add subtle breathing. For a walk, establish contacts and lifts, transfer weight, match stride to travel and inspect the loop boundary. For an emote, block setup, main pose and recovery, then refine timing and delayed secondary motion.
- Keep the neutral rig available. Save a distinctive presentation stance as an optional pose. Reopen the file, check materials, controls and actions, and distinguish editable renders from the joined game asset.
- For Roblox delivery, export only the intended mesh and compatible deform skeleton. Bake constraint-driven motion to its bones. Use separate FBX animation exports for multiple clips. Verify scale, orientation, hierarchy, texture appearance and animation extremes in Studio when requested. Report which checks actually ran. [Roblox model specifications](https://create.roblox.com/docs/art/modeling/specifications) · [Export settings](https://create.roblox.com/docs/art/modeling/export-requirements)
