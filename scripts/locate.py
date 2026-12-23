"""Read-only T40 evidence locator. No Blender launch or external dependencies."""
import argparse
import json
from pathlib import Path

ART = Path("SourceArt/Characters/Player/ClinicDoctor")
REPORT = Path("Reports/Characters/ClinicDoctor")
TAKES = REPORT / "Tripo-edccf6d7"
TOOLS = Path("Tools/Art/artlayer/ClinicDoctor")


def project(folder):
    path = folder.expanduser().resolve()
    for folder in (path, path / "game59", *path.parents):
        if (folder / "SurvivalLab.uproject").is_file():
            return folder
    raise ValueError(f"找不到 SurvivalLab.uproject，请用 --project 指向现有工程。搜索起点为 {path}")


def version_name(value):
    key = value.strip().lower()
    if key in ("all", "runtime"):
        return key
    number = key.removeprefix("t")
    if number.isdecimal() and 1 <= int(number) <= 40:
        return f"T{int(number):02}"
    raise argparse.ArgumentTypeError("可用 T01 至 T40、runtime、all")


def stage_paths(stage):
    if stage == "runtime":
        yield "Doc", Path("Docs/CHARACTER-SKIN.md")
        yield "Doc", Path("Docs/CHARACTER-MOTION.md")
        yield "Export", TOOLS / "game_reduce.py"
        yield "Binding", TOOLS / "game_fit.py"
        yield "Motion", Path("Source/SurvivalLab/Private/Actions/ClinicMotion.h")
        yield "Review", REPORT / "Runtime/T40Motion/index.html"
        yield "Head", REPORT / "Runtime/T40Motion/Jaw.mp4"
        yield "Record", REPORT / "Runtime/T40Motion/filmJaw.json"
        yield "Arms", REPORT / "Runtime/T40Arms/index.html"
        yield "Video", REPORT / "Runtime/T40Arms/Arms.mp4"
        yield "Record", REPORT / "Runtime/T40Arms/measurements.json"
        return
    n = int(stage[1:])
    report = TAKES / ("Repair01" if n == 1 else "T15" if 11 <= n <= 14 else stage)
    if 11 <= n <= 14:
        yield "Source", ART / "Doctor-T15/Stages" / f"Doctor-{stage}.blend"
    elif n == 40:
        yield "Source", ART / "Doctor-T40/ClinicDoctor-T40-Thumbs.blend"
    else:
        yield "Source", ART / f"Doctor-{stage}"
    view = "match.png" if n == 16 else "compare.html" if n >= 33 else "index.html"
    yield "Review", report / view
    if 29 <= n <= 32:
        yield "Compare", report / "compare.html"
    if n >= 38:
        yield "Orbit", report / "hands.html"
    if 11 <= n <= 15:
        yield "Record", report / "quality.json"
    if n == 40:
        yield "Record", report / "check.json"
        yield "Views", report / "FrontAfter.png"
        yield "Views", report / "SideAfter.png"
        yield "Checker", TOOLS / "t40_check.py"


def t40_record(path):
    """Validate what the saved record actually claims, without rerunning a mesh check."""
    r = json.loads(path.read_text(encoding="utf-8-sig"))
    issues = []
    for key, value in (("version", "T40"), ("base", "T39"), ("units", "mm")):
        if r.get(key) != value:
            issues.append(key)
    for key in ("base_mesh_transforms", "materials", "skin", "lights", "view", "packed_maps", "bones"):
        if r["unchanged"].get(key) is not True:
            issues.append(key)
    for pose in ("extended", "standing"):
        item = r[pose]
        for key in ("rollback_error", "unselected_displacement"):
            if item[key] != 0:
                issues.append(f"{pose}/{key}")
        if item["min_face_cosine"] <= 0:
            issues.append(f"{pose}/face")
        for key in ("hand_self", "hand_to_skirt", "hand_to_torso", "nails_self", "nails_to_skirt",
                    "nails_to_torso", "skin_through_nail_face"):
            if item["hits"][key] != 0:
                issues.append(f"{pose}/{key}")
    if r["extended"]["max_skin_displacement"] != 0:
        issues.append("extended/max_skin_displacement")
    for side in ("right", "left"):
        old, new = r["standing"][side]["max_turn_degrees"]
        print(f"  {side}  轮廓最大转折 {old}° → {new}°")
        if not 0 <= new < old:
            issues.append(f"standing/{side}/contour")
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--stage", type=version_name, default="T40")
    args = parser.parse_args()
    try:
        base = project(args.project)
    except ValueError as exc:
        parser.error(str(exc))
    print(base)
    stages = [f"T{i:02}" for i in range(1, 41)]+["runtime"] if args.stage == "all" else [args.stage]
    missing, issues = [], []
    count = 0
    for stage in stages:
        for label, location in stage_paths(stage):
            target = base / location
            count += 1
            present = target.is_dir() if not target.suffix else target.is_file() and target.stat().st_size > 0
            if not present:
                missing.append(str(location))
            print(stage, label, "OK" if present else "缺失", location)
            if stage == "T40" and label == "Record" and present:
                try:
                    issues += t40_record(target)
                except (ValueError, KeyError, TypeError, OSError, AttributeError) as exc:
                    issues.append(str(exc))
    print(f"定位 {count} 项，缺失 {len(missing)} 项。仅读取现有路径及 T40 静态记录，未重新测量模型或验证实机。")
    for issue in issues:
        print("记录异常", issue)
    return int(bool(missing or issues))


if __name__ == "__main__":
    raise SystemExit(main())

