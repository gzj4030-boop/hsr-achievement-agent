r"""
Offline visual video-guide locator for HSR Achievement Agent.
Adapted from star-rail-collect-kit's guide-lookup.py for native Win32 local capture
(`win_capture.FastScreenGrabber`) and `docs/二相乐园-宝箱全收集路线清单.md`.

Usage:
  .\.python\python.exe scripts\tools\guide_lookup.py --from-screen [--map <地图名> | --parts <分P>] [--json] [--guide-sec 20]
  .\.python\python.exe scripts\tools\guide_lookup.py --from-observe [--map <地图名> | --parts <分P>] [--json]
  .\.python\python.exe scripts\tools\guide_lookup.py --image <截图路径> [--map 珠星大厦 | --parts 16-17] [--json]
  .\.python\python.exe scripts\tools\guide_lookup.py --list-maps
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent
DEFAULT_ROUTE_DOC = REPO_ROOT / "docs" / "二相乐园-宝箱全收集路线清单.md"
DEFAULT_OBSERVE_IMG = REPO_ROOT / "cache" / "observe" / "latest.jpg"
DEFAULT_SHOT_OUT = REPO_ROOT / "cache" / "observe" / "_lookup_screen.png"
DEFAULT_OBSERVE_MAIN_OUT = REPO_ROOT / "cache" / "observe" / "_lookup_observe_main.png"

DEFAULT_SEARCH_PY = Path(
    os.environ.get(
        "HSR_VISUAL_SEARCH_PY",
        r"D:\aipt\colab\hsr_state_cls\video_visual_search.py",
    )
)
DEFAULT_INDEX_DIR = Path(
    os.environ.get(
        "HSR_SEARCH_INDEX_DIR",
        r"D:\desk\star-video\map\search_index",
    )
)
DEFAULT_VIDEO_DIR = Path(
    os.environ.get(
        "HSR_VIDEO_DIR",
        r"D:\desk\star-video",
    )
)
DEFAULT_TRANSCRIPT = Path(
    os.environ.get(
        "HSR_TRANSCRIPT_JSONL",
        r"D:\desk\star-video\map\transcript.jsonl",
    )
)


def _normalize_name(name: str) -> str:
    return re.sub(r"[\[\]「」()（）\s]", "", name).lower()


def load_map_part_table(route_doc: Path = DEFAULT_ROUTE_DOC) -> list[tuple[str, str]]:
    """Parse section 三「区域汇总」from docs/二相乐园-宝箱全收集路线清单.md -> [(map_name, parts_spec), ...]."""
    if not route_doc.exists():
        return []
    in_summary = False
    merged: dict[str, list[str]] = {}
    order: list[str] = []
    for raw_line in route_doc.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if line.startswith("## 三、区域汇总"):
            in_summary = True
            continue
        if in_summary and line.startswith("## "):
            break
        if not in_summary or not line.startswith("|"):
            continue
        if line.startswith("| ---") or line.startswith("| 区域"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 2:
            continue
        area_name, parts_col = cells[0], cells[1]
        nums = re.findall(r"\d+", parts_col)
        if not area_name or not nums:
            continue
        # Preserve original row, and also aggregate base name (e.g. 二维市 + 二维市（4.2 新增）)
        base_name = re.sub(r"（[^）]*新增）$", "", area_name).strip()
        if base_name not in merged:
            merged[base_name] = []
            order.append(base_name)
        for n in nums:
            if n not in merged[base_name]:
                merged[base_name].append(n)
    return [(name, ",".join(merged[name])) for name in order]


def resolve_map_to_parts(map_query: str, table: list[tuple[str, str]]) -> tuple[str, str]:
    q = map_query.strip()
    if not q:
        raise SystemExit("--map 不能为空。")
    qn = _normalize_name(q)
    for name, spec in table:
        if _normalize_name(name) == qn:
            return name, spec
    matches = [(name, spec) for name, spec in table if qn in _normalize_name(name)]
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        cand_str = "、".join(f"{n}({s})" for n, s in matches)
        raise SystemExit(f"--map {map_query!r} 匹配到多个地图: {cand_str}，请写更完整或直接用 --parts。")
    avail = "、".join(f"{n}({s})" for n, s in table)
    raise SystemExit(f"未在路线清单中找到地图 {map_query!r}。可选: {avail}")


def capture_local_screen(out_path: Path, allow_bg: bool = False) -> Path:
    sys.path.insert(0, str(SCRIPT_DIR))
    import cv2  # type: ignore
    from win_capture import FastScreenGrabber, is_hsr_foreground  # type: ignore

    if not allow_bg and not is_hsr_foreground():
        raise SystemExit("ERR:NOT_FOREGROUND (游戏未在前台，无法抓屏；如确需后台测试可加 --allow-bg)")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with FastScreenGrabber() as grabber:
        frame = grabber.grab()
    ok, buf = cv2.imencode(out_path.suffix or ".png", frame)
    if not ok:
        raise SystemExit(f"截屏编码失败: {out_path}")
    out_path.write_bytes(buf.tobytes())
    return out_path


def prepare_observe_image(src_path: Path, out_path: Path = DEFAULT_OBSERVE_MAIN_OUT) -> Path:
    """Strip the left minimap/status panel if src_path is an observe.py dual-view composite."""
    from PIL import Image

    with Image.open(src_path) as im:
        w, h = im.size
        # observe.py compact composite: 1046x450 (left panel 240 + gap 6, main view 800x450)
        # observe.py HQ composite:      1648x720 (left panel 360 + gap 8, main view 1280x720)
        crop_x = 0
        if (w, h) == (1046, 450):
            crop_x = 246
        elif (w, h) == (1648, 720):
            crop_x = 368
        if crop_x <= 0:
            return src_path
        main_view = im.crop((crop_x, 0, w, h)).convert("RGB")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        main_view.save(out_path, format="PNG")
    return out_path


def resolve_search_python() -> str:
    env_py = os.environ.get("HSR_VISUAL_SEARCH_PYTHON")
    if env_py and Path(env_py).exists():
        return env_py
    return sys.executable


def main() -> int:
    raw_args = sys.argv[1:]
    if not raw_args or raw_args[0] in {"-h", "--help"}:
        print(
            "用法:\n"
            "  .\\.python\\python.exe scripts\\tools\\guide_lookup.py --from-screen [--map <地图名> | --parts <分P>] [--json] [--guide-sec 20]\n"
            "  .\\.python\\python.exe scripts\\tools\\guide_lookup.py --from-observe [--map <地图名> | --parts <分P>] [--json]\n"
            "  .\\.python\\python.exe scripts\\tools\\guide_lookup.py --image <截图路径> [--map 珠星大厦 | --parts 16-17] [--json]\n"
            "  .\\.python\\python.exe scripts\\tools\\guide_lookup.py --list-maps\n"
            "\n"
            "说明:\n"
            "  --from-screen   通过 win_capture 直接抓取当前前台游戏无损画面并检索（推荐）\n"
            "  --from-observe  复用 cache/observe/latest.jpg（自动剥离左侧小地图拼图栏；不存在则回退 --from-screen）\n"
            "  --map <地图名>  按 docs/二相乐园-宝箱全收集路线清单.md 自动映射分 P（支持简称如 酒馆/渡画）\n"
            "  --parts <分P>   直接按分 P 硬过滤（如 16-17 或 1,2,3,28）\n"
            "  --allow-bg      允许非游戏前台时抓屏（仅调试用）\n"
            "  其余参数透传给底层 video_visual_search.py（产物默认写入 D:\\desk\\star-video\\map\\guide_strips\\latest_guide.jpg）。"
        )
        return 0

    if "--list-maps" in raw_args:
        table = load_map_part_table()
        if not table:
            raise SystemExit(f"未能从 {DEFAULT_ROUTE_DOC} 解析到区域汇总。")
        print(f"支持的 --map 地图名与对应分 P（来源: {DEFAULT_ROUTE_DOC.name}）:")
        for name, spec in table:
            print(f"  {name:<18s} -> {spec}")
        return 0

    if not DEFAULT_SEARCH_PY.exists():
        raise SystemExit(
            f"未找到视觉检索脚本: {DEFAULT_SEARCH_PY}\n"
            "可通过环境变量 HSR_VISUAL_SEARCH_PY 指定路径。"
        )

    from_mode = None
    allow_bg = False
    map_query = None
    shot_out = DEFAULT_SHOT_OUT
    pass_args: list[str] = []
    i = 0
    while i < len(raw_args):
        arg = raw_args[i]
        if arg == "--from-screen":
            from_mode = "screen"
            i += 1
        elif arg == "--from-observe":
            from_mode = "observe"
            i += 1
        elif arg == "--allow-bg":
            allow_bg = True
            i += 1
        elif arg == "--map" and i + 1 < len(raw_args):
            map_query = raw_args[i + 1]
            i += 2
        elif arg == "--shot-path" and i + 1 < len(raw_args):
            shot_out = Path(raw_args[i + 1])
            if not shot_out.is_absolute():
                shot_out = REPO_ROOT / shot_out
            i += 2
        else:
            pass_args.append(arg)
            i += 1

    if map_query is not None and "--parts" not in pass_args and "--pages" not in pass_args:
        table = load_map_part_table()
        resolved_name, resolved_parts = resolve_map_to_parts(map_query, table)
        if "--json" not in pass_args:
            print(f"[guide_lookup] 地图过滤: {resolved_name} -> --parts {resolved_parts}", flush=True)
        pass_args.extend(["--parts", resolved_parts])

    subcmd = "query"
    if pass_args and pass_args[0] in {"query", "watch", "build"}:
        subcmd = pass_args.pop(0)

    if from_mode == "screen":
        if subcmd != "query":
            raise SystemExit("--from-screen 仅适用于 query 模式。")
        img_path = capture_local_screen(shot_out, allow_bg=allow_bg)
        pass_args = ["--image", str(img_path)] + pass_args
    elif from_mode == "observe":
        if subcmd != "query":
            raise SystemExit("--from-observe 仅适用于 query 模式。")
        if DEFAULT_OBSERVE_IMG.exists():
            img_path = prepare_observe_image(DEFAULT_OBSERVE_IMG)
        else:
            img_path = capture_local_screen(shot_out, allow_bg=allow_bg)
        pass_args = ["--image", str(img_path)] + pass_args

    cmd = [
        resolve_search_python(),
        str(DEFAULT_SEARCH_PY),
        "--index-dir",
        str(DEFAULT_INDEX_DIR),
        "--video-dir",
        str(DEFAULT_VIDEO_DIR),
        subcmd,
    ]
    if subcmd in {"query", "watch"} and "--transcript" not in pass_args:
        cmd.extend(["--transcript", str(DEFAULT_TRANSCRIPT)])
    cmd.extend(pass_args)

    proc = subprocess.run(cmd, cwd=str(REPO_ROOT))
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
