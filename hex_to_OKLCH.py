from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from pathlib import Path

BUILD_DIR = Path(r"C:\Users\Arthur\Documents\project\omoit-develop\data\build")


@dataclass(frozen=True)
class ColorOKLCH:
    name: str
    hex_code: str
    role: str  # 무채색 / 기본색 / 강조색 (없으면 자동 추정)
    L: float
    C: float
    H: float


def hex_to_oklch(name: str, hex_code: str, role: str = "") -> ColorOKLCH:
    h = hex_code.strip().lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def to_linear(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    rl, gl, bl = to_linear(r), to_linear(g), to_linear(b)

    l = 0.4122214708 * rl + 0.5363325363 * gl + 0.0514459929 * bl
    m = 0.2119034982 * rl + 0.6806995451 * gl + 0.1073969566 * bl
    s = 0.0883024619 * rl + 0.2817188376 * gl + 0.6299787005 * bl

    l_, m_, s_ = math.cbrt(l), math.cbrt(m), math.cbrt(s)

    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b_ = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_

    C = math.hypot(a, b_)
    H = math.degrees(math.atan2(b_, a)) % 360.0
    if not role:
        role = "무채색" if C < 0.025 else "기본색"
    return ColorOKLCH(name=name, hex_code=hex_code, role=role, L=L, C=C, H=H)


def hue_diff(h1: float, h2: float) -> float:
    d = abs(h1 - h2) % 360.0
    return min(d, 360.0 - d)


def predict_grade_v2(c1: ColorOKLCH, c2: ColorOKLCH) -> tuple[str, str]:
    dL = abs(c1.L - c2.L)
    dH = hue_diff(c1.H, c2.H)

    ach1 = c1.role == "무채색" or c1.C < 0.025
    ach2 = c2.role == "무채색" or c2.C < 0.025
    acc1 = c1.role == "강조색"
    acc2 = c2.role == "강조색"

    # 1. 강조색(포인트) 규칙 — 명도가 비슷할수록 안정, 대비가 클수록 보류
    if acc1 and acc2:
        return "보류", "강조색 중복"
    if acc1 or acc2:
        other_ach = ach2 if acc1 else ach1
        if other_ach:
            if dL <= 0.40:
                return "도전", f"무채색+강조색 톤 동조 (dL={dL:.2f})"
            return "보류", f"무채색+강조색 과대비 (dL={dL:.2f})"
        # 유채색 + 강조색
        if dH > 120 and dL >= 0.30:
            return "보류", f"유채색+강조색 보색·과대비 (dH={dH:.0f}, dL={dL:.2f})"
        if dL <= 0.15 and dH <= 120:
            return "도전", f"유채색+강조색 톤 동조 (dH={dH:.0f}, dL={dL:.2f})"
        return "보류", f"유채색+강조색 부조화 (dH={dH:.0f}, dL={dL:.2f})"

    # 2. 무채색 + 무채색 — 근접 명도만 걸러냄
    if ach1 and ach2:
        if dL < 0.20:
            return "보류", f"무채색끼리 근접 명도 (dL={dL:.2f})"
        return "추천", f"무채색 명도 대비 (dL={dL:.2f})"

    # 3. 무채색 + 기본 유채색 — 기본 추천, 둘 다 극단적으로 어둡거나 밝게 겹칠 때만 도전
    if ach1 or ach2:
        both_dark = c1.L < 0.42 and c2.L < 0.42
        both_bright = c1.L > 0.80 and c2.L > 0.80
        if (both_dark or both_bright) and dL < 0.15:
            return "도전", f"무채색+유채색 명도 겹침 (dL={dL:.2f})"
        return "추천", f"무채색+유채색 안정 (dL={dL:.2f})"

    # 4. 기본 유채색끼리 — 톤온톤 (같은 계열)
    if dH <= 30:
        if dL >= 0.35:
            return "추천", f"톤온톤 충분한 대비 (dH={dH:.0f}, dL={dL:.2f})"
        return "도전", f"동일 계열 약한 대비 (dH={dH:.0f}, dL={dL:.2f})"

    # 5. 기본 유채색끼리 — 다른 계열
    return "도전", f"기본 유채색 조합 (dH={dH:.0f}, dL={dL:.2f})"


def is_valid_hex(val: object) -> bool:
    return isinstance(val, str) and bool(re.fullmatch(r"#?[0-9a-fA-F]{6}", val.strip()))


def extract_colors(data: object, result: dict[str, ColorOKLCH], parent_key: str = "") -> None:
    if isinstance(data, dict):
        hex_candidate = next((v for v in data.values() if is_valid_hex(v)), None)
        if hex_candidate:
            name = data.get("name") or data.get("color_name") or data.get("label") or data.get("id") or parent_key
            # 03_colors.json 내 역할/분류 필드 자동 탐색
            role = ""
            for k in ("role", "group", "category", "type", "분류", "역할"):
                if isinstance(data.get(k), str) and data[k]:
                    role = data[k]
                    break
            if isinstance(name, str) and name:
                result[name] = hex_to_oklch(name, hex_candidate, role)
                return
        for k, v in data.items():
            if is_valid_hex(v):
                result[str(k)] = hex_to_oklch(str(k), v)
            elif isinstance(v, (dict, list)):
                extract_colors(v, result, str(k))
    elif isinstance(data, list):
        for item in data:
            extract_colors(item, result)


def main() -> None:
    colors_raw = json.loads((BUILD_DIR / "03_colors.json").read_text(encoding="utf-8"))
    pairs_raw = json.loads((BUILD_DIR / "03_color_pairs.json").read_text(encoding="utf-8"))

    colors: dict[str, ColorOKLCH] = {}
    extract_colors(colors_raw, colors)

    print("[14색 OKLCH 좌표]")
    for c in colors.values():
        print(f"  {c.name:8s} | {c.hex_code} | role={c.role:4s} | L={c.L:.2f}, C={c.C:.3f}, H={c.H:5.1f}")
    print()

    pair_list = pairs_raw if isinstance(pairs_raw, list) else next((v for v in pairs_raw.values() if isinstance(v, list)), [])
    order = {"추천": 0, "도전": 1, "보류": 2, "금지": 3}
    exact = adjacent = 0
    mismatches = []

    for row in pair_list:
        if not isinstance(row, dict):
            continue
        a = row.get("color_a") or row.get("color1") or row.get("a") or row.get("source")
        b = row.get("color_b") or row.get("color2") or row.get("b") or row.get("target")
        actual = row.get("grade") or row.get("rating") or row.get("level") or row.get("result")
        if a not in colors or b not in colors:
            continue
        pred, reason = predict_grade_v2(colors[a], colors[b])
        if pred == actual:
            exact += 1
        elif abs(order[pred] - order[actual]) == 1:
            adjacent += 1
            mismatches.append((a, b, actual, pred, reason))
        else:
            mismatches.append((a, b, actual, pred, reason))

    total = len(pair_list)
    print(f"총 {total}쌍 | 완전 일치: {exact} ({exact/total:.1%}) | 1단계 이내: {exact+adjacent} ({(exact+adjacent)/total:.1%})")
    print("\n[불일치 목록]")
    for a, b, actual, pred, reason in mismatches:
        gap = abs(order[pred] - order[actual])
        mark = "!!" if gap >= 2 else "  "
        print(f"{mark} {a} + {b}: 정답={actual} / 예측={pred} ({reason})")


if __name__ == "__main__":
    main()