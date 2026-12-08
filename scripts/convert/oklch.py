"""HEX → OKLCH 변환 및 명도(L) Min-Max 정규화 기반 배색 판정 공식 (T-55).

외부 라이브러리 없이 표준 라이브러리(math · dataclasses)만 사용하는 순수 함수 모듈.
scripts/convert/c03.py가 색 목록과 예외 조합표를 03_color_pairs.json으로 전개할 때 쓴다.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, replace

VALID_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


@dataclass(frozen=True)
class ColorOKLCH:
    """팔레트 색 하나 — 원단 HEX와 OKLCH 좌표, 팔레트 내 정규화 명도(L_norm)."""

    name: str
    hex_code: str
    role: str          # 무채색 · 기본색 · 강조색
    L: float           # OKLab 명도 0~1
    C: float           # 채도
    H: float           # 색상각 0~360
    L_norm: float      # 팔레트 Min-Max 정규화 명도 0~1 (T-55)


def is_valid_hex(value: object) -> bool:
    """'#RRGGBB' 형식의 6자리 16진수 색상 문자열인지 확인한다."""
    return isinstance(value, str) and bool(VALID_HEX_RE.fullmatch(value.strip()))


def hex_to_oklch(name: str, hex_code: str, role: str = "") -> ColorOKLCH:
    """HEX 문자열을 Björn Ottosson 표준 OKLCH 좌표로 변환한다 (정규화 전 L_norm=L)."""
    h = hex_code.strip().lstrip("#")
    if len(h) != 6:
        raise ValueError(f"유효하지 않은 HEX 코드: {name} ({hex_code!r})")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))

    def to_linear(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    rl, gl, bl = to_linear(r), to_linear(g), to_linear(b)

    # Linear sRGB -> LMS -> OKLab (Björn Ottosson 표준 행렬)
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
    return ColorOKLCH(
        name=name,
        hex_code=f"#{h.upper()}",
        role=role,
        L=L,
        C=C,
        H=H,
        L_norm=L,
    )


def normalize_palette(colors: list[ColorOKLCH] | tuple[ColorOKLCH, ...]) -> list[ColorOKLCH]:
    """팔레트 내 최소·최대 명도를 기준으로 L을 0.0~1.0으로 Min-Max 정규화한다 (T-55).

    원단 톤 HEX(#1B1C1E~#F5F5F2)에서는 명도 폭이 좁아져 '검정+차콜' 등이 근접 명도로
    오판될 수 있으므로, 공식 계산 직전에 팔레트 상대 명도로 재매핑한다.
    """
    if not colors:
        return []
    l_min = min(c.L for c in colors)
    l_max = max(c.L for c in colors)
    span = l_max - l_min
    return [
        replace(c, L_norm=(c.L - l_min) / span if span > 0 else 0.0)
        for c in colors
    ]


def hue_diff(h1: float, h2: float) -> float:
    """두 색상각(H)의 원형 각도 차이(0~180도)."""
    d = abs(h1 - h2) % 360.0
    return min(d, 360.0 - d)


def predict_grade(c1: ColorOKLCH, c2: ColorOKLCH) -> tuple[str, str]:
    """정규화된 OKLCH 좌표와 색 역할로 두 색 짝의 등급(추천/도전/보류)과 근거를 계산한다 (T-55)."""
    dL = abs(c1.L_norm - c2.L_norm)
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
                return "도전", f"무채색+강조색 톤 동조 (dL_norm={dL:.2f})"
            return "보류", f"무채색+강조색 과대비 (dL_norm={dL:.2f})"
        # 기본 유채색 + 강조색
        if dH > 120 and dL >= 0.30:
            return "보류", f"유채색+강조색 보색·과대비 (dH={dH:.0f}, dL_norm={dL:.2f})"
        if dL <= 0.15 and dH <= 120:
            return "도전", f"유채색+강조색 톤 동조 (dH={dH:.0f}, dL_norm={dL:.2f})"
        return "보류", f"유채색+강조색 부조화 (dH={dH:.0f}, dL_norm={dL:.2f})"

    # 2. 무채색 + 무채색 — 근접 명도(dL_norm < 0.20)만 보류
    if ach1 and ach2:
        if dL < 0.20:
            return "보류", f"무채색끼리 근접 명도 (dL_norm={dL:.2f})"
        return "추천", f"무채색 명도 대비 (dL_norm={dL:.2f})"

    # 3. 무채색 + 기본 유채색 — 기본 추천, 저·고명도 겹침만 도전
    if ach1 or ach2:
        both_dark = c1.L_norm < 0.42 and c2.L_norm < 0.42
        both_bright = c1.L_norm > 0.80 and c2.L_norm > 0.80
        if (both_dark or both_bright) and dL < 0.15:
            return "도전", f"무채색+유채색 명도 겹침 (dL_norm={dL:.2f})"
        return "추천", f"무채색+유채색 안정 (dL_norm={dL:.2f})"

    # 4. 기본 유채색끼리 — 같은 계열(dH <= 30) 톤온톤
    if dH <= 30:
        if dL >= 0.35:
            return "추천", f"톤온톤 충분한 대비 (dH={dH:.0f}, dL_norm={dL:.2f})"
        return "도전", f"동일 계열 약한 대비 (dH={dH:.0f}, dL_norm={dL:.2f})"

    # 5. 기본 유채색끼리 — 다른 계열: 강한 명도 대비(dL_norm >= 0.40)면 추천 승격 (T-55)
    if dL >= 0.40:
        return "추천", f"기본 유채색 명도 대비 (dH={dH:.0f}, dL_norm={dL:.2f})"
    return "도전", f"기본 유채색 조합 (dH={dH:.0f}, dL_norm={dL:.2f})"
