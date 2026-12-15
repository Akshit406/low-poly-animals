"""Reproduce the Sunvault asset using only this skill and a local Blender."""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAME = "sunvault-scorpion"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--blender", default=os.environ.get("BLENDER", "blender"), help="Blender 5.2 executable"
    )
    ap.add_argument(
        "--out", type=Path, default=Path("build") / NAME, help="New or empty output directory"
    )
    ap.add_argument(
        "--render", action="store_true", help="Render two studio images and six orthographic views"
    )
    ap.add_argument(
        "--video", action="store_true", help="Render the four-second idle with Cycles and H.264"
    )
    ap.add_argument("--cpu", action="store_true", help="Use CPU for baking and rendering")
    args = ap.parse_args()
    blender = shutil.which(args.blender)
    if not blender:
        ap.error("Blender executable missing. Supply --blender with the path to the executable.")
    try:
        import numpy  # noqa: F401
        import PIL  # noqa: F401
        import scipy  # noqa: F401
    except ImportError as exc:
        ap.error(f"{exc}. Install the Python packages in requirements.txt first.")
    destination = args.out.resolve()
    if destination.exists() and (not destination.is_dir() or any(destination.iterdir())):
        ap.error("Choose an empty output directory to protect existing models.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    if args.cpu:
        env["SUNVAULT_CPU"] = "1"
    with tempfile.TemporaryDirectory(prefix="sunvault-", dir=destination.parent) as staging:
        work = Path(staging)

        def run(cmd, capture=False):
            return subprocess.run(
                cmd,
                cwd=work,
                check=True,
                env=env,
                stdout=subprocess.PIPE if capture else None,
                encoding="utf-8",
                errors="replace",
            )

        def step(name, scene=None, *extra, python=False):
            print(f"\n> {name}", flush=True)
            script = shutil.copy2(HERE / name, work / name)
            if python:
                run([sys.executable, script])
            else:
                cmd = [blender, "-b", "--factory-startup", "--disable-autoexec"]
                if scene:
                    cmd.append(work / scene)
                run([*cmd, "--python-exit-code", "2", "--python", script, "--", *extra])

        step("tiles.py", python=True)
        step("model.py")
        scene = "gbx-atlas-target.blend"
        step("ambient.py", scene)
        step("atlas.py", python=True)
        step("combine.py", python=True)
        step("finish.py", scene)
        scene = NAME + ".blend"
        step("export.py", scene)
        step("verify.py")
        reports = []
        for frame in (1, 51, 97):
            log = run(
                [
                    blender,
                    "-b",
                    "--factory-startup",
                    "--disable-autoexec",
                    work / scene,
                    "--python-exit-code",
                    "2",
                    "--python",
                    HERE.parent / "measure_parts.py",
                    "--",
                    "--frame",
                    str(frame),
                    "--layer",
                    "Editable components",
                    "--collection",
                    "01 · Editable mesh components",
                    "--joined-layer",
                    "Game mesh",
                    "--joined-object",
                    "Sunvault Scorpion · Atlas asset",
                ],
                True,
            )
            report = json.loads(
                next(
                    line.removeprefix("PET_MEASUREMENTS ")
                    for line in log.stdout.splitlines()
                    if line.startswith("PET_MEASUREMENTS ")
                )
            )
            joined = report["joined"]
            if (
                report["part_count"] != 126
                or report["triangle_count"] != joined["triangle_count"]
                or report["vertex_count"] != joined["vertex_count"]
                or joined["max_nearest_vertex_distance_world"] > 1e-5
            ):
                raise ValueError(f"Assembly mismatch on frame {frame}")
            reports.append(report)
        exports = {NAME + ext: NAME + ext for ext in [".blend", ".fbx", ".glb"]}
        for key, label in [
            ("shaded", "BaseColor"),
            ("normal", "Normal"),
            ("roughness", "Roughness"),
            ("amber", "Emission"),
        ]:
            exports["gbx-atlas-" + key + ".png"] = "textures/" + label + ".png"
        if args.render:
            step("render.py", scene)
            for label in ["render", "game"]:
                file = f"{NAME}-{label}.png"
                exports[file] = file
            for side in ["Left", "Right", "Back", "Front", "Top", "Under"]:
                exports[f"view-{side}.png"] = f"views/{side}.png"
        if args.video:
            step("render.py", scene, "--video")
            exports[NAME + "-idle.mp4"] = NAME + "-idle.mp4"
        for filename, rel in exports.items():
            target = destination / rel
            target.parent.mkdir(exist_ok=True, parents=True)
            shutil.copy2(work / filename, target)
        (destination / "measurements.json").write_text(
            json.dumps(reports, indent=2), encoding="utf-8"
        )
    print("Verified Sunvault build saved in", destination)


if __name__ == "__main__":
    main()
