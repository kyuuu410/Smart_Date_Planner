# -*- coding: utf-8 -*-
"""Build the production business plan DOCX for 오늘!뭐해?."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Iterable, Sequence

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "docs"
ASSET_DIR = ROOT / "docs" / "business_plan_assets"
OUT_PATH = OUT_DIR / "ONUL_MWOHAE_BUSINESS_PLAN_2026.docx"

FONT_REGULAR = Path(r"C:\Windows\Fonts\malgun.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\malgunbd.ttf")

NAVY = "12233F"
BLUE = "2E74B5"
MINT = "2CC9B7"
CORAL = "FF7A6B"
YELLOW = "F4C95D"
INK = "1E293B"
GRAY = "64748B"
LIGHT = "F4F7FB"
PALE_BLUE = "EAF2FB"
PALE_MINT = "E8F8F5"
PALE_CORAL = "FFF0ED"
WHITE = "FFFFFF"
GRID = "D8E1EC"

ASSET_ALT = {
    "cover": "오늘!뭐해? 서비스의 코스 경로와 모바일 추천 카드를 표현한 표지 일러스트",
    "loop": "조건 입력, 코스 생성, 선택과 실행, 완주와 기록, 재추천으로 이어지는 서비스 데이터 순환도",
    "journey": "데이트 영감 탐색부터 조립, 합의, 현장, 기록까지 현재 문제와 목표 여정을 비교한 도표",
    "market": "전국 20세에서 39세, 수도권 20세에서 39세, 3년차 7만 MAU 목표를 나타낸 TAM SAM SOM 퍼널",
    "competition": "장소 발견에서 코스 실행, 정적 편집에서 행동 검증 축으로 경쟁 서비스를 배치한 포지셔닝 맵",
    "architecture": "Android 앱, 서비스 API, 데이터 계층, 외부 운영 계층으로 구성한 상용 서비스 목표 아키텍처",
    "roadmap": "증거 확보부터 클로즈드 베타, 지역 출시, 수익 검증, 확장까지 24개월 로드맵",
    "financial": "1년차부터 5년차까지 기준 시나리오의 매출과 영업비용을 비교한 막대그래프",
}


def rgb(hex_value: str) -> tuple[int, int, int]:
    return tuple(int(hex_value[index:index + 2], 16) for index in (0, 2, 4))


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD if bold else FONT_REGULAR
    return ImageFont.truetype(str(path), size=size)


def rounded(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], radius: int,
            fill: str, outline: str | None = None, width: int = 1) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=rgb(fill),
                           outline=rgb(outline) if outline else None, width=width)


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, typeface: ImageFont.FreeTypeFont,
               max_width: int) -> list[str]:
    lines: list[str] = []
    for raw in text.split("\n"):
        if not raw:
            lines.append("")
            continue
        current = ""
        for char in raw:
            trial = current + char
            if draw.textbbox((0, 0), trial, font=typeface)[2] <= max_width or not current:
                current = trial
            else:
                lines.append(current)
                current = char
        if current:
            lines.append(current)
    return lines


def draw_multiline(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str,
                   typeface: ImageFont.FreeTypeFont, color: str, max_width: int,
                   spacing: int = 10, anchor: str | None = None,
                   align: str = "left") -> tuple[int, int]:
    lines = wrap_lines(draw, text, typeface, max_width)
    rendered = "\n".join(lines)
    draw.multiline_text(xy, rendered, font=typeface, fill=rgb(color), spacing=spacing,
                        anchor=anchor, align=align)
    bbox = draw.multiline_textbbox(xy, rendered, font=typeface, spacing=spacing,
                                   anchor=anchor, align=align)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def arrow(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int],
          color: str = BLUE, width: int = 8) -> None:
    draw.line([start, end], fill=rgb(color), width=width)
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    size = 20
    left = (end[0] - size * math.cos(angle - math.pi / 6),
            end[1] - size * math.sin(angle - math.pi / 6))
    right = (end[0] - size * math.cos(angle + math.pi / 6),
             end[1] - size * math.sin(angle + math.pi / 6))
    draw.polygon([end, left, right], fill=rgb(color))


def save_canvas(name: str, size: tuple[int, int], background: str = WHITE) -> tuple[Image.Image, ImageDraw.ImageDraw, Path]:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", size, rgb(background))
    return image, ImageDraw.Draw(image), ASSET_DIR / name


def make_cover() -> Path:
    image, draw, path = save_canvas("cover_hero.png", (1800, 950), NAVY)
    # Soft route field
    for radius, alpha_color in [(340, "18395F"), (240, "1D496E"), (150, "235A78")]:
        draw.ellipse((1180 - radius, 470 - radius, 1180 + radius, 470 + radius), fill=rgb(alpha_color))
    points = [(170, 710), (430, 480), (760, 650), (1080, 320), (1470, 510)]
    for a, b in zip(points, points[1:]):
        draw.line([a, b], fill=rgb(MINT), width=18)
    for idx, (x, y) in enumerate(points):
        draw.ellipse((x - 34, y - 34, x + 34, y + 34), fill=rgb(WHITE))
        draw.ellipse((x - 22, y - 22, x + 22, y + 22), fill=rgb(CORAL if idx in (0, 4) else MINT))
    # Phone
    rounded(draw, (1060, 110, 1505, 830), 55, WHITE)
    rounded(draw, (1095, 170, 1470, 785), 35, LIGHT)
    draw.text((1282, 135), "오늘!뭐해?", font=font(30, True), fill=rgb(NAVY), anchor="mm")
    card_data = [
        (220, "성수 산책 · 전시 · 저녁", MINT),
        (390, "예상 3시간 20분 · 7.4만원", BLUE),
        (560, "최근 30일 42쌍 완주", CORAL),
    ]
    for y, label, accent in card_data:
        rounded(draw, (1135, y, 1430, y + 125), 24, WHITE, GRID, 3)
        draw.ellipse((1165, y + 35, 1215, y + 85), fill=rgb(accent))
        draw_multiline(draw, (1240, y + 62), label, font(24, True), INK, 165, 5, anchor="lm")
    draw_multiline(draw, (130, 130), "조건을 입력하면\n실행 가능한 코스로,", font(64, True), WHITE, 780, 12)
    draw_multiline(draw, (130, 340), "완주 데이터는\n다음 추천의 신뢰로.", font(64, True), MINT, 780, 12)
    draw.text((140, 870), "AI COURSE  ×  VERIFIED PLACES  ×  COMPLETION NETWORK", font=font(24, True), fill=rgb("8FD9D1"))
    image.save(path, quality=95)
    return path


def make_core_loop() -> Path:
    image, draw, path = save_canvas("core_loop.png", (1800, 980), LIGHT)
    draw.text((900, 70), "추천이 콘텐츠가 되고, 콘텐츠가 추천을 개선하는 루프", font=font(46, True), fill=rgb(NAVY), anchor="mm")
    steps = [
        ("1", "조건 입력", "지역·시간·예산·취향"),
        ("2", "코스 생성", "검증 장소 2~3곳과 경로"),
        ("3", "선택·실행", "저장·공유·지도 시작"),
        ("4", "완주·기록", "도착·대체·지출·후기"),
        ("5", "재추천", "완주 확률과 커플 취향 반영"),
    ]
    coords = [(310, 300), (900, 210), (1480, 360), (1270, 760), (510, 760)]
    for index in range(len(coords)):
        arrow(draw, coords[index], coords[(index + 1) % len(coords)], MINT, 12)
    for (num, title, sub), (x, y) in zip(steps, coords):
        rounded(draw, (x - 190, y - 92, x + 190, y + 92), 32, WHITE, GRID, 3)
        draw.ellipse((x - 165, y - 30, x - 95, y + 40), fill=rgb(CORAL if num in ("3", "4") else BLUE))
        draw.text((x - 130, y + 5), num, font=font(30, True), fill=rgb(WHITE), anchor="mm")
        draw.text((x - 65, y - 24), title, font=font(30, True), fill=rgb(NAVY))
        draw_multiline(draw, (x - 65, y + 20), sub, font(20), GRAY, 230, 4)
    rounded(draw, (650, 390, 1150, 615), 40, NAVY)
    draw.text((900, 455), "핵심 데이터 자산", font=font(32, True), fill=rgb(WHITE), anchor="mm")
    draw_multiline(draw, (900, 535), "선택 → 출발 → 도착 → 체류 → 대체 → 완주", font(25, True), MINT, 430, 6, anchor="mm", align="center")
    image.save(path, quality=95)
    return path


def make_customer_journey() -> Path:
    image, draw, path = save_canvas("customer_journey.png", (1800, 930), WHITE)
    draw.text((120, 70), "현재 여정과 목표 여정", font=font(46, True), fill=rgb(NAVY))
    columns = [
        ("1. 영감", "SNS·블로그 탐색", "사진은 많지만 최신성·광고성 판단 부담"),
        ("2. 조립", "지도·예약 앱 왕복", "거리·시간·예산을 사용자가 직접 계산"),
        ("3. 합의", "메신저 링크 공유", "두 사람의 선호 충돌과 결정 피로"),
        ("4. 현장", "휴무·대기 발생", "대체 장소를 다시 검색하며 흐름 단절"),
        ("5. 기록", "사진만 남음", "코스 단위 경험이 다음 사람에게 재사용되지 않음"),
    ]
    for index, (title, current, pain) in enumerate(columns):
        x = 75 + index * 345
        rounded(draw, (x, 170, x + 305, 480), 26, PALE_CORAL if index in (1, 2, 3) else LIGHT, GRID, 2)
        draw.text((x + 24, 205), title, font=font(25, True), fill=rgb(CORAL))
        draw_multiline(draw, (x + 24, 260), current, font(27, True), INK, 260, 5)
        draw_multiline(draw, (x + 24, 335), pain, font(21), GRAY, 260, 7)
    arrow(draw, (150, 580), (1650, 580), MINT, 12)
    rounded(draw, (180, 650, 1620, 825), 34, PALE_MINT, MINT, 3)
    draw.text((240, 705), "오늘!뭐해?", font=font(31, True), fill=rgb(NAVY))
    draw_multiline(draw, (480, 690), "60초 안에 검증 장소 기반 3개 코스 → 공동 선택 → 현장 재계획 → 완주 기록 → 다음 추천 개선", font(29, True), NAVY, 1050, 9)
    image.save(path, quality=95)
    return path


def make_market_funnel() -> Path:
    image, draw, path = save_canvas("market_funnel.png", (1800, 1000), WHITE)
    draw.text((900, 65), "시장 범위: 인구 기반 사용자 풀과 3년 획득 목표", font=font(45, True), fill=rgb(NAVY), anchor="mm")
    levels = [
        (220, 1580, 190, 390, BLUE, "TAM 1,225.9만 명", "전국 20~39세 주민등록인구"),
        (390, 1410, 410, 610, MINT, "SAM 693.0만 명", "서울·경기·인천 20~39세"),
        (620, 1180, 630, 840, CORAL, "SOM 목표 7만 MAU", "3년차 활성 사용자 · SAM의 약 1.0%"),
    ]
    for left, right, top, bottom, color, title, subtitle in levels:
        polygon = [(left, top), (right, top), (right - 100, bottom), (left + 100, bottom)]
        draw.polygon(polygon, fill=rgb(color))
        draw.text(((left + right) // 2, top + 68), title, font=font(40, True), fill=rgb(WHITE), anchor="mm")
        draw.text(((left + right) // 2, top + 133), subtitle, font=font(25), fill=rgb(WHITE), anchor="mm")
    draw_multiline(draw, (900, 935), "주의: TAM·SAM은 ‘사용자 후보 인구’이며 시장매출이 아니다. SOM은 실적이 아니라 내부 획득 목표다.", font(22, True), GRAY, 1500, 4, anchor="mm", align="center")
    image.save(path, quality=95)
    return path


def make_competition() -> Path:
    image, draw, path = save_canvas("competitive_map.png", (1800, 1050), WHITE)
    draw.text((900, 65), "경쟁 포지셔닝: 장소 발견을 넘어 실제 완주까지", font=font(45, True), fill=rgb(NAVY), anchor="mm")
    left, top, right, bottom = 210, 170, 1650, 890
    draw.rectangle((left, top, right, bottom), outline=rgb(GRID), width=3)
    midx, midy = (left + right) // 2, (top + bottom) // 2
    draw.line((midx, top, midx, bottom), fill=rgb(GRID), width=3)
    draw.line((left, midy, right, midy), fill=rgb(GRID), width=3)
    arrow(draw, (left, bottom + 55), (right, bottom + 55), BLUE, 5)
    arrow(draw, (left - 55, bottom), (left - 55, top), BLUE, 5)
    draw.text((left, bottom + 105), "장소 발견", font=font(24, True), fill=rgb(GRAY), anchor="la")
    draw.text((right, bottom + 105), "코스 실행", font=font(24, True), fill=rgb(GRAY), anchor="ra")
    draw.text((left - 115, bottom), "정적·편집", font=font(24, True), fill=rgb(GRAY), anchor="mm")
    draw.text((left - 115, top), "행동 검증", font=font(24, True), fill=rgb(GRAY), anchor="mm")
    draw.text((midx - 330, top + 45), "발견·영감", font=font(25, True), fill=rgb(BLUE), anchor="mm")
    draw.text((midx + 350, top + 45), "실행·학습", font=font(25, True), fill=rgb(BLUE), anchor="mm")
    services = [
        ("Instagram·블로그", 410, 640, GRAY),
        ("데이트립", 535, 420, BLUE),
        ("네이버·카카오맵", 980, 520, BLUE),
        ("데이트팝", 1110, 390, CORAL),
        ("Cupple·Cobble", 1280, 610, YELLOW),
        ("오늘!뭐해? 목표", 1430, 245, MINT),
    ]
    for label, x, y, color in services:
        radius = 35 if "오늘" not in label else 48
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=rgb(color), outline=rgb(WHITE), width=5)
        draw.text((x, y + radius + 32), label, font=font(23, True), fill=rgb(NAVY if "오늘" in label else INK), anchor="mm")
    draw_multiline(draw, (900, 995), "정성적 전략 판단. ‘AI 추천’ 자체가 아니라 완주·대체·지출 데이터와 현장 재계획을 우위로 삼는다.", font(22, True), GRAY, 1500, 4, anchor="mm", align="center")
    image.save(path, quality=95)
    return path


def make_architecture() -> Path:
    image, draw, path = save_canvas("architecture.png", (1800, 1120), LIGHT)
    draw.text((900, 60), "상용 서비스 목표 아키텍처", font=font(45, True), fill=rgb(NAVY), anchor="mm")
    layers = [
        (130, 160, 1670, 300, NAVY, "Android 앱", ["Compose UI", "공동 프로필", "코스·지도", "피드·알림"]),
        (130, 350, 1670, 520, BLUE, "서비스 API", ["인증·권한", "코스 엔진", "장소·경로", "UGC·모더레이션", "결제·파트너"]),
        (130, 570, 1670, 740, MINT, "데이터 계층", ["PostgreSQL/PostGIS", "Object Storage", "Cache/Queue", "Course Graph", "Analytics Events"]),
        (130, 790, 1670, 960, CORAL, "외부·운영", ["LLM Gateway", "지도·검색·날씨", "FCM", "관측·오류", "관리자 콘솔"]),
    ]
    for x1, y1, x2, y2, color, title, items in layers:
        rounded(draw, (x1, y1, x2, y2), 30, WHITE, color, 4)
        rounded(draw, (x1, y1, x1 + 290, y2), 30, color)
        draw.text((x1 + 145, (y1 + y2) // 2), title, font=font(31, True), fill=rgb(WHITE), anchor="mm")
        available = x2 - (x1 + 340)
        item_width = available // len(items)
        for index, item in enumerate(items):
            cx = x1 + 340 + index * item_width + item_width // 2
            rounded(draw, (cx - item_width // 2 + 10, y1 + 38, cx + item_width // 2 - 10, y2 - 38), 20, LIGHT)
            draw_multiline(draw, (cx, (y1 + y2) // 2), item, font(23, True), INK, item_width - 40, 5, anchor="mm", align="center")
    draw_multiline(draw, (900, 1040), "핵심 원칙: 모델 종속 최소화 · 개인정보 최소수집 · 추천/광고 분리 · 실패 시 검증된 큐레이션으로 폴백", font(24, True), NAVY, 1500, 5, anchor="mm", align="center")
    image.save(path, quality=95)
    return path


def make_roadmap() -> Path:
    image, draw, path = save_canvas("roadmap.png", (1800, 980), WHITE)
    draw.text((900, 60), "검증 게이트 기반 24개월 로드맵", font=font(45, True), fill=rgb(NAVY), anchor="mm")
    phases = [
        ("0–3개월", "증거 확보", "30명 문제 인터뷰\n10명 사용성 테스트\n장소·경로 정확도 기준 확정", BLUE),
        ("4–7개월", "Closed Beta", "Android 핵심경로\n4개 상권·1,000명\n추천→지도 시작 계측", MINT),
        ("8–12개월", "지역 출시", "UGC·신고·차단\n파트너 50곳\n10,000 MAU", CORAL),
        ("13–18개월", "수익 검증", "프리미엄·제휴 예약\n공동 프로필·재계획\nD30·유료전환 검증", YELLOW),
        ("19–24개월", "확장", "수도권 확장\n코스 번들 거래\n완주 데이터 고도화", NAVY),
    ]
    y = 500
    draw.line((120, y, 1680, y), fill=rgb(GRID), width=12)
    for index, (period, title, body, color) in enumerate(phases):
        x = 170 + index * 365
        draw.ellipse((x - 32, y - 32, x + 32, y + 32), fill=rgb(color), outline=rgb(WHITE), width=5)
        top = 150 if index % 2 == 0 else 585
        bottom = 440 if index % 2 == 0 else 875
        rounded(draw, (x - 145, top, x + 145, bottom), 28, LIGHT, color, 3)
        draw.text((x, top + 45), period, font=font(24, True), fill=rgb(color), anchor="mm")
        draw.text((x, top + 95), title, font=font(29, True), fill=rgb(NAVY), anchor="mm")
        draw_multiline(draw, (x, top + 180), body, font(20), INK, 245, 9, anchor="mm", align="center")
        line_end = top + 290 if index % 2 == 0 else top
        draw.line((x, y - 35 if index % 2 == 0 else y + 35, x, line_end), fill=rgb(color), width=4)
    draw_multiline(draw, (900, 940), "각 단계는 일정이 아니라 지표 통과로 종료한다. 미달 시 상권·타깃·가치제안을 먼저 수정한다.", font(22, True), GRAY, 1500, 4, anchor="mm", align="center")
    image.save(path, quality=95)
    return path


def make_financial() -> Path:
    image, draw, path = save_canvas("financial.png", (1800, 1050), WHITE)
    draw.text((900, 60), "5개년 기준 시나리오: 매출과 영업비용", font=font(45, True), fill=rgb(NAVY), anchor="mm")
    years = ["1년차", "2년차", "3년차", "4년차", "5년차"]
    revenue = [26, 163, 419, 973, 2003]
    cost = [380, 600, 780, 1000, 1350]
    maximum = 2200
    left, top, bottom = 200, 180, 830
    chart_width = 1350
    draw.line((left, bottom, left + chart_width, bottom), fill=rgb(GRID), width=4)
    draw.line((left, top, left, bottom), fill=rgb(GRID), width=4)
    for tick in range(0, 2400, 400):
        y = bottom - int((tick / maximum) * (bottom - top))
        draw.line((left, y, left + chart_width, y), fill=rgb("E9EEF4"), width=2)
        draw.text((left - 30, y), str(tick), font=font(20), fill=rgb(GRAY), anchor="rm")
    group_width = chart_width // 5
    bar_width = 72
    for index, year in enumerate(years):
        center = left + group_width * index + group_width // 2
        for offset, value, color, label in [(-43, revenue[index], MINT, "매출"), (43, cost[index], BLUE, "비용")]:
            height = int((value / maximum) * (bottom - top))
            x1, x2 = center + offset - bar_width // 2, center + offset + bar_width // 2
            draw.rounded_rectangle((x1, bottom - height, x2, bottom), radius=18, fill=rgb(color))
            draw.text((center + offset, bottom - height - 25), f"{value:,}", font=font(23, True), fill=rgb(INK), anchor="mm")
        draw.text((center, bottom + 50), year, font=font(25, True), fill=rgb(NAVY), anchor="mm")
    rounded(draw, (1240, 130, 1620, 235), 20, PALE_MINT)
    draw.ellipse((1280, 165, 1320, 205), fill=rgb(MINT))
    draw.text((1340, 185), "매출", font=font(23, True), fill=rgb(INK), anchor="lm")
    draw.ellipse((1450, 165, 1490, 205), fill=rgb(BLUE))
    draw.text((1510, 185), "비용", font=font(23, True), fill=rgb(INK), anchor="lm")
    rounded(draw, (210, 895, 1590, 995), 25, PALE_CORAL, CORAL, 2)
    draw_multiline(draw, (900, 945), "단위: 백만원 · 내부 가정일 뿐 확정 예측이 아님 · 기준 시나리오의 손익분기는 5년차이며 후속 자금조달이 필요", font(21, True), INK, 1320, 5, anchor="mm", align="center")
    image.save(path, quality=95)
    return path


def build_assets() -> dict[str, Path]:
    return {
        "cover": make_cover(),
        "loop": make_core_loop(),
        "journey": make_customer_journey(),
        "market": make_market_funnel(),
        "competition": make_competition(),
        "architecture": make_architecture(),
        "roadmap": make_roadmap(),
        "financial": make_financial(),
    }


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_width(cell, width_dxa: int) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(width_dxa))
    tc_w.set(qn("w:type"), "dxa")


def configure_table(table, widths: Sequence[int], header: bool = True) -> None:
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table_pr = table._tbl.tblPr
    layout = table_pr.find(qn("w:tblLayout"))
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        table_pr.append(layout)
    layout.set(qn("w:type"), "fixed")
    tbl_w = table_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        table_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = table_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        table_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), "110")
    tbl_ind.set(qn("w:type"), "dxa")
    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        grid_col = OxmlElement("w:gridCol")
        grid_col.set(qn("w:w"), str(width))
        grid.append(grid_col)
    for row_index, row in enumerate(table.rows):
        tr_pr = row._tr.get_or_add_trPr()
        cant_split = OxmlElement("w:cantSplit")
        tr_pr.append(cant_split)
        if header and row_index == 0:
            tbl_header = OxmlElement("w:tblHeader")
            tr_pr.append(tbl_header)
        for index, cell in enumerate(row.cells):
            set_cell_width(cell, widths[index])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tc_pr = cell._tc.get_or_add_tcPr()
            mar = tc_pr.find(qn("w:tcMar"))
            if mar is None:
                mar = OxmlElement("w:tcMar")
                tc_pr.append(mar)
            for edge, value in (("top", 90), ("bottom", 90), ("start", 110), ("end", 110)):
                node = OxmlElement(f"w:{edge}")
                node.set(qn("w:w"), str(value))
                node.set(qn("w:type"), "dxa")
                mar.append(node)
    if header:
        for cell in table.rows[0].cells:
            set_cell_shading(cell, NAVY)
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.color.rgb = RGBColor.from_string(WHITE)
                    run.bold = True


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_run_font(run, size: float | None = None, bold: bool | None = None,
                 color: str | None = None) -> None:
    run.font.name = "Malgun Gothic"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def set_paragraph_spacing(paragraph, before: float = 0, after: float = 7,
                          line: float = 1.28, keep_with_next: bool = False) -> None:
    fmt = paragraph.paragraph_format
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    fmt.line_spacing = line
    fmt.keep_with_next = keep_with_next


def add_hyperlink(paragraph, text: str, url: str, color: str = BLUE) -> None:
    part = paragraph.part
    rel_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), rel_id)
    run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")
    r_style = OxmlElement("w:rStyle")
    r_style.set(qn("w:val"), "Hyperlink")
    r_pr.append(r_style)
    color_node = OxmlElement("w:color")
    color_node.set(qn("w:val"), color)
    r_pr.append(color_node)
    run.append(r_pr)
    text_node = OxmlElement("w:t")
    text_node.text = text
    run.append(text_node)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("오늘!뭐해? 사업기획서  ·  ")
    set_run_font(run, 8.5, False, GRAY)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instr, separate, end])


def set_picture_alt(inline_shape, description: str) -> None:
    doc_pr = inline_shape._inline.docPr
    doc_pr.set("descr", description)
    doc_pr.set("title", description)


def add_numbering_definitions(document: Document) -> tuple[int, int, int]:
    root = document.part.numbering_part.element
    existing_abs = [int(node.get(qn("w:abstractNumId"))) for node in root.findall(qn("w:abstractNum"))]
    existing_num = [int(node.get(qn("w:numId"))) for node in root.findall(qn("w:num"))]
    next_abs = max(existing_abs or [0]) + 1
    next_num = max(existing_num or [0]) + 1

    def create(fmt: str, text_value: str, abs_id: int, num_id: int):
        abstract = OxmlElement("w:abstractNum")
        abstract.set(qn("w:abstractNumId"), str(abs_id))
        multi = OxmlElement("w:multiLevelType")
        multi.set(qn("w:val"), "multilevel")
        abstract.append(multi)
        for level in range(3):
            lvl = OxmlElement("w:lvl")
            lvl.set(qn("w:ilvl"), str(level))
            start = OxmlElement("w:start")
            start.set(qn("w:val"), "1")
            num_fmt = OxmlElement("w:numFmt")
            num_fmt.set(qn("w:val"), fmt)
            lvl_text = OxmlElement("w:lvlText")
            lvl_text.set(qn("w:val"), text_value if fmt == "bullet" else f"%{level + 1}.")
            suff = OxmlElement("w:suff")
            suff.set(qn("w:val"), "space")
            p_pr = OxmlElement("w:pPr")
            ind = OxmlElement("w:ind")
            ind.set(qn("w:left"), str(420 + level * 360))
            ind.set(qn("w:hanging"), "220")
            p_pr.append(ind)
            lvl.extend([start, num_fmt, lvl_text, suff, p_pr])
            if fmt == "bullet":
                r_pr = OxmlElement("w:rPr")
                fonts = OxmlElement("w:rFonts")
                fonts.set(qn("w:ascii"), "Arial")
                fonts.set(qn("w:hAnsi"), "Arial")
                r_pr.append(fonts)
                lvl.append(r_pr)
            abstract.append(lvl)
        num = OxmlElement("w:num")
        num.set(qn("w:numId"), str(num_id))
        abstract_id = OxmlElement("w:abstractNumId")
        abstract_id.set(qn("w:val"), str(abs_id))
        num.append(abstract_id)
        return abstract, num

    bullet_abstract, bullet_num = create("bullet", "•", next_abs, next_num)
    decimal_abstract, decimal_num = create("decimal", "%1.", next_abs + 1, next_num + 1)
    # Word requires every abstractNum before the first num element. Appending an
    # abstract definition after an existing num can make Word repair the file and
    # silently map bullets to decimal numbering.
    first_num_index = next(
        (index for index, child in enumerate(root) if child.tag == qn("w:num")),
        len(root),
    )
    root.insert(first_num_index, bullet_abstract)
    root.insert(first_num_index + 1, decimal_abstract)
    root.append(bullet_num)
    root.append(decimal_num)
    return next_num, next_num + 1, next_abs + 1


def add_numbering_instance(document: Document, abstract_id: int) -> int:
    root = document.part.numbering_part.element
    existing_num = [int(node.get(qn("w:numId"))) for node in root.findall(qn("w:num"))]
    num_id = max(existing_num or [0]) + 1
    num = OxmlElement("w:num")
    num.set(qn("w:numId"), str(num_id))
    abstract = OxmlElement("w:abstractNumId")
    abstract.set(qn("w:val"), str(abstract_id))
    num.append(abstract)
    level_override = OxmlElement("w:lvlOverride")
    level_override.set(qn("w:ilvl"), "0")
    start_override = OxmlElement("w:startOverride")
    start_override.set(qn("w:val"), "1")
    level_override.append(start_override)
    num.append(level_override)
    root.append(num)
    return num_id


def apply_numbering(paragraph, num_id: int, level: int = 0) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    num_pr = p_pr.find(qn("w:numPr"))
    if num_pr is None:
        num_pr = OxmlElement("w:numPr")
        p_pr.append(num_pr)
    ilvl = OxmlElement("w:ilvl")
    ilvl.set(qn("w:val"), str(level))
    num_id_node = OxmlElement("w:numId")
    num_id_node.set(qn("w:val"), str(num_id))
    num_pr.extend([ilvl, num_id_node])


class PlanWriter:
    def __init__(self, document: Document, assets: dict[str, Path]):
        self.doc = document
        self.assets = assets
        self.bullet_id, self.number_id, self.number_abstract_id = add_numbering_definitions(document)

    def reset_numbering(self) -> None:
        self.number_id = add_numbering_instance(self.doc, self.number_abstract_id)

    def h1(self, text: str, subtitle: str | None = None) -> None:
        p = self.doc.add_paragraph(style="Heading 1")
        p.paragraph_format.page_break_before = False
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        set_run_font(run, 17, True, BLUE)
        if subtitle:
            sub = self.doc.add_paragraph()
            sub.paragraph_format.keep_with_next = True
            r = sub.add_run(subtitle)
            set_run_font(r, 10.5, False, GRAY)
            set_paragraph_spacing(sub, 0, 12, 1.15, True)

    def h2(self, text: str) -> None:
        p = self.doc.add_paragraph(style="Heading 2")
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        set_run_font(run, 13.5, True, BLUE)

    def h3(self, text: str) -> None:
        p = self.doc.add_paragraph(style="Heading 3")
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        set_run_font(run, 11.5, True, NAVY)

    def body(self, text: str, bold_prefix: str | None = None, after: float = 7) -> None:
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        set_paragraph_spacing(p, 0, after, 1.28)
        if bold_prefix and text.startswith(bold_prefix):
            first = p.add_run(bold_prefix)
            set_run_font(first, 10.5, True, INK)
            rest = p.add_run(text[len(bold_prefix):])
            set_run_font(rest, 10.5, False, INK)
        else:
            run = p.add_run(text)
            set_run_font(run, 10.5, False, INK)

    def bullet(self, text: str, level: int = 0) -> None:
        p = self.doc.add_paragraph()
        apply_numbering(p, self.bullet_id, level)
        set_paragraph_spacing(p, 0, 4, 1.18)
        run = p.add_run(text)
        set_run_font(run, 10.2, False, INK)

    def numbered(self, text: str, level: int = 0) -> None:
        p = self.doc.add_paragraph()
        apply_numbering(p, self.number_id, level)
        set_paragraph_spacing(p, 0, 4, 1.18)
        run = p.add_run(text)
        set_run_font(run, 10.2, False, INK)

    def callout(self, title: str, text: str, fill: str = PALE_BLUE, accent: str = BLUE) -> None:
        table = self.doc.add_table(rows=1, cols=2)
        configure_table(table, [1650, 7470], header=False)
        set_cell_shading(table.cell(0, 0), accent)
        set_cell_shading(table.cell(0, 1), fill)
        left = table.cell(0, 0).paragraphs[0]
        left.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = left.add_run(title)
        set_run_font(r, 8.6, True, WHITE)
        right = table.cell(0, 1).paragraphs[0]
        set_paragraph_spacing(right, 0, 0, 1.2)
        r = right.add_run(text)
        set_run_font(r, 10, True, INK)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(1)

    def table(self, headers: Sequence[str], rows: Sequence[Sequence[str]], widths: Sequence[int],
              header_fill: str = NAVY, compact: bool = False) -> None:
        table = self.doc.add_table(rows=1, cols=len(headers))
        table.style = "Table Grid"
        for index, value in enumerate(headers):
            p = table.rows[0].cells[index].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_paragraph_spacing(p, 0, 0, 1.1)
            r = p.add_run(value)
            set_run_font(r, 9.2 if compact else 9.7, True, WHITE)
            set_cell_shading(table.rows[0].cells[index], header_fill)
        for row_index, row_data in enumerate(rows):
            cells = table.add_row().cells
            for col_index, value in enumerate(row_data):
                p = cells[col_index].paragraphs[0]
                set_paragraph_spacing(p, 0, 0, 1.12 if compact else 1.18)
                r = p.add_run(str(value))
                set_run_font(r, 8.8 if compact else 9.4, col_index == 0, INK)
                if row_index % 2 == 1:
                    set_cell_shading(cells[col_index], "F8FAFC")
        configure_table(table, widths, header=True)
        for cell in table.rows[0].cells:
            set_cell_shading(cell, header_fill)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(1)

    def picture(self, key: str, width_cm: float = 16.6) -> None:
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(8)
        shape = p.add_run().add_picture(str(self.assets[key]), width=Cm(width_cm))
        set_picture_alt(shape, ASSET_ALT[key])

    def page(self) -> None:
        # Keep the plan compact: major headings use keep-with-next and flow
        # naturally instead of forcing half-empty continuation pages.
        return


def configure_document(document: Document) -> None:
    section = document.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(1.9)
    section.bottom_margin = Cm(1.8)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)
    section.header_distance = Cm(0.9)
    section.footer_distance = Cm(0.8)
    section.different_first_page_header_footer = True

    properties = document.core_properties
    properties.author = "오늘!뭐해? 사업기획팀"
    properties.last_modified_by = "오늘!뭐해? 사업기획팀"
    properties.title = "오늘!뭐해? AI 데이트 코스 실행·검증 네트워크 사업기획서"
    properties.subject = "SBA 전통형·PSST·12개 핵심 질문 기반 사업기획"
    properties.keywords = "데이트 코스, AI 추천, 완주 데이터, Android, 사업계획서"
    properties.comments = "2026년 7월 16일 기준 검증형 사업기획서"

    styles = document.styles
    normal = styles["Normal"]
    normal.font.name = "Malgun Gothic"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor.from_string(INK)
    normal.paragraph_format.space_after = Pt(7)
    normal.paragraph_format.line_spacing = 1.28

    for style_name, size, color, before, after in [
        ("Heading 1", 17, BLUE, 16, 10),
        ("Heading 2", 13.5, BLUE, 11, 6),
        ("Heading 3", 11.5, NAVY, 8, 4),
    ]:
        style = styles[style_name]
        style.font.name = "Malgun Gothic"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    header = section.header
    p = header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("오늘!뭐해?  |  DATE EXECUTION NETWORK")
    set_run_font(r, 8.5, True, GRAY)
    add_page_number(section.footer.paragraphs[0])


def add_cover(document: Document, assets: dict[str, Path]) -> None:
    p = document.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("오늘!뭐해?")
    set_run_font(r, 29, True, NAVY)
    p = document.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(7)
    r = p.add_run("AI 데이트 코스 실행·검증 네트워크 사업기획서")
    set_run_font(r, 17, True, BLUE)
    p = document.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run("조건 기반 코스 생성에서 현장 실행, 완주 데이터, 커뮤니티 재추천까지")
    set_run_font(r, 10.5, False, GRAY)
    img = document.add_paragraph()
    img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    img.paragraph_format.space_after = Pt(11)
    shape = img.add_run().add_picture(str(assets["cover"]), width=Cm(16.8))
    set_picture_alt(shape, ASSET_ALT["cover"])
    meta = document.add_table(rows=1, cols=3)
    configure_table(meta, [3040, 3040, 3040], header=False)
    values = [("문서 기준일", "2026.07.16"), ("문서 상태", "검증형 사업기획 v1.0"), ("대상", "Android 우선 · 수도권 초기")]
    for index, (label, value) in enumerate(values):
        cell = meta.cell(0, index)
        set_cell_shading(cell, LIGHT)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(label + "\n")
        set_run_font(r, 8.2, True, GRAY)
        r = p.add_run(value)
        set_run_font(r, 9.5, True, NAVY)
    note = document.add_paragraph()
    note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_paragraph_spacing(note, 7, 0, 1.1)
    r = note.add_run("본 문서의 시장·수익·KPI 수치는 출처가 있는 사실, 내부 목표, 검증 전 가정을 구분해 표기했다.")
    set_run_font(r, 8.5, False, GRAY)


def add_contents(writer: PlanWriter) -> None:
    writer.h1("문서 안내", "보편적 사업계획서 구조에 국내 PSST와 12개 핵심 질문을 결합했다.")
    writer.callout("형식", "SBA 전통형 사업계획서의 9개 영역을 기본 골격으로 사용하고, 국내 창업평가의 PSST(Problem–Solution–Scale-up–Team) 논리를 겹쳐 구성했다. 12개 질문은 문서 말미에서 누락 여부를 다시 검수한다.")
    writer.table(
        ["구성", "핵심 내용", "검증 질문"],
        [
            ("0–2. 개요·문제", "아이템, 고객 구조, 문제 크기", "뭐 해? / 내가 왜 사?"),
            ("3–5. 해결·시장·경쟁", "제품, 가치, 시장, 차별", "뭐가 더 좋아? / 왜 너에게 사? / 왜 지금?"),
            ("6–8. BM·GTM·운영", "수익, 재구매, 획득·신뢰", "돈 되니? / 왜 또 사?"),
            ("9–11. 기술·로드맵·팀", "상용화 구조, 실행 게이트, 역량", "어떻게 할 거니? / 잘하니? / 왜 당신?"),
            ("12–14. 재무·투자·위험", "3개년 가정, 필요재원, 회수 논리", "왜 투자해? / 그 가치가 얼마?"),
            ("부록", "12문항 점수표, 증거 장부, 출처", "모든 질문 재검수"),
        ],
        [1800, 4600, 2720],
    )
    writer.h2("읽는 법: 다섯 가지 증거 태그")
    writer.table(
        ["태그", "의미", "문서 내 처리"],
        [
            ("[사실]", "공식·1차 자료로 확인", "출처 번호 병기"),
            ("[내부]", "현재 코드·기획문서에서 확인", "구현 범위와 한계 병기"),
            ("[가정]", "사업모델 계산을 위한 입력값", "민감도와 검증기한 병기"),
            ("[목표]", "향후 달성하려는 운영 기준", "단계별 게이트로 관리"),
            ("[미확인]", "창업자·고객 증거 등 입력 부족", "제출 전 필수 보완"),
        ],
        [1500, 3500, 4120],
    )
    writer.callout("한계", "본 문서는 공통 사업기획서다. 특정 정부지원사업이나 투자기관에 제출할 때는 해당 기관의 최신 지정 양식·분량·증빙 요구에 맞춰 재편집해야 한다.", PALE_CORAL, CORAL)


def build_document() -> Path:
    assets = build_assets()
    document = Document()
    configure_document(document)
    add_cover(document, assets)
    document.add_page_break()
    writer = PlanWriter(document, assets)

    add_contents(writer)
    writer.page()

    # 0. Executive summary
    writer.h1("0. Executive Summary", "데이트 아이디어를 ‘실제로 끝나는 코스’로 바꾸는 실행 플랫폼")
    writer.callout("한 문장", "오늘!뭐해?는 두 사람의 지역·시간·예산·취향을 받아 검증된 장소로 데이트 코스를 만들고, 이동 중 변수를 재계획하며, 실제 완주 데이터를 다음 추천에 반영하는 Android 우선 서비스다.", PALE_MINT, MINT)
    writer.body("현재 데이트 계획은 SNS·블로그에서 영감을 찾고, 지도·예약 앱에서 장소를 재확인한 뒤, 메신저로 합의하는 여러 단계로 분절돼 있다. 장소가 예뻐 보여도 영업 여부·이동시간·예산·대기 변수를 사용자가 다시 계산해야 한다. 오늘!뭐해?는 이 탐색·조립·합의·실행·기록을 한 코스 단위로 연결한다.")
    writer.table(
        ["사업 핵심", "계획"],
        [
            ("초기 고객", "[가정] 수도권 24–34세, 월 2회 이상 데이트, 계획에 20분 이상 쓰는 Android 이용자"),
            ("핵심 가치", "[목표] 60초 내 3개 코스, 장소 검증률 95%+, 계획시간 50%+ 단축"),
            ("수익", "프리미엄 구독 + 예약·제휴 중개 + 명확히 표시된 B2B 캠페인"),
            ("진입", "성수·연남/홍대·강남·잠실 4개 상권에서 코스 완주 데이터 우선 확보"),
            ("핵심 자산", "장소 리뷰가 아니라 선택→출발→도착→대체→완주→실제 지출의 코스 행동 데이터"),
            ("North Star", "월간 완주 코스 수(Monthly Completed Courses)"),
        ],
        [2050, 7070],
    )
    writer.h2("투자·지원 타당성 요약")
    writer.bullet("왜 지금: AI 코스 생성 기능은 빠르게 범용화되는 반면, 한국 로컬 장소의 최신성·실행 가능성과 완주 데이터는 아직 분절돼 있다.")
    writer.bullet("왜 이 모델: 무료 추천으로 수요를 모으고, 반복 사용 기능·거래·파트너 도구로 수익원을 분산한다.")
    writer.bullet("가장 큰 리스크: 고객 지불의사·D30 잔존·창업팀 역량이 아직 증명되지 않았다. 12개월 내 행동 데이터로 통과 여부를 판단한다.")
    writer.callout("현재 판정", "아이템·제품 방향은 명확하지만, 고객 인터뷰·유료전환·완주 데이터·팀 이력은 아직 미확인이다. 따라서 지금은 ‘투자 확정안’이 아니라 증거 확보 순서가 설계된 사업계획 단계다.", PALE_CORAL, CORAL)
    writer.page()

    # Problem
    writer.h1("1. 문제 인식", "정보 부족이 아니라 실행 가능한 한 묶음이 없다는 문제")
    writer.picture("journey", 16.7)
    writer.h2("고객이 치르는 세 가지 비용")
    writer.table(
        ["비용", "현재 행동", "검증할 지표"],
        [
            ("시간 비용", "SNS·블로그·지도·예약 앱을 왕복하며 후보를 조립", "계획 소요시간, 앱 전환 횟수"),
            ("결정 비용", "두 사람의 취향·예산·동선을 메신저로 조율", "합의까지 후보 수, 포기율"),
            ("실행 실패", "휴무·대기·교통·날씨로 현장에서 재검색", "장소 대체율, 코스 중단률, 예산 오차"),
        ],
        [1900, 4600, 2620],
    )
    writer.body("[미확인] 위 문제의 빈도와 손실 규모는 아직 실제 고객 표본으로 검증되지 않았다. 첫 3개월에 타깃 30명 인터뷰, 최근 데이트 계획 화면회상, 10명 사용성 테스트로 ‘말’이 아니라 실제 탐색시간·앱 이동·포기 행동을 측정한다.")
    writer.h2("현재 대안의 한계")
    writer.bullet("Instagram·블로그: 영감과 사진은 풍부하지만 정보가 비정형이고 광고성·최신성을 다시 판단해야 한다.")
    writer.bullet("네이버지도·카카오맵: 장소와 경로는 강하지만 여러 장소를 두 사람 조건에 맞는 코스로 조립하는 책임은 사용자에게 남는다.")
    writer.bullet("데이트 특화 앱: 큐레이션·할인·후기는 제공하지만 실시간 조건 생성과 완주 기반 재계획이 공식 기능에서 뚜렷하지 않다.")
    writer.callout("문제 정의", "“갈 곳이 없다”가 아니라 “두 사람 조건에 맞는 장소들을 실제 시간·거리·예산 안에 실행 가능한 순서로 확정하기 어렵다.”")
    writer.page()

    # Customer
    writer.h1("2. 목표 고객과 구매 구조", "Customer·User·Payer·Key Man을 분리한다")
    writer.table(
        ["역할", "초기 B2C", "원하는 결과", "사업 메시지"],
        [
            ("User", "데이트를 함께 하는 두 사람", "적은 탐색, 취향 합의, 즐거운 실행", "둘 다 만족할 코스"),
            ("Customer", "주로 계획을 주도하는 파트너", "결정시간 절감, 실패위험 감소", "오늘 바로 정해주는 실행안"),
            ("Payer", "프리미엄을 결제하는 한 명 또는 커플", "반복 가치와 가격 정당성", "공동 프로필·재계획·기록"),
            ("Key Man", "후보를 거절·승인하는 상대 파트너", "취향·제약이 반영된 선택권", "3개 안에서 함께 고르기"),
            ("Later B2B", "데이트 장소 사업자·마케팅 책임자", "검증된 방문·예약·재방문", "노출이 아니라 실행 성과"),
        ],
        [1450, 2200, 2700, 2770],
    )
    writer.h2("초기 ICP 가설 — 인터뷰 대상 선별 기준")
    writer.table(
        ["기준", "정의", "선정 이유"],
        [
            ("연령·지역", "[가정] 24–34세, 서울·경기 거주/데이트", "모바일 친화성과 초기 상권 밀도"),
            ("행동", "최근 3개월 월 2회+ 데이트", "문제가 반복되어 재사용 검증 가능"),
            ("현재 비용", "매번 20분+ 또는 3개+ 앱/채널 탐색", "시간 절감 가치 측정 가능"),
            ("지출", "2인 1회 5만원+", "예약·구독·파트너 경제성 검증 가능"),
            ("기기", "Android 주사용", "초기 제품 범위와 일치"),
        ],
        [1700, 3850, 3570],
    )
    writer.h2("핵심 Job-to-be-Done")
    writer.callout("상황", "“오늘/이번 주말 데이트를 정해야 하지만 둘 다 검색에 시간을 쓰기 싫고, 실패하지 않는 선택을 빠르게 합의하고 싶다.”", PALE_MINT, MINT)
    writer.body("타깃팅의 목적은 ‘모든 커플’을 포괄하는 것이 아니라, 반복 문제가 크고 접근 가능하며 실행 행동을 측정할 한 집단을 먼저 고르는 것이다. 18세 미만은 초기 대상에서 제외하고, 위치·사진·관계 데이터의 보호 기준을 성인 서비스 수준으로 설계한다.")
    writer.page()

    # Solution
    writer.h1("3. 해결방안과 서비스", "AI 추천 앱이 아니라 추천–실행–검증이 닫히는 코스 네트워크")
    writer.picture("loop", 16.7)
    writer.h2("고객 약속과 제품 범위")
    writer.table(
        ["모듈", "고객 기능", "사업상 역할"],
        [
            ("조건 입력", "지역·날짜·시간·예산·분위기·음식·교통·두 사람 선호", "추천 실패 원인 구조화"),
            ("3개 코스", "장소 2–3곳, 순서, 이동, 비용, 추천 이유, 주의사항", "결정 피로 축소"),
            ("실행 지도", "저장·공유·길찾기·휴무/대기 시 대체", "선택을 실제 출발로 전환"),
            ("완주 기록", "도착·대체·실제 지출·사진·후기", "신뢰·추천 학습 데이터"),
            ("코스 피드", "완주 코스 팔로우·좋아요·댓글·북마크", "UGC 확산과 재사용"),
            ("공동 프로필", "좋아요/거절/제약/기념일·과거 코스", "재구매·전환비용 형성"),
        ],
        [1450, 4700, 2970],
    )
    writer.h2("첫 구매·재구매·전환 이유")
    writer.table(
        ["질문", "답변", "검증법"],
        [
            ("왜 사?", "지금 실행할 수 있는 코스를 빠르게 합의하고 계획시간을 줄인다.", "계획시간·선택률·지도 시작률"),
            ("왜 또 사?", "공동 취향·기록이 쌓이고 날씨·기념일·현장 변수에 계속 대응한다.", "D30·월 완주 횟수·프리미엄 유지"),
            ("왜 우리?", "최근 완주·대체·지출 데이터로 검증 강도를 표시하고 즉시 재계획한다.", "경쟁 대안 A/B·완주율·추천 신뢰"),
        ],
        [1600, 4850, 2670],
    )
    writer.callout("제품 원칙", "광고비를 낸 장소가 유기적 추천 상단을 차지하지 않도록 추천과 스폰서 슬롯을 분리하고, AI 생성·방문 횟수·최근 완주·영업 재확인 시점·광고 포함 여부를 표시한다.", PALE_CORAL, CORAL)
    writer.page()

    # AI/data
    writer.h1("4. AI·데이터 품질 설계", "생성 품질보다 실행 가능성과 실패 통제를 우선한다")
    writer.h2("입력·출력 계약")
    writer.table(
        ["구분", "필드", "허용·품질 기준"],
        [
            ("입력", "지역/반경, 날짜·시간, 총예산, 교통, 실내외, 음식·알레르기, 분위기, 두 사람 선호", "필수값 검증, 민감정보 최소화"),
            ("출력", "서로 다른 3개 코스, 장소 2–3곳, 순서, 시간·거리·비용, 이유, 주의, 최신성", "구조화 스키마 100%, 중복·폐업 차단"),
            ("근거", "지도/로컬 검색, 영업·예약 정보, 완주·대체 데이터", "출처·확인시각·광고 여부 표시"),
            ("폴백", "API 실패·검증 미달 시 상권별 검수 코스", "추정값 공개, 재시도·수동 탐색 제공"),
        ],
        [1300, 4800, 3020],
    )
    writer.h2("실패 모드와 방어")
    writer.table(
        ["실패", "탐지", "대응"],
        [
            ("휴무·좌표 오류", "영업시각·좌표·중복 규칙", "코스 제외, 최근 확인시각 표시"),
            ("거리·예산 초과", "경로 API·가격 범위·±15% 규칙", "재생성 또는 대체 장소"),
            ("취향·알레르기 위반", "제약 하드필터", "생성 전 차단, 사용자 재확인"),
            ("LLM 비정상 출력", "JSON Schema·콘텐츠 필터", "재시도 후 큐레이션 폴백"),
            ("스폰서 편향", "유기·광고 랭킹 로그 분리", "명시 라벨·감사 로그"),
            ("유해 UGC", "자동+사용자 신고+인간 검토", "노출 제한·삭제·차단·이의제기"),
        ],
        [1750, 3500, 3870],
        compact=True,
    )
    writer.h2("평가 체계")
    writer.bullet("오프라인 회귀세트: 4개 상권 × 예산 × 교통 × 시간대 × 날씨를 포함한 최소 200개 대표 케이스.")
    writer.bullet("규칙 평가: 스키마 유효성, 폐업·중복, 영업시간, 이동가능성, 예산오차, 알레르기 위반.")
    writer.bullet("사람 평가: 커플·운영자 평가로 매력도·현실성·다양성·설명 신뢰를 5점 척도로 기록.")
    writer.bullet("온라인 평가: 코스 선택률이 아니라 지도 시작·도착·완주·현장 대체·예상/실제 지출 오차를 최종 품질로 본다.")
    writer.callout("출시 게이트", "[목표] 장소·좌표 검증률 95%+, 경로 실행 가능률 90%+, 예산 ±15% 이내 85%+, 구조화 출력 99%+. 기준 미달 상권은 출시하지 않는다.", PALE_MINT, MINT)
    writer.page()

    # Market
    writer.h1("5. 시장 분석", "상위 인구를 시장매출로 과장하지 않고 획득 가능한 사용자로 계산한다")
    writer.picture("market", 16.7)
    writer.body("[사실] 2026년 6월 30일 행정안전부 주민등록인구를 직접 합산하면 전국 20–39세는 12,258,827명, 서울·경기·인천은 6,930,203명이다.[R4] 외국인을 제외하며, 연애 여부·데이트 빈도·결제의사를 반영하지 않은 사용자 후보 상한이다. 3년차 7만 MAU는 수도권 후보의 약 1.0%를 획득하는 내부 목표다.")
    writer.h2("수요 환경")
    writer.table(
        ["신호", "확인 내용", "사업 해석"],
        [
            ("모바일 기반", "[사실] 2024년 스마트폰 보유율 97.3%, 모바일 인터넷 이용률 93.8%.[R5]", "계획–지도–기록을 모바일에서 닫을 기반"),
            ("AI 수용", "[사실] 생성형 AI 경험률은 2024년 33.3%에서 2025년 44.5%로 증가.[R5][R6]", "AI 결과를 쓰는 환경은 형성, 결제의사는 별도 검증"),
            ("여가 시간", "[사실] 2024 국민여가활동조사에서 평일 3.7시간, 휴일 5.7시간.[R3]", "짧은 시간대별 코스 설계 필요"),
            ("여가 지출", "[사실] 월평균 여가비 18.7만원으로 집계.[R3]", "가격 민감도와 무료 핵심 기능 필요"),
            ("경쟁 성숙", "데이트팝은 누적 600만 다운로드, 네이버지도는 Google Play 5천만+.[R8][R10]", "수요는 있으나 단순 장소 추천으로는 차별 불가"),
        ],
        [1550, 4300, 3270],
        compact=True,
    )
    writer.h2("Bottom-up SOM 검증식")
    writer.callout("식", "초기 상권 월 활성 도달 × 코스 생성률 × 지도 시작률 × 완주율 × 지역 확장 수. 3년차 7만 MAU는 시장 사실이 아니라, 네 단계의 실적이 동시에 쌓일 때만 유효한 기준 시나리오다.")
    writer.body("시장성 검증 우선순위는 다운로드 수가 아니라 반복 문제의 크기, 상권별 코스 실행률, 완주 후 다음 코스 사용, 유료 기능 선택이다. 초기 4개 상권에서 이 네 가지를 증명하기 전 전국 확장을 보류한다.")
    writer.page()

    # Competition
    writer.h1("6. 경쟁과 차별화", "‘AI 추천’은 기능, ‘완주 데이터 네트워크’가 전략")
    writer.picture("competition", 16.5)
    writer.table(
        ["경쟁군", "확인된 강점", "오늘!뭐해?의 공략점"],
        [
            ("데이트팝", "5,000+ 장소·2,000 제휴점·팝딜·팝패스·방문 콘텐츠.[R8]", "동적 조건 생성, 현장 재계획, 코스 완주 검증"),
            ("데이트립", "전문 큐레이션·지도 탐색·저장·공유·방문 기록.[R9]", "감성 발견을 예산·시간·교통 실행안으로 전환"),
            ("네이버/카카오맵", "한국 로컬 데이터·길찾기·예약·리뷰.[R10][R11]", "사용자의 코스 조립 부담과 커플 공동 프로필"),
            ("SNS/블로그", "압도적 UGC와 영감·공유.[R12][R13]", "비정형 정보를 실행·검증 가능한 코스로 구조화"),
            ("Cupple/Cobble", "조건 기반 AI 일정·공동 투표 등 유사 핵심기능.[R14][R15]", "한국 로컬 최신성, 완주·대체 데이터, 코스 커뮤니티"),
        ],
        [1650, 3850, 3620],
        compact=True,
    )
    writer.h2("복제 난이도를 높이는 네 축")
    writer.reset_numbering()
    writer.numbered("완주 그래프: 노출→선택→출발→도착→체류→대체→완주→실제 지출을 코스 단위로 연결한다.")
    writer.numbered("현장 재계획: 휴무·대기·날씨·교통·예산 초과가 생기면 남은 일정만 다시 짠다.")
    writer.numbered("공동 취향: 한 사람의 추천이 아니라 두 사람의 승인·거절·양보 패턴을 축적한다.")
    writer.numbered("신뢰 라벨: AI 생성, 최근 완주 수, 영업 재확인, 광고 여부를 한 화면에서 구분한다.")
    writer.callout("경쟁우위 문장", "두 사람 조건에 맞춰 실제 영업 중인 장소로 코스를 구성하고, 이동 중 변수에 따라 재계획하며, 다녀온 커플의 완주 데이터로 다음 추천을 검증하는 데이트 실행 플랫폼.", PALE_MINT, MINT)
    writer.page()

    # BM
    writer.h1("7. 비즈니스 모델", "추천 신뢰를 훼손하지 않는 세 개의 반복 수익원")
    writer.table(
        ["수익원", "고객", "제공가치", "과금 가정", "도입 조건"],
        [
            ("프리미엄", "커플/개인", "공동 프로필, 현장 재계획, 무제한 기록·고급 필터, 광고 제거", "[가정] 월 5,900원", "D30·월 완주 선검증"),
            ("예약·제휴", "이용자/장소", "코스 안에서 예약·쿠폰·번들·대체 보장", "거래액의 수수료", "도착·완주 어트리뷰션"),
            ("B2B 캠페인", "로컬 사업자", "타깃 코스 편입, 방문·완주 성과 리포트", "월/캠페인", "스폰서 라벨·유기랭킹 분리"),
        ],
        [1400, 1300, 3150, 1350, 1920],
        compact=True,
    )
    writer.h2("무료와 유료의 경계")
    writer.table(
        ["무료 핵심", "유료 반복 가치"],
        [
            ("기본 코스 생성, 장소·경로·예산 표시, 저장·공유, 공개 피드, 신고·차단", "공동 취향 고도화, 실시간 재계획, 무제한 비공개 앨범, 기념일·날씨 자동 제안, 고급 필터"),
        ],
        [4560, 4560],
    )
    writer.body("프리미엄은 추천 결과를 인질로 잡지 않고 반복 관계와 실행 편의를 판매한다. 장소 사업자에게는 노출 수가 아니라 코스 시작·도착·예약·완주로 측정되는 성과를 제공한다. 스폰서 장소는 표시하고 유기적 추천과 별도 랭킹으로 운영한다.")
    writer.h2("단계별 수익 검증")
    writer.reset_numbering()
    writer.numbered("0–7개월: 무료 제품으로 완주와 잔존을 검증하고, 파트너 20곳의 혜택·방문 어트리뷰션을 시험한다.")
    writer.numbered("8–12개월: 예약·제휴 파일럿과 지불의사 가격 실험을 진행한다. 유료 전환 2% 미달 시 기능·가격을 재설계한다.")
    writer.numbered("13–18개월: 프리미엄과 B2B 캠페인을 출시하되, 추천 신뢰·잔존이 악화되면 스폰서 노출을 축소한다.")
    writer.callout("플랫폼 정책", "Android 디지털 구독은 Google Play 결제 정책을 전제로 하며, 한국의 구독 서비스 수수료는 현행 15%를 기준 시나리오에 반영했다.[R20] 2026년 말 한국 적용 정책 변화는 출시 전 재검토한다.", PALE_CORAL, CORAL)
    writer.page()

    # GTM
    writer.h1("8. 시장진입과 성장", "전국 트래픽보다 4개 상권의 코스 완주 밀도를 먼저 만든다")
    writer.h2("Beachhead")
    writer.table(
        ["초기 상권", "선정 가설", "초기 콘텐츠"],
        [
            ("성수", "전시·팝업·카페 밀도, 대중교통 데이트", "실내/비 오는 날, 2–4시간 코스"),
            ("연남·홍대", "20대 유입·야간 콘텐츠·도보 이동", "저예산/야간/첫 데이트"),
            ("강남", "교통 접근성과 예약형 체험", "퇴근 후·기념일·실내"),
            ("잠실", "쇼핑·공원·공연 복합", "반나절·가족/커플 혼합 동선"),
        ],
        [1800, 3900, 3420],
    )
    writer.h2("획득 루프")
    writer.table(
        ["채널", "콘텐츠/행동", "측정"],
        [
            ("코스 공유", "Kakao 공유 카드에 시간·예산·완주 라벨", "공유→설치→코스 시작"),
            ("마이크로 크리에이터", "직접 완주 영상과 대체 상황까지 공개", "완주당 획득비용"),
            ("로컬 파트너", "혜택보다 예약·대기·대체 정보 제공", "도착·예약·재방문"),
            ("트리거 CRM", "금요일, 비 오는 날, 기념일, 저장 코스 만료", "푸시→실행, 수신거부"),
            ("UGC 재사용", "완주 후 30초 사진·지출·팁 등록", "업로드율, 피드→팔로우"),
        ],
        [1700, 4700, 2720],
    )
    writer.h2("성장 원칙")
    writer.bullet("광고 설치량이 아니라 상권별 ‘월간 완주 코스/활성 사용자’를 확장 승인 지표로 사용한다.")
    writer.bullet("파트너 수보다 영업정보 최신성, 방문 어트리뷰션, 이용자 신고 해결시간을 우선한다.")
    writer.bullet("커플 관계가 끝나거나 상대 초대가 없어도 개인 기록·추천 기능은 독립적으로 사용할 수 있게 한다.")
    writer.callout("확장 게이트", "10,000 MAU에서 지도 시작률 15%+, 시작 코스 완주율 60%+, D30 12%+, 완주 후 UGC 5%+를 동시에 충족할 때 다음 상권으로 확장한다.", PALE_MINT, MINT)
    writer.page()

    # Trust and ops
    writer.h1("9. 운영·신뢰·정책", "UGC와 위치데이터는 출시 기능이 아니라 운영체계까지 완성해야 한다")
    writer.table(
        ["영역", "필수 통제", "출시 증거"],
        [
            ("UGC", "별도 이용약관 동의, 게시물/사용자 신고·차단, 지속적·신속한 모더레이션", "신고 SLA, 관리자 큐, 이의제기 로그 [R17]"),
            ("계정 삭제", "앱 안 삭제 경로 + 외부 웹 요청 페이지, 관련 데이터 삭제·예외 공개", "E2E 삭제 테스트 [R19]"),
            ("Data Safety", "앱·SDK가 수집/공유하는 데이터, 암호화·삭제를 정확히 신고", "SDK 데이터 장부 [R18]"),
            ("AI 콘텐츠·고지", "금지·기만 콘텐츠 방지, 결과 신고, 생성형 AI 이용·생성결과 표시", "필터·레드팀·신고경로 [R16][R22]"),
            ("위치·사진", "포그라운드 최소 권한, Photo Picker, 보관기간·위치정보법 검토", "권한 근거·데이터맵 [R25][R26]"),
            ("스폰서", "광고 라벨, 추천 로직과 분리, 성과·환불 규칙", "광고 감사 로그"),
        ],
        [1450, 4700, 2970],
        compact=True,
    )
    writer.h2("모더레이션 운영 흐름")
    writer.reset_numbering()
    writer.numbered("자동 사전검사: 이미지·문구·개인정보 노출·금지 키워드를 탐지한다.")
    writer.numbered("사용자 통제: 게시물·댓글·계정별 신고와 차단을 같은 화면에서 제공한다.")
    writer.numbered("인간 검토: 위험도에 따라 즉시 숨김, 24시간/72시간 검토 SLA를 적용한다.")
    writer.numbered("사후 학습: 오탐·누락·이의제기를 회귀세트에 반영하고 조치 일관성을 월별 감사한다.")
    writer.h2("핵심 운영지표")
    writer.table(
        ["신뢰", "품질", "비용"],
        [
            ("신고율·처리시간·재발률·차단 후 노출 0건", "폐업 추천률·예산/경로 오차·완주율·대체 성공률", "추천당 API 비용·UGC 검토비·파트너당 운영시간"),
        ],
        [3040, 3040, 3040],
    )
    writer.callout("18+ 초기 정책", "위치·사진·관계 정보를 다루므로 초기 가입대상을 만 18세 이상으로 제한하는 안을 권고한다. 법률 검토와 실제 타깃 조사 후 확정한다.", PALE_CORAL, CORAL)
    writer.page()

    # Architecture
    writer.h1("10. 제품·기술 상용화", "현재 웹 MVP를 증거로 활용하되 최종 서비스로 오인하지 않는다")
    writer.picture("architecture", 16.7)
    writer.h2("현재와 목표의 차이")
    writer.table(
        ["항목", "현재 내부 증거", "상용화 목표"],
        [
            ("클라이언트", "[내부] React 기반 코스 추천 MVP", "Android Kotlin/Compose, 접근성·오프라인·딥링크"),
            ("백엔드", "[내부] FastAPI 탐색, 일부 공급자·경로 불일치", "계약 테스트, 모델 게이트웨이, 재시도·큐·관측"),
            ("데이터", "[내부] 영속 고객·UGC 데이터 계층 미완", "PostgreSQL/PostGIS, 미디어 저장, 이벤트·삭제정책"),
            ("커뮤니티", "[내부] 인증·피드·신고·차단·관리자 미완", "UGC 수명주기와 신뢰·안전 운영"),
            ("품질", "[내부] 데모 중심", "회귀세트, 성능·보안·재해복구·비용 예산"),
        ],
        [1550, 3500, 4070],
        compact=True,
    )
    writer.h2("Phase 0 기술 안정화")
    writer.bullet("API 계약과 앱 입력값을 일치시키고, 사용되지 않는 필드·공급자 드리프트·의존성 누락을 제거한다.")
    writer.bullet("장소 검증·경로 계산·생성을 분리해 LLM이 장소 사실을 단독 생성하지 못하게 한다.")
    writer.bullet("코스 선택·지도 시작·도착·대체·완주 이벤트를 처음부터 동일한 ID로 연결한다.")
    writer.bullet("비밀키·권한·사용자 미디어·삭제를 분리하고, 출시 전 위협모델·침투테스트·백업복원 훈련을 수행한다.")
    writer.callout("Build vs Buy", "지도·로컬 검색·알림·결제는 검증된 외부 인프라를 사용하고, 코스 그래프·재계획·공동 취향·신뢰 라벨은 내부 핵심자산으로 축적한다.")
    writer.page()

    # Roadmap
    writer.h1("11. 실행계획과 KPI", "일정 준수가 아니라 증거가 쌓였을 때 다음 단계로 간다")
    writer.picture("roadmap", 16.7)
    writer.table(
        ["단계", "필수 결과", "Go 기준", "미달 시"],
        [
            ("문제검증", "30명 인터뷰·10명 관찰·대안 로그", "20분+ 계획 문제 60%+, 반복 의사", "ICP·문제 재정의"),
            ("Closed Beta", "4개 상권·1,000명·200 회귀세트", "선택 30%+, 저장/공유 20%+, 검증 95%+", "코스 품질·온보딩 수정"),
            ("지역 출시", "10,000 MAU·UGC·파트너 50곳", "지도시작 15%+, 시작 후 완주 60%+", "획득보다 실행 병목 수정"),
            ("수익 검증", "가격·제휴·B2B 파일럿", "D30 12%+, 유료 의향/전환 2%+", "유료기능·가격 재설계"),
            ("확장", "수도권 상권 복제", "완주/MAU 유지, 파트너 단위경제 양수", "지역 확장 중지"),
        ],
        [1250, 2750, 2900, 2220],
        compact=True,
    )
    writer.h2("North Star와 보조지표")
    writer.table(
        ["North Star", "퍼널", "가드레일"],
        [
            ("월간 완주 코스 수", "생성→선택→저장/공유→지도시작→도착→완주→UGC→다른 이용자 실행", "폐업 추천, 예산오차, 신고, 스폰서 편향, API 비용, 삭제 SLA"),
        ],
        [2300, 4100, 2720],
    )
    writer.callout("의사결정 규칙", "추천 생성 수·다운로드·페이지뷰는 선행 활동지표일 뿐이다. 완주·D30·유료전환이 미달하면 마케팅 예산을 늘리지 않고 고객·제품 가설로 되돌아간다.", PALE_MINT, MINT)
    writer.page()

    # Team
    writer.h1("12. 팀과 사업화 역량", "필요 역량과 현재 증거 사이의 공백을 숨기지 않는다")
    writer.callout("현재 증거", "[내부] 서비스 기획문서와 React/FastAPI MVP로 문제·기술 탐색 흔적은 확인된다. [미확인] 창업자의 경력, 고객 접근성, Android·로컬 제휴·커뮤니티 운영 실적, 투입 가능 자본은 제공되지 않았다.", PALE_CORAL, CORAL)
    writer.table(
        ["책임", "초기 역할", "12개월 산출물", "현재 상태"],
        [
            ("CEO/Product", "ICP·가치·자금·채용·우선순위", "인터뷰 증거, KPI 게이트, 투자/지원 관리", "이력·전담 여부 미확인"),
            ("Android", "Compose 앱·지도·딥링크·결제", "출시 품질 앱, 크래시·성능 기준", "확보 필요"),
            ("Backend/Data/AI", "코스 엔진·검증·이벤트·관측", "95% 장소검증, 회귀세트, 비용예산", "MVP 증거만 존재"),
            ("Growth/Partnership", "상권·크리에이터·장소 파트너", "파트너 50곳, 어트리뷰션, CAC 실험", "확보 필요"),
            ("Trust & Ops", "UGC·신고·개인정보·CS", "SLA·관리자·정책·감사", "외부 법률+내부 책임자 필요"),
        ],
        [1600, 2700, 2900, 1920],
        compact=True,
    )
    writer.h2("인력 운영 원칙")
    writer.bullet("초기 핵심 4개 책임(제품, Android, Backend/Data/AI, Growth/Partnership)을 명시하고 한 사람이 겸임하더라도 책임자를 비우지 않는다.")
    writer.bullet("모더레이션은 외주 도구를 쓸 수 있지만 정책 결정·긴급 조치·감사 책임은 내부에 둔다.")
    writer.bullet("채용 전에는 상권 파트너·크리에이터·보안·법률 자문과 계약 범위를 문서화한다.")
    writer.h2("제출 전 필수 팀 증빙")
    writer.table(
        ["증빙", "필요 내용"],
        [
            ("Founder–Market Fit", "관련 제품·AI·데이트/로컬 상권 경험, 직접 인터뷰·파트너 접근 근거"),
            ("실행 이력", "MVP 링크, 테스트 결과, 배포 경험, 고객·파트너 LOI"),
            ("역할·보상", "전담률, 지분·의사결정, 18개월 채용·인건비"),
            ("공백 보완", "Android·영업·신뢰안전의 채용 시점·담당·예산"),
        ],
        [2200, 6920],
    )
    writer.callout("판정", "‘왜 당신이 해야 하는가?’는 현재 1/3 수준이다. 팀 소개를 그럴듯하게 창작하지 않고, 위 증빙을 확보할 때까지 투자자·평가자용 버전에서는 미확인으로 남긴다.")
    writer.page()

    # Financial
    writer.h1("13. 재무계획", "3년 실행목표와 5년 손익경로를 분리한 기준 시나리오")
    writer.picture("financial", 16.6)
    writer.table(
        ["가정", "1년차", "2년차", "3년차", "4년차", "5년차"],
        [
            ("평균 MAU", "1만", "3.5만", "7만", "16만", "30만"),
            ("유료 전환", "1.0%", "3.0%", "4.0%", "4.5%", "5.0%"),
            ("월 구독가", "5,900원", "5,900원", "5,900원", "5,900원", "5,900원"),
            ("Play 수수료", "15%", "15%", "15%", "15%", "15%"),
            ("제휴·예약 순매출", "10", "60", "150", "320", "650"),
            ("B2B 순매출", "10", "40", "100", "220", "450"),
        ],
        [1900, 1444, 1444, 1444, 1444, 1444],
        compact=True,
    )
    writer.body("제휴·예약 및 B2B 행의 단위는 백만원이다. MAU·전환·가격·수수료는 매월 검증하고, Google Play 정책 변경과 할인·환불은 별도 민감도로 갱신한다.")
    writer.h2("기준 손익 (백만원)")
    writer.table(
        ["항목", "1년차", "2년차", "3년차", "4년차", "5년차"],
        [
            ("구독 순매출", "6", "63", "169", "433", "903"),
            ("제휴·예약", "10", "60", "150", "320", "650"),
            ("B2B", "10", "40", "100", "220", "450"),
            ("총매출", "26", "163", "419", "973", "2,003"),
            ("영업비용", "380", "600", "780", "1,000", "1,350"),
            ("영업손익", "-354", "-437", "-361", "-27", "+653"),
        ],
        [1900, 1444, 1444, 1444, 1444, 1444],
        compact=True,
    )
    writer.body("구독 순매출은 평균 MAU × 유료전환 × 5,900원 × 12개월 × (1–15%)로 계산했다. 제휴·B2B는 실제 거래액·수수료·매출원가 자료가 없어 순매출 가정으로만 두었다. 세금·환불·프로모션·부가세·현금흐름 시차를 포함한 회계 재무제표는 고객·파트너 실험 후 작성해야 한다.")
    writer.callout("Break-even 조건", "기준 시나리오의 손익분기는 5년차다. 30만 평균 MAU, 유료전환 5%, 연 11억원의 제휴·B2B 순매출, 연 비용 13.5억원을 동시에 달성해야 하며, 그 전에는 후속 자금조달이 필요하다.", PALE_CORAL, CORAL)
    writer.page()

    # Sensitivity/funding
    writer.h1("14. 민감도·필요재원", "가장 큰 레버는 ‘다운로드’가 아니라 잔존 후 유료·거래 전환")
    writer.h2("5년차 민감도 (백만원)")
    writer.table(
        ["시나리오", "평균 MAU", "유료전환", "제휴+B2B", "총매출", "영업손익"],
        [
            ("보수", "15만", "3.0%", "550", "821", "-529"),
            ("기준", "30만", "5.0%", "1,100", "2,003", "+653"),
            ("상향", "50만", "6.0%", "1,700", "3,505", "+2,155"),
        ],
        [1500, 1350, 1350, 1800, 1560, 1560],
    )
    writer.body("민감도는 방향성을 보기 위한 단순 계산이다. 보수 시나리오에서는 5년차에도 적자가 지속되므로, 12–18개월 지표가 기준에 못 미치면 전국확장과 고정비 증원을 중단하고 특정 상권 또는 B2B 성과형 도구로 범위를 재조정한다.")
    writer.h2("1차 필요재원 — [가정] 18개월 7억원")
    writer.table(
        ["용도", "비중", "금액", "산출물"],
        [
            ("제품·엔지니어링", "45%", "315백만원", "Android·코스엔진·UGC·관리자"),
            ("데이터·API·클라우드", "15%", "105백만원", "지도/검색/LLM·관측·보안"),
            ("고객검증·성장·파트너", "20%", "140백만원", "4개 상권, 1만 MAU, 파트너 50곳"),
            ("신뢰·법률·운영", "12%", "84백만원", "정책·모더레이션·CS·개인정보"),
            ("예비비", "8%", "56백만원", "정책·API 가격·일정 변동"),
        ],
        [2100, 1000, 1700, 4320],
    )
    writer.h2("자금 집행 게이트")
    writer.reset_numbering()
    writer.numbered("1차 35%: 문제·사용성·장소검증 기준 통과와 Android Closed Beta.")
    writer.numbered("2차 35%: 1,000명에서 선택·지도 시작·완주 이벤트의 신뢰성 확보.")
    writer.numbered("3차 30%: 10,000 MAU에서 D30·완주·유료의향·파트너 단위경제 확인.")
    writer.callout("투자 논리", "1차 7억원은 18개월 검증자금이며, 기준 손익경로에는 후속 조달이 필요하다. 투자금은 범용 AI 기능보다 한국 로컬 코스의 실행·완주 데이터와 파트너 거래 레일을 선점하는 데 사용한다. 기업가치·투자조건·회수배수는 현재 근거가 없어 제시하지 않는다.", PALE_MINT, MINT)
    writer.page()

    # Risk
    writer.h1("15. 주요 위험과 대응", "좋은 시나리오가 아니라 실패를 조기에 확인하는 설계")
    writer.table(
        ["위험", "조기 신호", "예방·대응", "중단 기준"],
        [
            ("문제 약함", "계획시간 짧음·재사용 의사 낮음", "ICP 좁힘, 관찰·결제 실험", "30명 중 반복문제 <40%"),
            ("AI 기능 범용화", "경쟁사가 동일 코스 생성", "완주·재계획·공동취향·거래 데이터 집중", "행동데이터 우위 미형성"),
            ("장소 최신성", "폐업·휴무 신고 증가", "다중 출처, 확인시각, 파트너/사용자 재검증", "검증률 <95%"),
            ("낮은 잔존", "D30 <12%, 월 1회 미만", "트리거·공동기록·코스 품질 개선", "3회 실험 후 개선 없음"),
            ("UGC 안전", "신고 SLA 초과·재발", "사전필터+인간 검토+차단+감사", "법적/안전 SLA 미충족"),
            ("추천 신뢰 훼손", "스폰서 코스 이탈·불만", "광고 라벨·별도 랭킹·품질 하한", "유기 대비 완주 급락"),
            ("단위경제", "CAC 회수 불가·API 비용 증가", "모델 라우팅·캐시·파트너 성과과금", "LTV/CAC <1.5 지속"),
            ("팀 공백", "Android·제휴·모더레이션 지연", "책임자 선확보·범위 게이트", "핵심책임 2개+ 공석"),
        ],
        [1550, 2150, 3500, 1920],
        compact=True,
    )
    writer.h2("개인정보 최소화")
    writer.bullet("상시 위치추적을 기본값으로 두지 않고, 코스 실행 중 필요한 시점에만 권한을 요청한다.")
    writer.bullet("커플 관계·알레르기·사진 메타데이터는 목적·보관기간·공유범위를 각각 분리한다.")
    writer.bullet("계정 삭제 시 파트너 링크·공동 콘텐츠·법적 보존 예외를 사전에 설명하고 실제 삭제 E2E를 자동검증한다.")
    writer.callout("Worst-case 운영", "지도·LLM·예약 공급자가 중단돼도 저장된 코스와 검수 큐레이션을 열람하고, 서비스 상태·추정값·환불/대체 경로를 이용자에게 즉시 알린다.")
    writer.page()

    # Validation
    writer.h1("16. 90일 검증 계획", "사업계획서의 약한 항목부터 증거로 바꾼다")
    writer.table(
        ["주차", "실험", "표본·방법", "판정"],
        [
            ("1–3", "문제·현재 대안", "ICP 30명, 최근 데이트 화면회상·시간측정", "20분+ 탐색 60%, 월 2회+"),
            ("2–4", "가치제안", "랜딩 3문구·예약금/알림 신청", "방문→신청 15%+, 문구별 차이"),
            ("4–6", "코스 품질", "상권별 50개, 총 200 회귀 케이스", "검증 95%, 경로 90%, 예산 85%"),
            ("5–8", "사용성", "10쌍 동반 테스트, 시간·오류 관찰", "중앙값 60초, 중대오류 0"),
            ("7–10", "실행", "100쌍 수동/앱 보조 코스", "지도 시작 20%, 시작 후 완주 60%"),
            ("9–12", "재사용·지불", "4주 코호트·가격/기능 인터뷰", "4주 재사용 20%, 유료의향 10%"),
        ],
        [950, 1900, 3850, 2420],
        compact=True,
    )
    writer.h2("대표 회귀 케이스")
    writer.bullet("비 오는 토요일 오후, 성수, 3시간, 2인 7만원, 대중교통, 전시 선호, 20분 이상 도보 제외.")
    writer.bullet("강남 평일 퇴근 후, 2시간, 무알코올, 예약 없이, 한 명은 매운 음식 제외.")
    writer.bullet("잠실 기념일 반나절, 15만원, 실내외 혼합, 한 장소 휴무 발생 후 10분 내 대체.")
    writer.bullet("연남 저예산 첫 데이트, 5만원, 소음 회피, 동일 프랜차이즈·중복 카테고리 금지.")
    writer.h2("90일 산출물")
    writer.table(
        ["증거", "완료 정의"],
        [
            ("고객 증거", "인터뷰 원문·행동 로그·선별 기준·반대 사례"),
            ("제품 증거", "200 회귀 케이스, 검증률 보고, 10쌍 테스트 영상/노트"),
            ("수요 증거", "랜딩·대기자·실행 코스·4주 재사용 코호트"),
            ("사업 증거", "파트너 LOI 10곳, 예약/방문 어트리뷰션 시험, 가격 반응"),
            ("팀 증거", "책임자·전담률·채용계획·18개월 현금계획"),
        ],
        [2200, 6920],
    )
    writer.callout("90일 Go/No-Go", "문제빈도·코스 실행·4주 재사용 중 두 가지 이상이 기준 미달이면 개발 범위를 확대하지 않는다. 고객군·상권·핵심가치를 수정한 뒤 동일 실험을 반복한다.", PALE_MINT, MINT)
    writer.page()

    # 12 questions
    writer.h1("부록 A. 12개 핵심 질문 검수표", "자연스러운 사업계획서 뒤에서 모든 질문의 답·근거·공백을 확인한다")
    writer.table(
        ["#", "질문", "현재 답", "점수", "다음 증거"],
        [
            ("1", "뭐 해?", "검증 장소 기반 AI 코스→실행→완주 데이터 네트워크", "3/3", "제품 데모·코스 스키마"),
            ("2", "뭐가 더 좋아?", "완주·대체·지출 데이터, 현장 재계획, 공동 취향", "2/3", "경쟁 A/B 완주율"),
            ("3", "돈 되니?", "구독+제휴/예약+B2B, 기준 시나리오 작성", "1/3", "결제·파트너 파일럿"),
            ("4", "잘하니?", "웹 MVP와 기획 흔적만 확인", "1/3", "팀 이력·Android·운영 실적"),
            ("5", "어떻게 할 거니?", "24개월 게이트·90일 검증·아키텍처", "2/3", "담당·예산·실제 진척"),
            ("6", "내가 왜 사?", "계획시간과 현장 실패를 줄이는 즉시 실행안", "2/3", "시간·지도시작 실험"),
            ("7", "내가 왜 또 사?", "공동 취향·기록·재계획·트리거", "1/3", "D30·반복 완주"),
            ("8", "왜 경쟁자 대신 너에게 사?", "최근 완주 강도·재계획·투명 광고", "2/3", "전환/선호 실험"),
        ],
        [450, 2150, 3900, 850, 1770],
        compact=True,
    )
    writer.callout("중간 점검", "1–8번 합계 14/24. 제품 정의는 강하지만 사업성·팀·반복 사용의 실제 증거가 약하다. 점수는 문장 완성도가 아니라 외부 검증 수준을 반영한다.", PALE_CORAL, CORAL)
    writer.table(
        ["#", "질문", "현재 답", "점수", "다음 증거"],
        [
            ("9", "왜 투자해?", "범용 AI가 아닌 로컬 완주 데이터·거래 레일 선점", "2/3", "데이터 우위·코호트"),
            ("10", "왜 지금이야?", "AI 기능 범용화와 로컬 실행 데이터의 공백", "2/3", "시장/경쟁 추세 정량화"),
            ("11", "그 가치가 얼마야?", "5년 기준 손익·민감도만 존재", "1/3", "CAC·LTV·거래마진·기업가치"),
            ("12", "왜 당신이 해야 해?", "MVP 이외 Founder–Market Fit 미확인", "1/3", "창업자 이력·LOI·핵심채용"),
        ],
        [450, 2150, 3900, 850, 1770],
        compact=True,
    )
    writer.h2("총점과 필수 통과 조건")
    writer.table(
        ["총점", "해석", "필수 통과 조건"],
        [
            ("20/36", "구조화된 사업 가설 단계", "고객 문제, 실제 구매, 반복 사용, 팀 책임자가 모두 2점 이상"),
        ],
        [1500, 3000, 4620],
    )
    writer.body("점수 기준: 0=없음, 1=설명/가정만 있음, 2=구체적이며 일부 근거 또는 검증계획 존재, 3=고객·수치·외부 증거·반복검증 존재. 총점보다 3·4·7·11·12번의 공백을 먼저 줄여야 한다.")
    writer.page()

    # Evidence ledger
    writer.h1("부록 B. 증거 장부", "주요 주장마다 사실·가정·목표·미확인을 구분")
    writer.table(
        ["주장", "구분", "근거/상태", "다음 갱신"],
        [
            ("서비스 최종 비전·Android 범위", "내부", "서비스 계획문서", "제품 요구사항 확정 시"),
            ("시장 후보 1,225.9만/693.0만", "외부 사실", "2026.06 주민등록표 합산 [R4]", "월별 최신표 재산출"),
            ("여가시간·월 여가비", "외부 사실", "2024 국민여가활동조사 [R3]", "차기 조사 발표 시"),
            ("경쟁 기능·규모", "외부 사실", "공식 사이트·스토어 [R8–R15]", "분기별"),
            ("24–34세 ICP", "가정", "접근성·빈도 추정", "30명 인터뷰 후"),
            ("60초·검증 95%·완주 60%", "목표", "출시 게이트", "Beta 매주"),
            ("5,900원·유료전환 4%", "가정", "재무 민감도 입력", "가격실험 후"),
            ("3년차 7만 MAU·5년차 매출 20.03억원", "가정", "기준 시나리오", "월 코호트 후"),
            ("팀 사업화 역량", "미확인", "MVP 외 경력자료 없음", "창업자 자료 수령 즉시"),
        ],
        [2500, 1350, 3400, 1870],
        compact=True,
    )
    writer.h2("제출 전 보완 체크")
    writer.bullet("창업자·핵심팀 이력, 역할, 전담률, 지분/채용계획을 실제 증빙으로 입력한다.")
    writer.bullet("30명 인터뷰 원문과 최근 데이트 행동을 바탕으로 ICP·문제 빈도·시간 손실을 다시 계산한다.")
    writer.bullet("파트너 LOI, 예약/방문 어트리뷰션, 가격 실험으로 수익 가정을 교체한다.")
    writer.bullet("특정 공고 제출 시 지정 서식·글자수·증빙·개인정보 요구를 최신 공고에서 확인한다.")
    writer.callout("금지", "근거 없이 시장규모를 매출로 환산하거나, 고객 인터뷰·파트너 의향·팀 경력을 창작하거나, 목표 KPI를 현재 실적으로 표현하지 않는다.", PALE_CORAL, CORAL)
    writer.page()

    # Sources
    writer.h1("부록 C. 주요 출처", "웹 출처는 2026.07.16 기준 확인")
    sources = [
        ("R1", "U.S. SBA — Write your business plan", "https://www.sba.gov/business-guide/plan-your-business/write-your-business-plan"),
        ("R2", "중소벤처기업부 — 2026 예비창업패키지 공고", "https://www.mss.go.kr/site/smba/ex/bbs/View.do?bcIdx=1066579&cbIdx=310"),
        ("R3", "문화체육관광부 — 2024 국민여가활동조사", "https://www.mcst.go.kr/site/s_policy/dept/deptView.jsp?pDataCD=0417000000&pSeq=2060&pType="),
        ("R4", "행정안전부 — 법정동·성별·연령별 주민등록 인구수", "https://www.data.go.kr/data/15099158/fileData.do"),
        ("R5", "과학기술정보통신부 — 2024 인터넷이용실태조사", "https://www.msit.go.kr/eng/bbs/view.do?bbsSeqNo=42&mId=4&nttSeqNo=1098&sCode=eng"),
        ("R6", "NIA — 2025 인터넷이용실태조사", "https://nia.or.kr/site/nia_kor/ex/bbs/View.do?bcIdx=29198&cbIdx=99870"),
        ("R7", "행정안전부 — 주민등록 인구통계", "https://jumin.mois.go.kr/"),
        ("R8", "데이트팝 — 공식 회사소개/서비스", "https://10fingers.datepop.co.kr/"),
        ("R9", "데이트립 — 공식 앱 소개", "https://www.daytrip.io/ko/app"),
        ("R10", "네이버지도 — Google Play", "https://play.google.com/store/apps/details?hl=ko&id=com.nhn.android.nmap"),
        ("R11", "카카오맵 — Google Play", "https://play.google.com/store/apps/details?hl=ko&id=net.daum.android.map"),
        ("R12", "Instagram — Google Play", "https://play.google.com/store/apps/details?id=com.instagram.android"),
        ("R13", "네이버 블로그 — Google Play", "https://play.google.com/store/apps/details?hl=ko&id=com.nhn.android.blog"),
        ("R14", "Cobble — App Store", "https://apps.apple.com/us/app/cobble-ai-group-planner/id1472811526"),
        ("R15", "Cupple — App Store", "https://apps.apple.com/us/app/cupple-date-planner/id6757566178"),
        ("R16", "Google Play — AI-Generated Content policy", "https://support.google.com/googleplay/android-developer/answer/14094294?hl=en"),
        ("R17", "Google Play — User Generated Content policy", "https://support.google.com/googleplay/android-developer/answer/12923286?hl=en"),
        ("R18", "Google Play — Data safety", "https://support.google.com/googleplay/android-developer/answer/10787469?hl=en"),
        ("R19", "Google Play — Account deletion", "https://support.google.com/googleplay/android-developer/answer/13327111?hl=en"),
        ("R20", "Google Play — Service fees", "https://support.google.com/googleplay/android-developer/answer/112622?hl=en-EN"),
        ("R21", "OpenAI — GPT-4.1 mini model/pricing", "https://developers.openai.com/api/docs/models/gpt-4.1-mini"),
        ("R22", "국가법령정보센터 — 인공지능기본법 제31조", "https://www.law.go.kr/LSW/lsSideInfoP.do?docCls=jo&joBrNo=00&joNo=0031&lsiSeq=282791&urlMode=lsScJoRltInfoR"),
        ("R23", "개인정보보호위원회 — 2026 개인정보 처리방침 작성지침", "https://www.pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS217&mCode=&nttId=12018"),
        ("R24", "Google Play — User Data policy", "https://support.google.com/googleplay/android-developer/answer/10144311?hl=en"),
        ("R25", "Google Play — Location permissions policy", "https://support.google.com/googleplay/android-developer/answer/9799150?hl=en"),
        ("R26", "Android Developers — Photo Picker", "https://developer.android.com/training/data-storage/shared/media"),
        ("R27", "Google Play — Target API level requirements", "https://support.google.com/googleplay/android-developer/answer/11926878"),
        ("R28", "Google Play — Android App Bundle", "https://support.google.com/googleplay/android-developer/answer/9844679?hl=en"),
    ]
    table = document.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    for idx, text_value in enumerate(("ID", "출처 및 링크")):
        p = table.cell(0, idx).paragraphs[0]
        r = p.add_run(text_value)
        set_run_font(r, 9.5, True, WHITE)
        set_cell_shading(table.cell(0, idx), NAVY)
    for source_id, label, url in sources:
        cells = table.add_row().cells
        p = cells[0].paragraphs[0]
        r = p.add_run(source_id)
        set_run_font(r, 8.5, True, NAVY)
        p = cells[1].paragraphs[0]
        add_hyperlink(p, label, url)
        set_paragraph_spacing(p, 0, 0, 1.0)
    configure_table(table, [650, 8470], header=True)
    for cell in table.rows[0].cells:
        set_cell_shading(cell, NAVY)
    writer.body("내부 출처: ‘ONUL_MWOHAE_ANDROID_SERVICE_PLAN.md’와 현재 작업공간의 React/FastAPI MVP. 내부 문서는 서비스 범위의 근거이지 시장수요·고객지불의 증거는 아니다.")
    writer.callout("최종 권고", "지금 가장 가치 있는 다음 작업은 기능 추가가 아니라 30명 문제 인터뷰, 100쌍 실행 실험, 파트너 10곳 LOI로 12개 질문 중 3·4·7·11·12번의 점수를 올리는 것이다.", PALE_MINT, MINT)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    document.save(OUT_PATH)
    return OUT_PATH


if __name__ == "__main__":
    result = build_document()
    print(result)
