# Reference matching and clay review

## Calibrate the reference set

- Assign the hero image to character identity and read. Use aligned front, back, left, right, top, and underside projections for dimensions and placement when supplied. Crop each view at a known scale and align the ground line, long axis, and shared landmarks. Lock the registered cameras before comparing builds.
- Check that opposite views can describe the same object. If the drawings differ in angle, width, or limb placement, record the conflict and which view controls each disputed feature. Keep the hero's intended shape and use the most consistent orthographic evidence for dimensions.
- Mark the silhouette and internal landmarks that make the animal recognizable. For a bulky quadruped, measure chest depth and width, belly clearance, shoulder-plate height and spread, muzzle length, front-paw width, foot placement, rump mass, and tail length.

## Choose a base and iterate on clay

- Compare a Blender blockout with an existing mesh candidate when one is available. For irregular anatomy, an authorized Tripo multi-view generation is another route. Feed its supported view slots separate aligned crops of the animal in the same pose and scale. Import the candidate and inspect its actual geometry before choosing it.
- Use a neutral matte material for the proof. Build the head, shoulder mass, chest, hips, paws, tail, and major plates first. Keep seams and zones of articulation legible. Compare the candidate in every available view and in the hero camera.
- Show source, clay, and a registered contour overlay. Use foreground overlap to locate disagreements and internal landmarks to catch wrong face or armor proportions inside a good outline. Check each view separately because one view can improve while another regresses. Preserve the registration during revisions, and avoid treating a normalized or averaged score as proof that the shape matches.
- Revise the specific parts that miss the reference and compare again. Show any conflicting or inferred geometry. When a clay review was requested, hand over the clay file and comparisons at that point. Continue with retopology, full-body stud coverage, skinning, and motion checks after the review.

## Match the head and stance

- Establish chest, limb volumes, and planted paw widths with armor hidden. Check that the wrists, ankles, and paws carry the silhouette from front and hero views. Fit the armor over these volumes, keeping deep overlaps and room for the intended joints.
- Compare zoomed-in, registered face and paw crops. Mark muzzle stop, nose width and tip, brow angle, inner and outer eye corners, cheek break, ear roots, and paw and digit widths. Give recessed eyes actual sockets and overhanging brow geometry in clay. Match the feature relationships across views before grading materials and posing.
- Use a matched hero camera with locked framing and no per-view stretching. Explain any material disagreement between supplied views. Treat silhouette overlap as an outline diagnostic. Check facial landmarks, the order of overlaps, body mass, and how the feet sit under the chest independently.

## Surface relief and baking

- The approved badger finish uses shallow, beveled squares with a flat center and slightly softened corners. Gameplay footage showed square marks on fingers, necks and armor, with different pitch and contrast across pets. The footage establishes a visual target. The following recipe is an original implementation.
- On the editable version, make a seamless height tile from a rounded square. A starting point from Gravemantle is a square about half the pitch wide, corner radius 3.5% of pitch, rise 5% and a smooth bevel transition about 7% wide. Derive a tangent normal from the height gradient. Give the rim a slight same-hue value change and modest roughness variation. Check that it catches light as a raised face. For explicit round relief, substitute a disc profile.
- Align the repeat UVs to the long axis of each panel. Use a common physical pitch across neighboring pieces and size it down on narrow details. Check stretch at the muzzle, wrists, plate turns, underside and claw tips. Keep the eye aperture, luminous strips and silhouette readable at pen distance. Use a small real bevel where the outer contour needs one.
- For a single-atlas game mesh, keep source tiling coordinates while unwrapping a padded, non-overlapping 0–1 atlas. Bake to that UV set. Recompute tangent-space normals in the destination UV basis when islands rotate or mirror. Verify with a grazing light on both sides. Preserve a faint color imprint where studs become subpixel.
- Bake restrained contact darkening at creases. Move the armor and jaw to check for shadow stains left behind. Keep light masks separate. Pack the maps, reopen and render the joined object in isolation. Compare the result against the editable material at gameplay distance and in close-up.

## Sources

- Aidan Stanik shows how a reference skill analyzes camera angle and major forms before building and iterating. His side-by-side result also illustrates how outputs can vary from a shared brief. [Skill workflow at 4:22](https://www.youtube.com/watch?v=A7hp2S08tTg&t=262s) · [Comparison at 8:19](https://www.youtube.com/watch?v=A7hp2S08tTg&t=499s)
- OpenAI demonstrates an editable model with multi-angle inspection and recommends reopening the exported asset. [Codex design demo at 3:36](https://www.youtube.com/watch?v=1u0hTd86_HU&t=216s)
- The AI Design demo shows generating a mesh, cleaning its topology, and checking it in Blender before the final render. [Generation at 2:35](https://www.youtube.com/watch?v=Gbz8FR_PeKw&t=155s) · [Retopology at 4:58](https://www.youtube.com/watch?v=Gbz8FR_PeKw&t=298s)
- Register the camera and measure named landmarks alongside silhouette overlap for proportion checks. [Blender Game Skills](https://github.com/majidmanzarpour/blender-game-skills) · [Blender Workbench](https://github.com/1Pio/blender-workbench) · [Tripo multi-view input](https://www.tripo3d.ai/product-doc/studio/model-generation/multi-view-to-3d)

- Grant Abbitt builds the side profile, adjusts width in front view, and insets the eyes in the base mesh. [Width at 12:02](https://www.youtube.com/watch?v=F_JK9eaYYTQ&t=722s) · [Eyes at 22:31](https://www.youtube.com/watch?v=F_JK9eaYYTQ&t=1351s)
- Russell Midfield blocks the bear in separate head, body, and limb volumes, then sculpts actual sockets and brows. [Blockout at 7:26](https://www.youtube.com/watch?v=9khRh9nQv4w&t=446s) · [Sockets at 6:26](https://www.youtube.com/watch?v=G6glb-SohQE&t=386s)
- Joey Carlino demonstrates modular brick geometry with instances. What Make Art demonstrates Cycles Selected to Active normal baking onto a lightweight mesh. [Brick geometry at 2:12](https://www.youtube.com/watch?v=LrEHoaq6QFE&t=132s) · [Normal bake at 2:08](https://www.youtube.com/watch?v=IENVxynWQzI&t=128s)
