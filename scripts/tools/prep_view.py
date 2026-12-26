#!/usr/bin/env python3
"""压缩/裁剪游戏截图供看图识别（省视觉 token 且保护细小文字），并做单棒看图预算计数。

移植自 star-rail-collect-kit/scripts/prep-view.py，适配 hsr-achievement-agent 本地目录结构
（产物统一写入 cache/observe/view_cache/，预算状态存 cache/observe/view_budget_<tag>.json）。

用法（项目根目录执行）：
  # 整图默认缩到长边 960、JPEG q90 + 4:4:4 无色度抽样（保护蓝底红/黄小字）
  ./.python/python.exe scripts/tools/prep_view.py <原图> --tag p1_r1

  # 读小字/大地图计数或锚点：原图坐标裁剪，不缩放（--max-w 0），无损级清晰
  ./.python/python.exe scripts/tools/prep_view.py <原图> --crop 0,0,520,240 --max-w 0 --tag p1_r1

  # 双图并排对比（当前帧 vs 攻略参考帧，一次看图顶两张）
  ./.python/python.exe scripts/tools/prep_view.py <当前图> --pair <攻略图> --labels NOW,REF --tag p1_r1

  # 若输入是 observe.py 拼图（1046x450 / 1648x720），加 --strip-minimap 自动仅保留右侧主画面
  ./.python/python.exe scripts/tools/prep_view.py cache/observe/latest.jpg --strip-minimap --pair <攻略图> --tag p1_r1
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
OBSERVE_CACHE_DIR = os.path.join(REPO_ROOT, "cache", "observe")


def load_rgb(path: str, strip_minimap: bool = False) -> Image.Image:
    with Image.open(path) as im:
        rgb = im.convert("RGB")
        if strip_minimap:
            if rgb.size == (1046, 450):
                rgb = rgb.crop((246, 0, 1046, 450))
            elif rgb.size == (1648, 720):
                rgb = rgb.crop((368, 0, 1648, 720))
        return rgb


def parse_crop(spec: str, w: int, h: int) -> tuple[int, int, int, int]:
    parts = [int(round(float(x))) for x in spec.split(",")]
    if len(parts) != 4:
        raise ValueError("--crop 格式须为 x,y,w,h")
    x, y, cw, ch = parts
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(w, x + cw), min(h, y + ch)
    if x1 - x0 < 8 or y1 - y0 < 8:
        raise ValueError(f"裁剪区域无效或过小: {x0},{y0},{x1},{y1}")
    return x0, y0, x1, y1


def save_jpg(im: Image.Image, out_path: str, quality: int) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    im.save(out_path, format="JPEG", quality=quality, subsampling=0, optimize=True)


def count_raw_captures(evidence_dir: str) -> int:
    if not evidence_dir or not os.path.isdir(evidence_dir):
        return 0
    return len(glob.glob(os.path.join(evidence_dir, "*.jpg"))) + len(
        glob.glob(os.path.join(evidence_dir, "*.png"))
    )


def update_counter(tag: str, evidence_dir: str, bump_view: int, image_path: str = "") -> dict:
    os.makedirs(OBSERVE_CACHE_DIR, exist_ok=True)
    state_path = os.path.join(OBSERVE_CACHE_DIR, f"view_budget_{tag}.json")
    state: dict = {"view_count": 0}
    if os.path.exists(state_path):
        try:
            with open(state_path, "r", encoding="utf-8-sig") as f:
                state.update(json.load(f))
        except Exception:
            pass
    viewed = list(state.get("viewed_files") or [])
    if bump_view and image_path:
        ap = os.path.normcase(os.path.abspath(image_path))
        if ap not in viewed:
            viewed.append(ap)
    state["viewed_files"] = viewed[-200:]
    state["view_count"] = (
        max(int(state.get("view_count", 0)), len(viewed))
        if viewed
        else int(state.get("view_count", 0)) + bump_view
    )
    raw_cap = int(state.get("raw_captures", 0))
    state["raw_count"] = max(raw_cap, count_raw_captures(evidence_dir))
    tmp_path = state_path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False)
    os.replace(tmp_path, state_path)
    return state


def main() -> int:
    ap = argparse.ArgumentParser(description="截图压缩/裁剪/双图并排对比，并统计单棒看图预算")
    ap.add_argument("image", help="原图路径")
    ap.add_argument("--crop", default="", help="原图像素坐标裁剪 x,y,w,h（在缩放之前执行）")
    ap.add_argument("--max-w", type=int, default=960, help="输出最大宽度（0=不缩放保持原分辨率），默认 960")
    ap.add_argument("--q", type=int, default=90, help="JPEG 质量，默认 90（配合 subsampling=0）")
    ap.add_argument("--pair", default="", help="可选第二张图路径，左右拼接成一张对比图")
    ap.add_argument("--labels", default="", help="双图标签，逗号分隔如 NOW,REF")
    ap.add_argument("--strip-minimap", action="store_true", help="若主图是 observe.py 拼图，自动剥离左侧小地图栏")
    ap.add_argument("--tag", default="default", help="棒次标识，用于累计单棒看图预算")
    ap.add_argument("--evidence-dir", default="", help="原图抓帧目录，用于统计抓帧数")
    ap.add_argument("--no-count", action="store_true", help="本次仅生成图片不计入看图次数")
    ap.add_argument("--max-views", type=int, default=30, help="单棒看图上限阈值，默认 30")
    ap.add_argument("--max-raw", type=int, default=80, help="抓帧上限阈值，默认 80")
    args = ap.parse_args()

    im = load_rgb(args.image, strip_minimap=args.strip_minimap)
    if args.crop:
        im = im.crop(parse_crop(args.crop, im.width, im.height))
    orig_size = im.size

    if args.pair:
        im2 = load_rgb(args.pair, strip_minimap=False)
        if args.crop:
            im2 = im2.crop(parse_crop(args.crop, im2.width, im2.height))
        single_w = args.max_w if args.max_w > 0 else 640
        single_w = min(single_w, 640) if args.max_w <= 0 or single_w > 640 else single_w
        if im.width != im2.width:
            im2 = im2.resize(
                (im.width, max(8, int(round(im2.height * im.width / im2.width)))),
                Image.Resampling.LANCZOS,
            )
        scale = single_w / im.width if im.width > single_w else 1.0
        nw, nh = int(round(im.width * scale)), int(round(im.height * scale))
        im = im.resize((nw, nh), Image.Resampling.LANCZOS) if scale < 1 else im
        im2 = im2.resize((nw, nh), Image.Resampling.LANCZOS) if scale < 1 else im2
        label_h = 28 if args.labels else 0
        canvas = Image.new("RGB", (nw * 2, nh + label_h), (20, 20, 20))
        canvas.paste(im, (0, label_h))
        canvas.paste(im2, (nw, label_h))
        if args.labels:
            l1, _, l2 = args.labels.partition(",")
            draw = ImageDraw.Draw(canvas)
            try:
                font = ImageFont.load_default(size=18)
            except TypeError:
                font = ImageFont.load_default()
            draw.text((8, 4), l1.strip(), fill=(255, 255, 120), font=font)
            draw.text((nw + 8, 4), (l2 or "REF").strip(), fill=(120, 255, 160), font=font)
        im = canvas
    elif args.max_w > 0 and im.width > args.max_w:
        nh = max(8, int(round(im.height * args.max_w / im.width)))
        im = im.resize((args.max_w, nh), Image.Resampling.LANCZOS)

    cache_dir = os.path.join(OBSERVE_CACHE_DIR, "view_cache")
    os.makedirs(cache_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(args.image))[0]
    suffix = "_pair" if args.pair else ("_crop" if args.crop else "_v")
    out_path = os.path.abspath(os.path.join(cache_dir, f"{args.tag}_{stem}{suffix}.jpg"))
    save_jpg(im, out_path, args.q)

    state = update_counter(
        args.tag,
        args.evidence_dir or os.path.dirname(os.path.abspath(args.image)),
        0 if args.no_count else 1,
        args.image,
    )
    vc, rc = state["view_count"], state["raw_count"]
    mv, mr = args.max_views, args.max_raw
    flag = "OK"
    if vc >= mv or rc >= mr:
        flag = f"SWITCH_SESSION_NOW: 已达 {mv} 次看图/{mr} 张抓帧阈值，请立即安全停手并交接换新子会话！"
    elif vc >= mv - 5 or rc >= mr - 10:
        flag = f"APPROACHING_BUDGET: 接近 {mv}/{mr} 阈值，请尽快走到安全停点后交接。"

    size_kb = os.path.getsize(out_path) / 1024.0
    print(
        f"VIEW_FILE: {out_path} | size={im.width}x{im.height} (src {orig_size[0]}x{orig_size[1]}) "
        f"| {size_kb:.0f} KB | view_count={vc}/{mv} raw_count={rc}/{mr} | {flag}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
