# Sunvault Scorpion workflow

Use this example to study scorpion anatomy, segmented armor, a hooked tail, rigid weights, planted contacts, square relief and the conversion to a joined mesh. The complete repository includes the artwork, six rendered views and output files in `examples/sunvault-scorpion`. The executable recipe is self-contained in this skill.

## Reproduce the reference model

Run from the directory containing `SKILL.md` with Python 3.10 and Blender 5.2 on PATH. Install the packages into a Python virtual environment. Use a new output directory for each run.

```sh
python -m pip install -r requirements.txt
python scripts/sunvault/build.py --out build/scorpion --render
```

Supply `--blender "/path/to/blender"` when needed. Add `--video` to render the idle or `--cpu` to force CPU baking. The [driver](../scripts/sunvault/build.py) stages each step in an isolated folder, then copies verified outputs into the destination. Use the driver to avoid running setup code in an active Blender session. Save manual edits in a separate file.

## Plan a new animal

1. **Write a short anatomy contract.** Record species, stance, limb and digit counts, key negative spaces, permanent accessories, joints and glowing areas. Select the silhouette cues that must survive at game scale. Measure the height, width and placement of each major mass separately.
2. **Set the presentation.** Use the supplied concept or make an original one. Request a calm, balanced pose on white, three-quarter camera, clear gaps, complete silhouette and no particles. Ask for aligned front, side and top drawings. Preserve proportions when generating more views. For Sunvault, the hero and side views determined the tail arc because the front drawing omitted it.
3. **Decide whether to adapt the recipe.** For a close variant, copy the skill into a project and edit the copy. For a different skeleton, reuse the cross-section and UV methods, then derive the joint graph, control names, counts and tests from the new design. Use the [modular guide](modular-modeling.md) for soft tissue or a different body plan.
4. **Test the shape in clay.** Disable emission and texture. Review the separate core, limbs and plates from the side, front, top and intended gameplay camera. In the scorpion blockout, the stinger came too close to the head and the curved claws twisted. Raising the terminal sections and supplying horizontal cross-section axes to the claw loft fixed those shapes.
5. **Check the result on screen.** Compare the face, foot contacts and overlaps at gameplay size and in close-ups. Inspect the underside. Run the movement and export tests after changes. The code measures geometry and motion. Visual review determines whether the face, silhouette and weight still match the brief.

### Example art brief

> Design an original, formidable scorpion boss named Sunvault. Use deep petrol-teal fitted carapace plates with turquoise rims, a low dark face, a V-shaped gold brow, two sharp amber eye lenses and paired curved mandibles. Give it eight walking legs with two amber bands per leg, a separate pair of articulated arms ending in massive golden crescent pincers, and four armored tail segments curling high into a gold hook above the head. Maintain open air under the stinger. Use shallow beveled square studs in each panel's own color across the exterior, including the belly. Keep the eyes smooth. Show the entire animal standing still in a white studio with a soft contact shadow and no labels.

## Where to make changes

| Part | Source | What to change |
| --- | --- | --- |
| Shape and scale | [model.py](../scripts/sunvault/model.py) | One authoring unit spans 0.01 Blender units. X controls width, positive Y points toward the tail, and Z controls height. Adjust ring centers, separate radii and the exponent in `ring`. Use `loft` for custom profiles and `tube` for curved parts. |
| Torso and appendages | [model.py](../scripts/sunvault/model.py) | Search for `Sternum and body`, `Walking limbs`, `Pedipalps`, `Metasoma`, `Dorsal shields` and `Visor and mandibles`. The sign of X mirrors paired limbs. Keep the two arm chains distinct from the eight walking chains. |
| Stud shape and color | [tiles.py](../scripts/sunvault/tiles.py) | Edit the signed distance field for width and corner radius, then adjust the normal height. Match palette names and material previews in model.py. Change individual surfaces' pitch in model.py. Lenses use a separate smooth emissive material. |
| Rig and motion | [model.py](../scripts/sunvault/model.py) | Inspect `bone`, `iks`, `access`, and `checks`. A rigid shell belongs to a single carrying joint. Each `CTRL.Step` drives a two-link chain with stretch disabled. The idle rises and settles over 96 frames at 24 fps, with a closing key at frame 97. |
| UVs and surface maps | [ambient.py](../scripts/sunvault/ambient.py), [atlas.py](../scripts/sunvault/atlas.py), [combine.py](../scripts/sunvault/combine.py) | The last section of model.py joins the rest geometry and projects UV islands. Rasterize the local square pattern into the atlas, transform tangent-space normals, pad islands and apply occlusion while keeping eye emission clear. Keep the resolution consistent across stages. |
| Delivery | [finish.py](../scripts/sunvault/finish.py), [export.py](../scripts/sunvault/export.py), [render.py](../scripts/sunvault/render.py) | Package the shader, set the view layers, validate the loop, bake motion to the exported joints and render the review views. Adjust camera scale and framing for a different silhouette. |
| Checks | [verify.py](../scripts/sunvault/verify.py), [measure_parts.py](../scripts/measure_parts.py) | Compare evaluated source and joined geometry in multiple poses. Reimport GLB and FBX and compare corresponding samples relative to each clip start. Review weights and texture alignment independently. |

## A useful first variant

Keep the original joint count and try a dusk-colored scorpion. Shift the palette in both the tile generator and viewport material table, widen the forearm armor by changing its section radii and raise the terminal tail arc. Preserve the claw hinge and toe contact positions. Rebuild and compare neutral, opening and closing poses. If new geometry changes the expected counts, measure the revised mesh, inspect its silhouette, and update the asset-specific assertions in build.py, finish.py and verify.py. Keep the checks for normalized weights, motion, planted contacts and export fidelity.
