# Low Poly Animals

Make original, rigged animal bosses with faceted armor, expressive faces and shallow square studs. Use the [Codex skill](skills/low-poly-animals/SKILL.md) for new creatures or run the included Python build to reproduce **Sunvault Scorpion**.

| Concept | Blender render |
| --- | --- |
| ![Sunvault concept](examples/sunvault-scorpion/sunvault-scorpion-concept.png) | ![Sunvault in Blender](examples/sunvault-scorpion/sunvault-scorpion-render.png) |

[Blender source](examples/sunvault-scorpion/sunvault-scorpion.blend) · [Animated GLB](examples/sunvault-scorpion/sunvault-scorpion.glb) · [Animated FBX](examples/sunvault-scorpion/sunvault-scorpion.fbx) · [Idle clip](examples/sunvault-scorpion/sunvault-scorpion-idle.mp4) · [Six views](examples/sunvault-scorpion/views) · [2K maps](examples/sunvault-scorpion/textures)

## Open the example

Clone the repository with an account that has access. Keep each example folder together. Open `examples/sunvault-scorpion/Sunvault.html` locally to compare the art and render with a slider. In Blender, open the included `.blend`, press **Space** for the four-second loop and **F12** for the white studio render. The **Editable components** and **Game mesh** view layers share a rig. Select the rig and turn on viewport overlays for posing.

## Install the skill

```sh
git clone https://github.com/Akshit406/low-poly-animals.git
cd low-poly-animals
```

Copy the entire `skills/low-poly-animals` folder under your Codex skills directory. The commands below use the default location and leave an existing installation alone. If you use a custom Codex home, use its `skills` directory instead. Restart Codex after installation.

**PowerShell**

```powershell
$target = Join-Path $HOME ".codex/skills/low-poly-animals"
if (Test-Path -LiteralPath $target) { throw "Skill already installed. Compare the copies before updating." }
New-Item -ItemType Directory -Force -Path (Split-Path $target) | Out-Null
Copy-Item -LiteralPath ./skills/low-poly-animals -Destination $target -Recurse
```

**macOS or Linux**

```sh
mkdir -p "$HOME/.codex/skills"
test ! -e "$HOME/.codex/skills/low-poly-animals" && cp -R skills/low-poly-animals "$HOME/.codex/skills/"
```

Try this in a new Codex session with access to Blender and the reference views.

> Use $low-poly-animals to build a bulky armored pangolin from my drawings. Measure the shoulder width and belly clearance, fit the overlapping scales separately, and compare clay renders with the drawings. Cover the whole animal in shallow square studs. Give it planted feet, an articulated tail and a looping idle. Deliver editable Blender parts, a joined game mesh and a white-background turn sheet.

For a different species, use the [design and adaptation guide](skills/low-poly-animals/references/sunvault.md). The skill guides a new build from references. The executable recipe below reconstructs the specific scorpion geometry from authored cross-sections.

## Rebuild Sunvault from source

Tested with **Blender 5.2.2** and **Python 3.10** on Windows. Use a full Blender installation with Cycles, glTF and FBX support. Use a fresh Python environment for NumPy, SciPy and Pillow. The Blender steps use Blender's own Python. No model service, access keys, Blender MCP or existing example files are needed to rebuild the mesh.

From the repository root, with Blender on PATH, run

```sh
python -m pip install -r skills/low-poly-animals/requirements.txt
python skills/low-poly-animals/scripts/sunvault/build.py --out build/sunvault --render
```

For Windows installations outside PATH, the equivalent build command is

```powershell
python ./skills/low-poly-animals/scripts/sunvault/build.py --blender "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" --out ./build/sunvault --render
```

- Choose a new or empty output directory for each run. The default build produces the packed Blender source, animated GLB and FBX, four material maps and `measurements.json`.
- `--render` adds the editable and joined renders and six orthographic views. `--video` adds the H.264 clip. Use `--cpu` to force CPU baking and rendering. Automatic mode tries CUDA and otherwise uses the CPU.
- The design sheet and interactive review page are included with the example. Keep them when sharing the example. Rebuilding generates the 3D outputs from the scripted design.
- The build checks eight planted contacts, the loop boundary, normalized weights, camera clearance and matching poses after reimport. On the supplied design, expect **126 components, 51 Blender bones, 4,898 mesh vertices and 9,292 triangles**. The exports bake motion and omit unused controls. Lighting and UV packing can vary by Blender version.
- Test importer scale, materials and animation in your destination engine. The example was validated in Blender. Roblox Studio integration is a separate step.

## Study a second body type

[Gravemantle Badger](examples/gravemantle-badger) demonstrates a broad organic quadruped under segmented armor. Compare the [clay study](examples/gravemantle-badger/gravemantle-badger-modular-clay.png) with the [finished model](examples/gravemantle-badger/gravemantle-badger-modular.blend). Its measurements are in the [modular modeling guide](skills/low-poly-animals/references/modular-modeling.md). The procedural rebuild covers Sunvault only.

[Reference matching](skills/low-poly-animals/references/reference-matching.md) · [Rigging and weights](skills/low-poly-animals/references/rigging-and-weights.md) · [Tutorial notes](skills/low-poly-animals/references/video-findings.md) · [Measurement tool](skills/low-poly-animals/scripts/measure_parts.py)
