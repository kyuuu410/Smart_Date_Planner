# -*- coding: utf-8 -*-
"""Build the standard-form business plan for 오늘!뭐해?."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import (
    WD_ALIGN_PARAGRAPH,
    WD_BREAK,
    WD_LINE_SPACING,
    WD_TAB_ALIGNMENT,
    WD_TAB_LEADER,
)
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT / "docs"
ASSET_DIR = DOCS_DIR / "business_plan_assets_standard"
OUT_PATH = DOCS_DIR / "ONUL_MWOHAE_STANDARD_BUSINESS_PLAN_2026.docx"

FONT_REGULAR = Path(r"C:\Windows\Fonts\malgun.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\malgunbd.ttf")

NAVY = "132744"
DEEP = "0E1F37"
BLUE = "3478C5"
MINT = "22BFAE"
CORAL = "FF756A"
GOLD = "F3BE55"
INK = "1D2939"
GRAY = "667085"
MID = "98A2B3"
LINE = "D7E0EA"
LIGHT = "F5F7FA"
PALE_BLUE = "EAF2FB"
PALE_MINT = "E8F8F5"
PALE_CORAL = "FFF0EE"
WHITE = "FFFFFF"


def rgb(hex_value: str) -> tuple[int, int, int]:
    return tuple(int(hex_value[i:i + 2], 16) for i in (0, 2, 4))


def pil_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_BOLD if bold else FONT_REGULAR), size=size)


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont,
              max_width: int) -> list[str]:
    lines: list[str] = []
    for paragraph in text.split("\n"):
        if not paragraph:
            lines.append("")
            continue
        line = ""
        for char in paragraph:
            candidate = line + char
            if not line or draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
                line = candidate
            else:
                lines.append(line.rstrip())
                line = char.lstrip()
        if line:
            lines.append(line.rstrip())
    return lines


def draw_text(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str,
              size: int, color: str = INK, bold: bool = False,
              max_width: int | None = None, spacing: int = 8,
              anchor: str | None = None, align: str = "left") -> tuple[int, int]:
    font = pil_font(size, bold)
    rendered = "\n".join(wrap_text(draw, text, font, max_width)) if max_width else text
    draw.multiline_text(xy, rendered, font=font, fill=rgb(color), spacing=spacing,
                        anchor=anchor, align=align)
    box = draw.multiline_textbbox(xy, rendered, font=font, spacing=spacing,
                                  anchor=anchor, align=align)
    return box[2] - box[0], box[3] - box[1]


def rounded(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], radius: int,
            fill: str, outline: str | None = None, width: int = 2) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=rgb(fill),
                           outline=rgb(outline) if outline else None, width=width)


def arrow(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int],
          color: str = MINT, width: int = 8) -> None:
    draw.line([start, end], fill=rgb(color), width=width)
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    size = 18
    points = [
        end,
        (end[0] - size * math.cos(angle - math.pi / 6),
         end[1] - size * math.sin(angle - math.pi / 6)),
        (end[0] - size * math.cos(angle + math.pi / 6),
         end[1] - size * math.sin(angle + math.pi / 6)),
    ]
    draw.polygon(points, fill=rgb(color))


def canvas(name: str, size: tuple[int, int], background: str = WHITE) -> tuple[Image.Image, ImageDraw.ImageDraw, Path]:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", size, rgb(background))
    return image, ImageDraw.Draw(image), ASSET_DIR / name


def make_cover() -> Path:
    image, draw, path = canvas("cover.png", (1600, 860), DEEP)
    draw.ellipse((710, 90, 1510, 890), fill=rgb("17375E"))
    draw.ellipse((890, 190, 1490, 790), fill=rgb("1E4D76"))

    draw_text(draw, (90, 110), "검색에서 끝나지 않고,", 60, WHITE, True)
    draw_text(draw, (90, 195), "데이트가 끝까지 이어지게.", 60, MINT, True)
    draw_text(draw, (95, 315),
              "두 사람의 조건을 실행 가능한 하루로 바꾸고\n현장 변수까지 다시 계획하는 데이트 실행 플랫폼",
              29, "D6E3F1", False, 610, 14)

    phone = (980, 70, 1450, 815)
    rounded(draw, phone, 58, WHITE)
    draw_text(draw, (1215, 118), "오늘!뭐해?", 34, NAVY, True, anchor="mm")
    rounded(draw, (1030, 170, 1400, 255), 26, LIGHT, LINE)
    draw_text(draw, (1060, 197), "성수 · 토요일 16:00 · 8만원", 22, INK, True)
    draw_text(draw, (1060, 226), "전시 · 저녁 · 카페 / 대중교통", 17, GRAY)

    nodes = [(1110, 355), (1315, 465), (1125, 610)]
    draw.line(nodes, fill=rgb(MINT), width=13, joint="curve")
    labels = [("1", "전시"), ("2", "저녁"), ("3", "카페")]
    for (x, y), (number, label) in zip(nodes, labels):
        draw.ellipse((x - 31, y - 31, x + 31, y + 31), fill=rgb(CORAL if number == "2" else BLUE))
        draw_text(draw, (x, y - 2), number, 22, WHITE, True, anchor="mm")
        rounded(draw, (x + 48, y - 34, x + 225, y + 35), 18, WHITE, LINE)
        draw_text(draw, (x + 70, y - 14), label, 21, INK, True)
        draw_text(draw, (x + 70, y + 10), "이동·비용 포함", 14, GRAY)
    rounded(draw, (1035, 710, 1395, 775), 22, MINT)
    draw_text(draw, (1215, 742), "이 코스로 시작하기", 22, WHITE, True, anchor="mm")

    draw_text(draw, (95, 760), "AI COURSE  ×  LIVE REPLAN  ×  COMPLETION NETWORK", 18, "95DCD5", True)
    image.save(path, quality=95)
    return path


def make_problem_journey() -> Path:
    image, draw, path = canvas("problem_journey.png", (1600, 530), LIGHT)
    draw_text(draw, (60, 45), "데이트 계획은 다섯 번의 조립을 요구한다", 40, NAVY, True)
    stages = [
        ("1", "영감 찾기", "SNS·블로그에서\n후보를 저장"),
        ("2", "정보 맞추기", "지도·예약 앱에서\n거리와 영업 확인"),
        ("3", "둘이 합의하기", "취향·예산을\n메신저로 조정"),
        ("4", "현장 대처", "휴무·대기·날씨에\n다시 검색"),
        ("5", "경험 남기기", "사진은 남지만\n코스는 사라짐"),
    ]
    x_positions = [65, 370, 675, 980, 1285]
    for index, ((number, title, body), x) in enumerate(zip(stages, x_positions)):
        fill = WHITE if index in (0, 4) else PALE_CORAL
        rounded(draw, (x, 135, x + 250, 410), 28, fill, LINE)
        draw.ellipse((x + 24, 162, x + 78, 216), fill=rgb(CORAL if index > 0 else BLUE))
        draw_text(draw, (x + 51, 188), number, 20, WHITE, True, anchor="mm")
        draw_text(draw, (x + 28, 245), title, 25, NAVY, True)
        draw_text(draw, (x + 28, 300), body, 18, GRAY, False, 195, 8)
        if index < 4:
            arrow(draw, (x + 260, 275), (x + 294, 275), CORAL, 5)
    draw_text(draw, (800, 480), "문제는 장소 부족이 아니라, 실행 가능한 코스로 묶는 과정의 단절이다.",
              24, NAVY, True, anchor="mm")
    image.save(path, quality=95)
    return path


def make_product_flow() -> Path:
    image, draw, path = canvas("product_flow.png", (1600, 760), WHITE)
    draw_text(draw, (65, 42), "조건 한 번, 실행 가능한 코스 세 개", 42, NAVY, True)
    draw_text(draw, (65, 98), "검색 결과가 아니라 바로 출발할 수 있는 계획을 제공한다.", 22, GRAY)

    panels = [(70, 160, 485, 700), (590, 160, 1005, 700), (1110, 160, 1525, 700)]
    titles = [("01", "조건 입력"), ("02", "3개 코스 비교"), ("03", "지도에서 실행")]
    for panel, (number, title) in zip(panels, titles):
        rounded(draw, panel, 34, LIGHT, LINE)
        draw_text(draw, (panel[0] + 30, panel[1] + 35), number, 18, MINT, True)
        draw_text(draw, (panel[0] + 30, panel[1] + 70), title, 28, NAVY, True)

    # Input panel
    chips = ["성수", "토요일 16:00", "8만원", "전시·카페", "대중교통", "매운 음식 제외"]
    y = 285
    for idx, chip in enumerate(chips):
        row_y = y + (idx // 2) * 72
        col_x = 100 + (idx % 2) * 175
        rounded(draw, (col_x, row_y, col_x + 155, row_y + 50), 16,
                PALE_MINT if idx in (0, 3) else WHITE, MINT if idx in (0, 3) else LINE)
        draw_text(draw, (col_x + 77, row_y + 25), chip, 16, INK, idx in (0, 3), anchor="mm")
    rounded(draw, (110, 580, 445, 640), 20, MINT)
    draw_text(draw, (277, 610), "코스 추천받기", 20, WHITE, True, anchor="mm")

    # Course cards
    cards = [
        ("A", "전시로 시작하는 저녁", "3시간 40분 · 7.6만원"),
        ("B", "산책이 있는 성수 코스", "4시간 10분 · 6.8만원"),
        ("C", "비 오는 날 실내 코스", "3시간 20분 · 8.1만원"),
    ]
    y = 280
    for idx, (letter, title, meta) in enumerate(cards):
        top = y + idx * 105
        rounded(draw, (620, top, 975, top + 82), 18, WHITE, MINT if idx == 0 else LINE, 3 if idx == 0 else 2)
        draw.ellipse((642, top + 18, 686, top + 62), fill=rgb(MINT if idx == 0 else BLUE))
        draw_text(draw, (664, top + 40), letter, 17, WHITE, True, anchor="mm")
        draw_text(draw, (706, top + 17), title, 18, INK, True)
        draw_text(draw, (706, top + 49), meta, 15, GRAY)
    draw_text(draw, (620, 620), "각 코스에 장소·순서·비용·시간·이동·추천 이유를 함께 제시", 15, GRAY, False, 345)

    # Route panel
    route = [(1190, 300), (1415, 385), (1220, 535)]
    draw.line(route, fill=rgb(MINT), width=12, joint="curve")
    for idx, (x, y) in enumerate(route, 1):
        draw.ellipse((x - 29, y - 29, x + 29, y + 29), fill=rgb(CORAL if idx == 2 else BLUE))
        draw_text(draw, (x, y - 2), str(idx), 19, WHITE, True, anchor="mm")
    draw_text(draw, (1170, 590), "전시 → 저녁 → 카페", 21, NAVY, True)
    draw_text(draw, (1170, 628), "경로 시작 · 장소 교체 · 남은 일정 재계획", 16, GRAY)

    arrow(draw, (505, 430), (565, 430), MINT, 7)
    arrow(draw, (1025, 430), (1085, 430), MINT, 7)
    image.save(path, quality=95)
    return path


def make_execution_loop() -> Path:
    image, draw, path = canvas("execution_loop.png", (1600, 540), LIGHT)
    draw_text(draw, (65, 42), "계획 이후가 제품의 시작이다", 42, NAVY, True)
    draw_text(draw, (65, 98), "선택부터 완주까지의 행동이 다음 추천을 더 정확하게 만든다.", 22, GRAY)
    steps = [
        ("1", "선택·공유", "둘이 코스를 확정"),
        ("2", "출발", "지도에서 경로 시작"),
        ("3", "도착·대체", "변수 발생 시 교체"),
        ("4", "완주·기록", "사진·후기·지출"),
        ("5", "따라가기", "검증 코스 재사용"),
    ]
    xs = [80, 390, 700, 1010, 1320]
    for idx, ((number, title, body), x) in enumerate(zip(steps, xs)):
        rounded(draw, (x, 190, x + 220, 390), 28, WHITE, MINT if idx in (2, 3) else LINE, 3 if idx in (2, 3) else 2)
        draw.ellipse((x + 76, 150, x + 144, 218), fill=rgb(CORAL if idx in (2, 3) else BLUE))
        draw_text(draw, (x + 110, 184), number, 22, WHITE, True, anchor="mm")
        draw_text(draw, (x + 110, 255), title, 23, NAVY, True, anchor="mm")
        draw_text(draw, (x + 110, 315), body, 17, GRAY, False, 180, 6, anchor="mm", align="center")
        if idx < 4:
            arrow(draw, (x + 230, 290), (x + 300, 290), MINT, 7)
    draw.arc((70, 380, 1530, 660), start=5, end=175, fill=rgb(MINT), width=7)
    arrow(draw, (104, 454), (82, 417), MINT, 7)
    draw_text(draw, (800, 475), "완주 데이터 → 코스 품질 점수 → 다음 추천 개선", 23, MINT, True, anchor="mm")
    image.save(path, quality=95)
    return path


def make_value_moat() -> Path:
    image, draw, path = canvas("value_moat.png", (1600, 620), WHITE)
    draw_text(draw, (65, 40), "고객이 머무는 이유와 사업이 방어되는 이유", 42, NAVY, True)
    columns = [
        (70, CORAL, "처음 쓰는 이유", "흩어진 검색과 조립을 줄이고\n두 사람이 바로 고를 3개 코스를 받는다.",
         "계획 부담 감소 · 실패 확률 감소"),
        (555, BLUE, "다시 쓰는 이유", "공동 취향과 이전 선택이 쌓여\n다음 코스가 빨라지고 더 잘 맞는다.",
         "커플 프로필 · 실시간 재계획 · 추억 보관"),
        (1040, MINT, "우리 것을 고르는 이유", "영업 중인 장소와 실제 동선을 검증하고\n완주 기록으로 코스 품질을 보여준다.",
         "장소가 아니라 완주된 코스를 추천"),
    ]
    for x, accent, title, body, footer in columns:
        rounded(draw, (x, 135, x + 430, 535), 30, LIGHT, LINE)
        draw.rectangle((x, 135, x + 430, 148), fill=rgb(accent))
        draw_text(draw, (x + 30, 190), title, 27, NAVY, True)
        draw_text(draw, (x + 30, 260), body, 20, INK, False, 360, 10)
        rounded(draw, (x + 28, 430, x + 402, 500), 18, WHITE, accent)
        draw_text(draw, (x + 215, 466), footer, 16, accent, True, 330, 5, anchor="mm", align="center")
    image.save(path, quality=95)
    return path


def make_market() -> Path:
    image, draw, path = canvas("market.png", (1600, 620), WHITE)
    draw_text(draw, (65, 38), "큰 시장을 주장하기보다, 집중 가능한 이용자부터 잡는다", 40, NAVY, True)
    draw_text(draw, (65, 92), "인구 기준 시장과 실제 확보 목표를 분리한 보수적 접근", 21, GRAY)

    funnel = [
        (160, 190, 950, 300, PALE_BLUE, BLUE, "TAM  전국 20~39세", "1,225.9만 명"),
        (245, 315, 865, 425, PALE_MINT, MINT, "SAM  수도권 20~39세", "693.0만 명"),
        (355, 440, 755, 550, PALE_CORAL, CORAL, "3년 SOM 목표", "MAU 7만 명"),
    ]
    for x1, y1, x2, y2, fill, accent, label, value in funnel:
        rounded(draw, (x1, y1, x2, y2), 22, fill, accent, 2)
        draw_text(draw, (x1 + 34, y1 + 25), label, 19, accent, True)
        draw_text(draw, (x2 - 35, y1 + 55), value, 30, NAVY, True, anchor="rm")

    rounded(draw, (1030, 170, 1530, 550), 30, DEEP)
    draw_text(draw, (1080, 215), "시장 진입 타이밍", 27, WHITE, True)
    stats = [
        ("97.3%", "2024 스마트폰 보유율"),
        ("44.5%", "2025 생성형 AI 경험률"),
        ("18.7만원", "2024 월평균 여가비"),
    ]
    y = 285
    for value, label in stats:
        draw_text(draw, (1080, y), value, 31, MINT, True)
        draw_text(draw, (1245, y + 4), label, 17, "D6E3F1")
        y += 90
    draw_text(draw, (1080, 490), "모바일·AI 이용 기반 위에서\n반복 여가 의사결정을 해결", 18, WHITE, False, 390, 8)
    image.save(path, quality=95)
    return path


def make_competition() -> Path:
    image, draw, path = canvas("competition.png", (1600, 650), WHITE)
    draw_text(draw, (65, 35), "경쟁의 중심은 ‘추천’이 아니라 ‘실행과 검증’이다", 41, NAVY, True)
    left, top, right, bottom = 150, 145, 1480, 565
    draw.line((left, bottom, right, bottom), fill=rgb(NAVY), width=4)
    draw.line((left, bottom, left, top), fill=rgb(NAVY), width=4)
    arrow(draw, (right - 35, bottom), (right + 10, bottom), NAVY, 4)
    arrow(draw, (left, top + 35), (left, top - 10), NAVY, 4)
    draw_text(draw, (left, bottom + 35), "장소 발견", 17, GRAY)
    draw_text(draw, (right, bottom + 35), "코스 실행", 17, GRAY, anchor="ra")
    draw_text(draw, (left - 25, bottom), "정적 콘텐츠", 17, GRAY, anchor="rs")
    draw_text(draw, (left - 25, top), "행동 검증", 17, GRAY, anchor="rs")

    points = [
        (390, 430, "Instagram·블로그", GRAY, 18),
        (510, 300, "데이트립", BLUE, 18),
        (720, 350, "데이트팝", BLUE, 19),
        (1010, 420, "네이버·카카오 지도", GRAY, 18),
        (1120, 265, "AI 코스 플래너", CORAL, 18),
    ]
    for x, y, label, color, size in points:
        draw.ellipse((x - size, y - size, x + size, y + size), fill=rgb(color))
        draw_text(draw, (x + 25, y - 12), label, 16, INK, True)

    rounded(draw, (1110, 155, 1450, 245), 22, PALE_MINT, MINT, 4)
    draw.ellipse((1135, 182, 1177, 224), fill=rgb(MINT))
    draw_text(draw, (1195, 172), "오늘!뭐해?", 23, NAVY, True)
    draw_text(draw, (1195, 207), "실행 + 완주 데이터", 16, MINT, True)
    draw_text(draw, (225, 585), "발견 서비스는 많다. 오늘!뭐해?는 두 사람이 고르고, 출발하고, 완주하는 전 과정을 제품화한다.",
              20, NAVY, True)
    image.save(path, quality=95)
    return path


def make_revenue() -> Path:
    image, draw, path = canvas("revenue.png", (1600, 600), LIGHT)
    draw_text(draw, (65, 35), "고객 가치가 커질수록 거래와 매출도 함께 커진다", 41, NAVY, True)
    streams = [
        (70, CORAL, "소비자 프리미엄", "월 5,900원", "공동 취향 프로필\n실시간 재계획\n비공개 추억 보관"),
        (560, BLUE, "예약·제휴", "거래 수수료", "식당·전시·체험 예약\n코스 묶음 상품\n성과 기반 정산"),
        (1050, MINT, "로컬 파트너", "캠페인·도구", "방문 성과 대시보드\n재방문 캠페인\n명확히 표시된 스폰서십"),
    ]
    for x, accent, title, price, body in streams:
        rounded(draw, (x, 145, x + 420, 500), 30, WHITE, LINE)
        draw.rectangle((x, 145, x + 420, 158), fill=rgb(accent))
        draw_text(draw, (x + 30, 198), title, 27, NAVY, True)
        draw_text(draw, (x + 30, 248), price, 22, accent, True)
        draw_text(draw, (x + 30, 310), body, 19, INK, False, 350, 10)
    arrow(draw, (500, 325), (545, 325), MINT, 7)
    arrow(draw, (990, 325), (1035, 325), MINT, 7)
    draw_text(draw, (800, 552), "무료 핵심 경험 → 반복 사용 → 예약·결제 → 파트너 성과 → 더 좋은 코스 공급", 21, NAVY, True, anchor="mm")
    image.save(path, quality=95)
    return path


def make_quality() -> Path:
    image, draw, path = canvas("quality.png", (1600, 560), WHITE)
    draw_text(draw, (65, 35), "AI는 아이디어를 내고, 품질 게이트가 출발 가능성을 보증한다", 40, NAVY, True)
    stages = [
        ("1", "조건 해석", "지역·시간·예산\n두 사람 취향"),
        ("2", "후보 생성", "코스 3개\n대체 장소 포함"),
        ("3", "장소 검증", "좌표·영업·가격\n중복·폐업 제거"),
        ("4", "동선 검증", "이동시간·순서\n예산 초과 차단"),
        ("5", "실행 학습", "도착·대체·완주\n다음 추천 반영"),
    ]
    xs = [65, 370, 675, 980, 1285]
    for idx, ((number, title, body), x) in enumerate(zip(stages, xs)):
        rounded(draw, (x, 170, x + 250, 430), 28,
                PALE_MINT if idx in (2, 3, 4) else LIGHT,
                MINT if idx in (2, 3, 4) else LINE, 3 if idx in (2, 3, 4) else 2)
        draw.ellipse((x + 25, 195, x + 83, 253), fill=rgb(MINT if idx >= 2 else BLUE))
        draw_text(draw, (x + 54, 224), number, 20, WHITE, True, anchor="mm")
        draw_text(draw, (x + 25, 285), title, 23, NAVY, True)
        draw_text(draw, (x + 25, 335), body, 17, GRAY, False, 195, 7)
        if idx < 4:
            arrow(draw, (x + 260, 300), (x + 294, 300), MINT, 6)
    draw_text(draw, (800, 500), "핵심 품질지표: 추천 성공률 · 무효 장소 비율 · 예산 오차 · 코스 시작률 · 완주율 · 현장 교체율",
              19, NAVY, True, anchor="mm")
    image.save(path, quality=95)
    return path


def make_roadmap() -> Path:
    image, draw, path = canvas("roadmap.png", (1600, 600), LIGHT)
    draw_text(draw, (65, 35), "24개월: 제품 출시보다 ‘완주 데이터가 도는 구조’를 먼저 만든다", 40, NAVY, True)
    phases = [
        ("0–6개월", "제품 기반", "Android 정식 제품\n4개 거점 지역\n코스 생성·실행·기록", BLUE),
        ("7–12개월", "시장 검증", "공개 출시\n공유·따라가기 성장\n완주율 개선", MINT),
        ("13–18개월", "수익 검증", "프리미엄 구독\n예약·제휴 연동\n파트너 60곳", CORAL),
        ("19–24개월", "수도권 확장", "MAU 3.5만 목표\n지역 확장\n코스 묶음 상품", GOLD),
    ]
    x = 70
    for idx, (period, title, body, accent) in enumerate(phases):
        rounded(draw, (x, 160, x + 345, 485), 30, WHITE, LINE)
        draw.rectangle((x, 160, x + 345, 174), fill=rgb(accent))
        draw_text(draw, (x + 28, 210), period, 18, accent, True)
        draw_text(draw, (x + 28, 252), title, 27, NAVY, True)
        draw_text(draw, (x + 28, 320), body, 19, INK, False, 285, 10)
        if idx < 3:
            arrow(draw, (x + 355, 322), (x + 385, 322), MINT, 6)
        x += 390
    draw_text(draw, (800, 545), "3년차 목표: 수도권 20~39세의 약 1%에 해당하는 MAU 7만 명", 21, NAVY, True, anchor="mm")
    image.save(path, quality=95)
    return path


def make_funding() -> Path:
    image, draw, path = canvas("funding.png", (1600, 470), WHITE)
    draw_text(draw, (65, 35), "1차 조달 7억원 · 18개월 핵심 지표 검증", 40, NAVY, True)
    allocations = [
        ("제품·인력", 45, BLUE),
        ("성장·파트너", 20, MINT),
        ("데이터·클라우드", 15, CORAL),
        ("신뢰·운영", 12, GOLD),
        ("예비비", 8, GRAY),
    ]
    x, y, total_width = 70, 180, 1460
    cursor = x
    for label, percent, color in allocations:
        width = int(total_width * percent / 100)
        draw.rectangle((cursor, y, cursor + width, y + 95), fill=rgb(color))
        if width > 140:
            draw_text(draw, (cursor + width / 2, y + 34), f"{percent}%", 24, WHITE, True, anchor="mm")
        cursor += width
    cursor = x
    for label, percent, color in allocations:
        width = int(total_width * percent / 100)
        draw.ellipse((cursor + 5, 320, cursor + 27, 342), fill=rgb(color))
        draw_text(draw, (cursor + 36, 319), f"{label} {percent}%", 15, INK, True)
        cursor += width
    draw_text(draw, (70, 405), "도달 목표  Android 공개 출시 · MAU 2만 · 시작 대비 완주율 50% · 파트너 60곳 · 구독·예약 매출 개시",
              20, NAVY, True)
    image.save(path, quality=95)
    return path


def make_financial() -> Path:
    image, draw, path = canvas("financial.png", (1600, 650), WHITE)
    draw_text(draw, (65, 35), "기준 시나리오: 5년차 손익분기와 반복매출 구조", 40, NAVY, True)
    draw_text(draw, (65, 88), "단위: 억원 · 매출은 구독, 예약·제휴, 파트너 매출의 합계", 18, GRAY)

    chart_left, chart_top, chart_right, chart_bottom = 130, 165, 1490, 555
    max_value = 22
    for value in range(0, 23, 5):
        y = chart_bottom - int((value / max_value) * (chart_bottom - chart_top))
        draw.line((chart_left, y, chart_right, y), fill=rgb(LINE), width=2)
        draw_text(draw, (chart_left - 18, y), str(value), 14, GRAY, anchor="rm")
    years = ["1년차", "2년차", "3년차", "4년차", "5년차"]
    revenue = [0.3, 1.6, 4.2, 9.7, 20.0]
    cost = [3.8, 6.0, 7.8, 10.0, 13.5]
    group_width = (chart_right - chart_left) / len(years)
    for idx, year in enumerate(years):
        center = chart_left + group_width * (idx + 0.5)
        bar_width = 54
        revenue_height = (revenue[idx] / max_value) * (chart_bottom - chart_top)
        cost_height = (cost[idx] / max_value) * (chart_bottom - chart_top)
        draw.rounded_rectangle((center - 65, chart_bottom - revenue_height,
                                center - 11, chart_bottom), radius=8, fill=rgb(MINT))
        draw.rounded_rectangle((center + 11, chart_bottom - cost_height,
                                center + 65, chart_bottom), radius=8, fill=rgb(NAVY))
        draw_text(draw, (center - 38, chart_bottom - revenue_height - 16), f"{revenue[idx]:.1f}", 14, MINT, True, anchor="mm")
        draw_text(draw, (center + 38, chart_bottom - cost_height - 16), f"{cost[idx]:.1f}", 14, NAVY, True, anchor="mm")
        draw_text(draw, (center, chart_bottom + 30), year, 16, INK, True, anchor="mm")
    draw.ellipse((1150, 110, 1170, 130), fill=rgb(MINT))
    draw_text(draw, (1180, 108), "매출", 15, INK, True)
    draw.ellipse((1255, 110, 1275, 130), fill=rgb(NAVY))
    draw_text(draw, (1285, 108), "영업비용", 15, INK, True)
    rounded(draw, (1170, 565, 1490, 625), 18, PALE_MINT, MINT)
    draw_text(draw, (1330, 595), "5년차 영업이익 6.5억원", 19, MINT, True, anchor="mm")
    image.save(path, quality=95)
    return path


def make_standard_service_flow() -> Path:
    """Create a high-resolution, low-text service flow that survives Word scaling."""
    image, draw, path = canvas("service_flow_standard.png", (2800, 980), WHITE)
    cards = [
        (90, "01", "데이트 전", ["조건 입력과 장소 검증", "3개 코스 비교·공동 선택", "시간·예산·동선 확정"], BLUE, PALE_BLUE),
        (1015, "02", "데이트 중", ["지도에서 코스 실행", "휴무·대기·날씨 변화 대응", "남은 일정 즉시 재계획"], CORAL, PALE_CORAL),
        (1940, "03", "데이트 후", ["완주·지출·후기 기록", "공개 코스 따라가기", "다음 추천 개인화"], MINT, PALE_MINT),
    ]
    for x, number, title, lines, accent, fill in cards:
        rounded(draw, (x, 80, x + 770, 760), 42, fill, LINE, 4)
        draw.ellipse((x + 58, 135, x + 180, 257), fill=rgb(accent))
        draw_text(draw, (x + 119, 194), number, 48, WHITE, True, anchor="mm")
        draw_text(draw, (x + 220, 147), title, 70, NAVY, True)
        for idx, line in enumerate(lines):
            y = 330 + idx * 122
            draw.ellipse((x + 66, y + 8, x + 88, y + 30), fill=rgb(accent))
            draw_text(draw, (x + 120, y), line, 53, INK, idx == 0)
    arrow(draw, (875, 420), (980, 420), MINT, 12)
    arrow(draw, (1800, 420), (1905, 420), MINT, 12)
    rounded(draw, (280, 825, 2520, 930), 34, NAVY)
    draw_text(
        draw,
        (1400, 877),
        "선택 → 출발 → 도착 → 교체 → 완주 데이터가 다음 코스의 실행 가능성을 높인다",
        54,
        WHITE,
        True,
        anchor="mm",
    )
    image.save(path, quality=95)
    return path


def make_standard_market_funnel() -> Path:
    """Create a simple TAM/SAM/SOM funnel without small-print collisions."""
    image, draw, path = canvas("market_funnel_standard.png", (2800, 940), WHITE)
    levels = [
        ((180, 70, 2620, 300), PALE_BLUE, BLUE, "TAM", "전국 20~39세 잠재 이용자", "1,225.9만 명"),
        ((430, 350, 2370, 580), PALE_MINT, MINT, "SAM", "서울·경기·인천 20~39세", "693.0만 명"),
        ((780, 630, 2020, 860), PALE_CORAL, CORAL, "3년 SOM", "도달 가능한 활성 이용자 목표", "MAU 7만 명"),
    ]
    for box, fill, accent, label, description, value in levels:
        rounded(draw, box, 40, fill, accent, 5)
        x1, y1, x2, y2 = box
        draw_text(draw, (x1 + 70, y1 + 55), label, 56, accent, True)
        draw_text(draw, (x1 + 70, y1 + 132), description, 48, GRAY)
        draw_text(draw, (x2 - 70, (y1 + y2) // 2), value, 80, NAVY, True, anchor="rm")
    image.save(path, quality=95)
    return path


def make_standard_financial_chart() -> Path:
    """Create a clean revenue/cost chart; profit remains in the native Word table."""
    image, draw, path = canvas("financial_chart_standard.png", (2800, 1260), WHITE)
    revenues = [0.3, 1.6, 4.2, 9.7, 20.0]
    costs = [3.8, 6.0, 7.8, 10.0, 13.5]
    years = ["1년차", "2년차", "3년차", "4년차", "5년차"]
    left, right, top, baseline = 190, 2640, 170, 1050
    chart_height = baseline - top
    max_value = 22.0

    for tick in (0, 5, 10, 15, 20):
        y = baseline - int(tick / max_value * chart_height)
        draw.line((left, y, right, y), fill=rgb(LINE), width=3)
        draw_text(draw, (left - 35, y), str(tick), 40, GRAY, anchor="rm")

    draw.ellipse((1850, 62, 1900, 112), fill=rgb(MINT))
    draw_text(draw, (1925, 69), "매출", 44, NAVY, True)
    draw.ellipse((2170, 62, 2220, 112), fill=rgb(NAVY))
    draw_text(draw, (2245, 69), "영업비용", 44, NAVY, True)

    group_width = (right - left) / len(years)
    bar_width = 145
    for idx, year in enumerate(years):
        center = int(left + group_width * (idx + 0.5))
        values = [(revenues[idx], MINT, center - 175), (costs[idx], NAVY, center + 30)]
        for value, color, x in values:
            height = int(value / max_value * chart_height)
            rounded(draw, (x, baseline - height, x + bar_width, baseline), 18, color)
            draw_text(draw, (x + bar_width // 2, baseline - height - 28), f"{value:.1f}", 42, color, True, anchor="mm")
        draw_text(draw, (center, baseline + 82), year, 48, INK, True, anchor="mm")

    draw_text(draw, (left, 70), "단위: 억원 · 기준 시나리오", 40, GRAY)
    image.save(path, quality=95)
    return path


# ---------- DOCX helpers ----------


def doc_rgb(value: str) -> RGBColor:
    return RGBColor(*rgb(value))


def set_run_font(run, size: float | None = None, color: str = INK,
                 bold: bool | None = None, italic: bool | None = None) -> None:
    run.font.name = "맑은 고딕"
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), "Malgun Gothic")
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Malgun Gothic")
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "맑은 고딕")
    if size is not None:
        run.font.size = Pt(size)
    run.font.color.rgb = doc_rgb(color)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_para(doc: Document, text: str = "", size: float = 10.5, color: str = INK,
             bold: bool = False, italic: bool = False,
             align: WD_ALIGN_PARAGRAPH = WD_ALIGN_PARAGRAPH.LEFT,
             before: float = 0, after: float = 6, line: float = 1.25,
             keep_with_next: bool = False) -> object:
    paragraph = doc.add_paragraph()
    paragraph.alignment = align
    paragraph.paragraph_format.space_before = Pt(before)
    paragraph.paragraph_format.space_after = Pt(after)
    paragraph.paragraph_format.line_spacing = line
    paragraph.paragraph_format.keep_with_next = keep_with_next
    run = paragraph.add_run(text)
    set_run_font(run, size, color, bold, italic)
    return paragraph


def add_rich_para(doc: Document, parts: list[tuple[str, bool, str]], size: float = 10.5,
                  after: float = 6, line: float = 1.25,
                  align: WD_ALIGN_PARAGRAPH = WD_ALIGN_PARAGRAPH.LEFT) -> object:
    paragraph = doc.add_paragraph()
    paragraph.alignment = align
    paragraph.paragraph_format.space_after = Pt(after)
    paragraph.paragraph_format.line_spacing = line
    for text, bold, color in parts:
        run = paragraph.add_run(text)
        set_run_font(run, size, color, bold)
    return paragraph


def add_bullet(doc: Document, text: str, size: float = 10.3, color: str = INK,
               after: float = 3, level: int = 0) -> object:
    paragraph = doc.add_paragraph(style="List Bullet")
    paragraph.paragraph_format.left_indent = Cm(0.55 + level * 0.5)
    paragraph.paragraph_format.first_line_indent = Cm(-0.28)
    paragraph.paragraph_format.space_after = Pt(after)
    paragraph.paragraph_format.line_spacing = 1.18
    run = paragraph.add_run(text)
    set_run_font(run, size, color)
    return paragraph


def add_heading(doc: Document, text: str, level: int = 1, before: float | None = None,
                after: float | None = None) -> object:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.keep_with_next = True
    paragraph.paragraph_format.space_before = Pt(before if before is not None else (8 if level == 1 else 5))
    paragraph.paragraph_format.space_after = Pt(after if after is not None else (8 if level == 1 else 4))
    run = paragraph.add_run(text)
    set_run_font(run, 17 if level == 1 else 12.5, NAVY if level == 1 else BLUE, True)
    return paragraph


def add_kicker(doc: Document, text: str) -> object:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(4)
    run = paragraph.add_run(text.upper())
    set_run_font(run, 8.5, MINT, True)
    return paragraph


def shade_cell(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top: int = 90, start: int = 110,
                     bottom: int = 90, end: int = 110) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_cell_border(cell, color: str = LINE, size: int = 6) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = borders.find(qn(f"w:{edge}"))
        if tag is None:
            tag = OxmlElement(f"w:{edge}")
            borders.append(tag)
        tag.set(qn("w:val"), "single")
        tag.set(qn("w:sz"), str(size))
        tag.set(qn("w:color"), color)


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_row_cant_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    tr_pr.append(cant_split)


def set_fixed_table_geometry(table, widths_cm: list[float]) -> None:
    """Keep tblW, tblGrid and tcW in sync so Word never reflows columns."""
    widths_twips = [int(width * 567) for width in widths_cm]
    total_width = sum(widths_twips)
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(total_width))
    tbl_w.set(qn("w:type"), "dxa")

    tbl_layout = tbl_pr.first_child_found_in("w:tblLayout")
    if tbl_layout is None:
        tbl_layout = OxmlElement("w:tblLayout")
        tbl_pr.append(tbl_layout)
    tbl_layout.set(qn("w:type"), "fixed")

    tbl_grid = table._tbl.tblGrid
    for child in list(tbl_grid):
        tbl_grid.remove(child)
    for width in widths_twips:
        grid_col = OxmlElement("w:gridCol")
        grid_col.set(qn("w:w"), str(width))
        tbl_grid.append(grid_col)

    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            width = widths_twips[idx]
            cell.width = Cm(widths_cm[idx])
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.first_child_found_in("w:tcW")
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(width))
            tc_w.set(qn("w:type"), "dxa")


def add_table(doc: Document, headers: list[str], rows: list[list[str]],
              widths_cm: list[float] | None = None, font_size: float = 9.0) -> object:
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    resolved_widths = widths_cm or [16.8 / len(headers)] * len(headers)
    set_repeat_table_header(table.rows[0])
    for idx, header in enumerate(headers):
        cell = table.rows[0].cells[idx]
        shade_cell(cell, NAVY)
        set_cell_border(cell, NAVY)
        set_cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        cell.width = Cm(resolved_widths[idx])
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_after = Pt(0)
        run = paragraph.add_run(header)
        set_run_font(run, font_size, WHITE, True)
    for row_idx, values in enumerate(rows):
        row_cells = table.add_row().cells
        set_row_cant_split(table.rows[-1])
        for idx, value in enumerate(values):
            cell = row_cells[idx]
            shade_cell(cell, WHITE if row_idx % 2 == 0 else LIGHT)
            set_cell_border(cell, LINE, 4)
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            cell.width = Cm(resolved_widths[idx])
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(0)
            paragraph.paragraph_format.line_spacing = 1.12
            run = paragraph.add_run(value)
            set_run_font(run, font_size, INK, idx == 0)
    set_fixed_table_geometry(table, resolved_widths)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return table


def add_callout(doc: Document, title: str, body: str, fill: str = PALE_MINT,
                accent: str = MINT) -> object:
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    cell = table.cell(0, 0)
    shade_cell(cell, fill)
    set_cell_border(cell, accent, 10)
    set_cell_margins(cell, 130, 180, 130, 180)
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_after = Pt(3)
    run = paragraph.add_run(title)
    set_run_font(run, 10.5, accent, True)
    paragraph = cell.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.line_spacing = 1.25
    run = paragraph.add_run(body)
    set_run_font(run, 10.5, INK)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return table


def add_image(doc: Document, path: Path, width_cm: float = 17.0,
              after: float = 5) -> object:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_after = Pt(after)
    run = paragraph.add_run()
    run.add_picture(str(path), width=Cm(width_cm))
    return paragraph


def add_source_line(doc: Document, text: str) -> object:
    return add_para(doc, text, size=7.6, color=GRAY, after=4, line=1.15)


def add_hyperlink(paragraph, text: str, url: str, color: str = BLUE) -> None:
    part = paragraph.part
    relationship_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), relationship_id)
    new_run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")
    r_fonts = OxmlElement("w:rFonts")
    r_fonts.set(qn("w:ascii"), "Malgun Gothic")
    r_fonts.set(qn("w:hAnsi"), "Malgun Gothic")
    r_fonts.set(qn("w:eastAsia"), "맑은 고딕")
    r_pr.append(r_fonts)
    c = OxmlElement("w:color")
    c.set(qn("w:val"), color)
    r_pr.append(c)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    r_pr.append(underline)
    size = OxmlElement("w:sz")
    size.set(qn("w:val"), "17")
    r_pr.append(size)
    new_run.append(r_pr)
    text_node = OxmlElement("w:t")
    text_node.text = text
    new_run.append(text_node)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def add_page_break(doc: Document) -> None:
    paragraph = doc.add_paragraph()
    paragraph.add_run().add_break(WD_BREAK.PAGE)


def add_page_title(doc: Document, number: str, title: str, lead: str | None = None) -> None:
    add_kicker(doc, number)
    add_heading(doc, title, 1, before=0, after=5)
    if lead:
        add_para(doc, lead, size=11.1, color=GRAY, after=9, line=1.28)


def add_section_title(doc: Document, number: str, title: str, lead: str | None = None) -> None:
    add_heading(doc, f"{number}. {title}" if number else title, 1, before=0, after=5)
    if lead:
        add_para(doc, lead, size=10.8, color=GRAY, after=9, line=1.28)


def add_caption(doc: Document, text: str) -> object:
    return add_para(
        doc,
        text,
        size=8.2,
        color=GRAY,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        after=7,
        line=1.05,
    )


def add_toc_entry(doc: Document, title: str, page: str, level: int = 0) -> object:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Cm(level * 0.55)
    paragraph.paragraph_format.space_after = Pt(7 if level == 0 else 4)
    paragraph.paragraph_format.tab_stops.add_tab_stop(
        Cm(16.3), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
    )
    run = paragraph.add_run(title)
    set_run_font(run, 10.8 if level == 0 else 9.7, NAVY if level == 0 else GRAY, level == 0)
    run = paragraph.add_run(f"\t{page}")
    set_run_font(run, 9.5, GRAY, False)
    return paragraph


def add_reference_note(doc: Document, text: str) -> object:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(3)
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.line_spacing = 1.05
    run = paragraph.add_run(text)
    set_run_font(run, 7.5, GRAY)
    return paragraph


def add_field(paragraph, field_code: str) -> None:
    run = paragraph.add_run()
    fld_char_1 = OxmlElement("w:fldChar")
    fld_char_1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = field_code
    fld_char_2 = OxmlElement("w:fldChar")
    fld_char_2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char_1)
    run._r.append(instr_text)
    run._r.append(fld_char_2)


def configure_document(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(1.55)
    section.bottom_margin = Cm(1.45)
    section.left_margin = Cm(1.85)
    section.right_margin = Cm(1.85)
    section.header_distance = Cm(0.65)
    section.footer_distance = Cm(0.65)
    section.different_first_page_header_footer = True

    settings = doc.settings.element
    compat = settings.find(qn("w:compat"))
    if compat is not None:
        for item in compat.findall(qn("w:compatSetting")):
            if item.get(qn("w:name")) == "compatibilityMode":
                item.set(qn("w:val"), "15")
    if settings.find(qn("w:doNotCompressPictures")) is None:
        no_compress = OxmlElement("w:doNotCompressPictures")
        no_compress.set(qn("w:val"), "true")
        settings.append(no_compress)

    normal = doc.styles["Normal"]
    normal.font.name = "맑은 고딕"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Malgun Gothic")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Malgun Gothic")
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "맑은 고딕")
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = doc_rgb(INK)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.25

    for style_name in ("List Bullet", "List Number"):
        style = doc.styles[style_name]
        style.font.name = "맑은 고딕"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "맑은 고딕")
        style.font.size = Pt(10.3)

    header = section.header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hp.paragraph_format.space_after = Pt(0)
    run = hp.add_run("오늘!뭐해?  |  BUSINESS PLAN 2026")
    set_run_font(run, 7.8, GRAY, True)

    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.paragraph_format.space_after = Pt(0)
    run = fp.add_run("—  ")
    set_run_font(run, 8, MID)
    add_field(fp, "PAGE")
    run = fp.add_run("  —")
    set_run_font(run, 8, MID)

    # Cover must remain furniture-free.
    section.first_page_header.paragraphs[0].text = ""
    section.first_page_footer.paragraphs[0].text = ""


def build_document(assets: dict[str, Path]) -> Path:
    doc = Document()
    configure_document(doc)
    core_props = doc.core_properties
    core_props.title = "오늘!뭐해? 표준 사업기획서 2026"
    core_props.subject = "데이트 실행 플랫폼 사업기획서"
    core_props.author = "오늘!뭐해?"
    core_props.keywords = "데이트 코스, 실시간 재계획, 완주 데이터, 커뮤니티, Android"

    # Cover
    add_para(doc, "사업기획서 2026", size=10, color=MINT, bold=True, before=38, after=14)
    add_para(doc, "오늘!뭐해?", size=34, color=NAVY, bold=True, after=9)
    add_para(
        doc,
        "두 사람의 조건을 실행 가능한 데이트 코스로 바꾸고, 현장 변수까지 이어서 해결하는 데이트 실행 플랫폼",
        size=15,
        color=BLUE,
        bold=True,
        after=32,
        line=1.35,
    )
    cover_table = doc.add_table(rows=1, cols=1)
    cover_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cover_table.autofit = False
    cover_cell = cover_table.cell(0, 0)
    shade_cell(cover_cell, NAVY)
    set_cell_border(cover_cell, NAVY, 8)
    set_cell_margins(cover_cell, 360, 420, 360, 420)
    cover_cell.paragraphs[0].paragraph_format.space_after = Pt(16)
    run = cover_cell.paragraphs[0].add_run("서비스가 제공하는 한 번의 완결된 경험")
    set_run_font(run, 12, MINT, True)
    for title, body in [
        ("데이트 전", "조건 입력 · 실제 장소 검증 · 세 코스 비교 · 공동 선택"),
        ("데이트 중", "지도 실행 · 휴무·대기·날씨 변화에 따른 남은 일정 재계획"),
        ("데이트 후", "완주·지출·후기 기록 · 공개 코스 따라가기 · 다음 추천 개선"),
    ]:
        paragraph = cover_cell.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(10)
        run = paragraph.add_run(f"{title}  ")
        set_run_font(run, 11, WHITE, True)
        run = paragraph.add_run(body)
        set_run_font(run, 10.5, "DCE8F5")
    set_fixed_table_geometry(cover_table, [16.8])
    add_para(
        doc,
        "데이트 전 계획 · 현장 재계획 · 완주 코스 네트워크",
        size=10.5,
        color=NAVY,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        before=25,
        after=8,
    )
    add_para(doc, "2026년 7월", size=9.3, color=GRAY, align=WD_ALIGN_PARAGRAPH.CENTER, after=0)

    # Contents
    add_page_break(doc)
    add_section_title(doc, "", "목차", "일반적인 사업기획서 구조에 따라 사업성, 구매성, 실행 가능성을 한 흐름으로 설명한다.")
    toc = [
        ("Executive Summary", "3"),
        ("1. 사업 및 서비스 개요", "4"),
        ("2. 고객 문제 및 요구", "5"),
        ("3. 제품·서비스 구성", "6"),
        ("4. 핵심 고객가치 및 경쟁자산", "7"),
        ("5. 시장환경 및 진입 시점", "8"),
        ("6. 목표시장 및 고객전략", "9"),
        ("7. 경쟁환경 및 차별화", "10"),
        ("8. 비즈니스 모델", "11"),
        ("9. 마케팅 및 영업전략", "12"),
        ("10. 서비스 운영 및 품질관리", "13"),
        ("11. 추진일정 및 핵심지표", "14"),
        ("12. 조직·사업수행 역량 및 자금조달", "15"),
        ("13. 재무계획 및 위험관리", "16"),
        ("참고자료", "17"),
    ]
    for title, page in toc:
        add_toc_entry(doc, title, page)

    # Executive summary
    add_page_break(doc)
    add_section_title(doc, "", "Executive Summary", "오늘!뭐해?가 해결하는 문제, 제공하는 가치, 수익구조와 실행계획을 요약한다.")
    add_callout(
        doc,
        "사업 정의",
        "오늘!뭐해?는 지역·시간·예산과 두 사람의 취향을 바탕으로 실제 이용 가능한 장소를 연결한 데이트 코스를 제안하고, 현장에서 발생하는 휴무·대기·날씨 변화에 맞춰 남은 일정을 다시 구성하며, 완주 기록으로 다음 추천을 개선하는 데이트 실행 플랫폼이다.",
    )
    add_heading(doc, "사업 기회", 2)
    add_para(doc, "데이트 장소 정보는 풍부하지만 이용자는 여전히 SNS, 지도, 예약 서비스와 메신저를 오가며 여러 장소를 하나의 일정으로 조립한다. 한 사람이 계획 부담을 떠안고, 현장 변수가 생기면 검색부터 다시 시작하는 구조가 반복된다.")
    add_heading(doc, "초기 고객과 제품", 2)
    add_para(doc, "첫 고객은 수도권 주요 상권에서 주말 데이트를 계획하는 24~34세 커플이며, 그중 장소 탐색과 일정 조정을 주도하는 사람이 핵심 진입점이다. Android 앱은 조건 입력, 세 코스 비교, 공동 선택, 지도 실행, 현장 재계획, 완주 기록과 공개 코스 따라가기를 하나의 경험으로 연결한다.")
    add_heading(doc, "수익과 성장", 2)
    add_para(doc, "핵심 추천·실행 기능은 무료로 제공해 이용 습관과 완주 데이터를 만든다. 이후 월 5,900원 프리미엄, 예약·티켓 거래 수수료, 명확히 표시된 로컬 파트너 성과형 캠페인으로 수익을 다변화한다. 성수에서 코스 밀도와 반복 사용을 만든 뒤 연남·홍대, 강남, 잠실 순으로 확장한다.")
    add_table(doc, ["18개월 목표", "3년 목표", "5년 기준 시나리오", "1차 조달"], [["MAU 2만 · 파트너 60곳", "MAU 7만 · 유료전환 4%", "매출 20억원 · 영업이익 6.5억원", "7억원 · 18개월"]], [4.2, 4.2, 4.2, 4.2], 8.6)

    # 1. Business and service overview
    add_page_break(doc)
    add_section_title(doc, "1", "사업 및 서비스 개요", "장소 탐색을 넘어 두 사람이 실제로 끝까지 실행하는 데이트 경험을 설계한다.")
    add_image(doc, assets["service_flow"], 16.2, 3)
    add_caption(doc, "그림 1. 데이트 전·중·후를 연결하는 서비스 흐름")
    add_heading(doc, "사업 목적", 2)
    add_para(doc, "오늘!뭐해?의 목적은 더 많은 장소를 보여주는 것이 아니라, 두 사람에게 맞는 하루를 확정하고 현장에서 끝까지 이어지게 하는 것이다. 추천의 단위를 장소 한 곳이 아니라 식사·카페·활동·이동이 연결된 코스로 정의한다.")
    add_table(doc, ["서비스 구성", "주요 기능", "사업에서의 역할"], [
        ["Android 이용자 앱", "조건 입력, 코스 비교, 공동 선택, 지도 실행, 재계획, 기록·공유", "반복 사용과 결제의 중심"],
        ["추천·데이터 플랫폼", "장소 탐색·검증, 비용·시간·동선 계산, 완주 신호 학습", "추천 품질과 확장성 확보"],
        ["파트너·운영 도구", "장소 관리, 예약·캠페인 성과, 신고·콘텐츠 검수", "거래 매출과 서비스 신뢰 관리"],
    ], [4.1, 7.2, 5.5], 8.5)
    add_para(doc, "최종 서비스는 추천 화면 하나가 아니라 이용자 앱, 데이터 운영, 커뮤니티 신뢰, 파트너 거래가 함께 작동하는 상용 플랫폼을 목표로 한다.", size=9.8, color=GRAY, after=0)

    # 2. Customer problem and demand
    add_page_break(doc)
    add_section_title(doc, "2", "고객 문제 및 요구", "고객이 겪는 핵심 손실은 장소 부족이 아니라 계획 조립, 합의, 현장 대응의 단절이다.")
    add_heading(doc, "대표 사용 상황", 2)
    add_para(doc, "금요일 밤, 내일 오후 네 시간의 데이트를 정해야 한다. 한 사람은 전시를 원하고 다른 사람은 조용한 카페를 선호한다. 예산은 8만원, 매운 음식은 피해야 하고 비 예보가 있다. 이용자는 장소를 따로 찾고 거리를 계산한 뒤 링크를 주고받으며 합의한다. 다음 날 한 곳이 휴무이면 이 과정을 현장에서 반복한다.")
    add_table(doc, ["현재 행동", "발생하는 문제", "고객이 원하는 결과"], [
        ["SNS·블로그에서 후보 수집", "광고성·최신성 판단과 후보 정리에 시간 소요", "조건에 맞는 검증된 후보"],
        ["지도·예약 앱에서 재확인", "거리, 영업, 가격, 예약을 각각 비교", "시간·비용·동선이 맞는 완성 코스"],
        ["메신저에서 두 사람 합의", "한 사람이 계획을 주도하고 의견을 반복 조정", "비교 가능한 선택지와 빠른 공동 결정"],
        ["현장에서 다시 검색", "휴무·대기·날씨로 일정 전체가 중단", "한 장소만 교체하고 남은 일정 유지"],
        ["사진·후기를 따로 저장", "좋았던 코스를 다시 쓰거나 전달하기 어려움", "완주 코스의 보관·재사용·공유"],
    ], [4.2, 6.3, 6.3], 8.2)
    add_heading(doc, "구매·이용 의사결정 구조", 2)
    add_table(doc, ["역할", "초기 대상", "핵심 가치"], [
        ["진입·결제 주체", "일정 조립을 주도하는 24~34세 데이트 기획자", "계획 시간과 실패 가능성 감소"],
        ["이용자", "데이트하는 두 사람", "두 사람의 선호가 반영된 공동 일정"],
        ["공급 파트너", "식당·카페·전시·체험 공간", "방문 의도가 확정된 고객과 성과 기반 연결"],
    ], [3.6, 7.1, 6.1], 8.3)

    # 3. Product and service
    add_page_break(doc)
    add_section_title(doc, "3", "제품·서비스 구성", "조건 입력부터 완주 기록까지 하나의 이용 흐름으로 제공한다.")
    add_table(doc, ["단계", "핵심 기능", "사용자에게 보이는 결과", "핵심 성과"], [
        ["계획", "지역·시간·예산·이동수단·음식 제약·두 사람 취향 입력", "성격이 다른 3개 코스와 추천 이유", "계획 시간 단축"],
        ["검증", "실제 장소 검색, 좌표·영업·가격 범위·이동시간 확인", "장소 순서, 예상 비용·시간, 대체 후보", "실행 실패 감소"],
        ["공동 선택", "코스 비교, 링크 공유, 의견 반영, 일정 저장", "두 사람이 합의한 하나의 일정", "선택·출발 전환"],
        ["현장 실행", "지도 안내, 도착 기록, 휴무·대기·날씨·예산 변화 대응", "남은 시간과 예산에 맞춘 재계획", "완주율 향상"],
        ["완주·재사용", "사진·후기·실제 지출·완주 여부 기록, 공개 범위 설정", "개인 추억과 다른 이용자가 따라갈 수 있는 코스", "반복 사용·네트워크"],
    ], [2.5, 5.5, 5.3, 3.5], 8.0)
    add_heading(doc, "추천 결과의 기준", 2)
    add_para(doc, "모든 코스는 2~4개 장소, 방문 순서, 예상 체류·이동시간, 비용 범위, 선택 이유와 대체 장소를 포함한다. AI는 콘셉트와 조합을 생성하고, 실제 장소는 국내 지도·장소·문화 데이터로 확인한 뒤 시간·예산·이동 제약을 규칙 기반으로 검증한다.")
    add_heading(doc, "공동 사용과 커뮤니티", 2)
    add_para(doc, "공유 링크를 받은 상대방은 앱 설치 전에도 코스 요약을 확인할 수 있고, 선택된 일정은 두 사람의 공동 기록으로 남는다. 개인 기록은 기본 비공개이며, 공개를 선택한 완주 코스만 피드와 ‘이 코스 따라가기’에 사용한다. 따라간 코스는 날짜·예산·출발 위치에 맞춰 다시 계산된다.")

    # 4. Customer value and competitive assets
    add_page_break(doc)
    add_section_title(doc, "4", "핵심 고객가치 및 경쟁자산", "첫 사용의 편의와 반복 사용의 누적가치를 동시에 만든다.")
    add_heading(doc, "고객에게 전달되는 가치", 2)
    add_table(doc, ["가치", "서비스가 만드는 변화", "관찰할 지표"], [
        ["시간 절감", "여러 앱의 탐색·비교·조립을 조건 입력과 코스 비교로 대체", "생성부터 선택까지 걸린 시간"],
        ["관계 피로 감소", "두 사람의 조건을 같은 화면에 반영하고 선택지를 구조화", "공유·의견·선택 전환율"],
        ["현장 실패 감소", "무효 장소 제거와 남은 일정 재계획으로 흐름 유지", "무효 장소율·현장 교체 후 완주율"],
        ["다음 계획의 간소화", "공동 취향과 과거 지출·완주 기록을 다음 추천에 반영", "4주 반복 사용률·두 번째 코스 생성률"],
    ], [3.0, 9.1, 4.7], 8.3)
    add_heading(doc, "반복 사용이 강해지는 구조", 2)
    add_para(doc, "새로운 데이트가 생길 때마다 장소와 상황은 달라지지만 두 사람의 취향, 예산 범위, 이동 습관과 과거 완주 기록은 누적된다. 이용자는 다음 계획에 필요한 입력을 줄일 수 있고, 프리미엄 이용자는 공동 프로필, 더 많은 현장 재계획, 비공개 추억 보관을 반복적으로 사용한다. 예약·티켓 거래도 새로운 코스가 확정될 때마다 다시 발생한다.")
    add_heading(doc, "축적되는 경쟁자산", 2)
    add_table(doc, ["자산", "축적 데이터", "사업적 효과"], [
        ["커플 취향", "선호·거절·합의·재선택 패턴", "개인화와 전환율 향상"],
        ["코스 완주", "선택→출발→도착→교체→완주·실제 지출", "실행 가능한 조합 판별"],
        ["로컬 공급망", "지역별 유효 장소·대체 후보·예약·방문 성과", "지역 확장과 거래 매출"],
    ], [3.5, 7.1, 6.2], 8.4)
    add_callout(doc, "핵심 차별성", "생성형 AI 자체가 아니라, 실제 장소 검증과 현장 재계획을 거쳐 누적되는 완주 행동 데이터가 추천 품질과 사업 방어력을 함께 만든다.")

    # 5. Market and timing
    add_page_break(doc)
    add_section_title(doc, "5", "시장환경 및 진입 시점", "큰 시장을 선언하기보다 실제로 접근 가능한 이용자와 반복 의사결정의 빈도를 기준으로 본다.")
    add_image(doc, assets["market"], 16.2, 2)
    add_caption(doc, "그림 2. 인구 기반 잠재 이용자 범위와 3년 도달 목표 [3]")
    add_para(doc, "2026년 6월 주민등록 인구 기준 전국 20~39세는 1,225만9천 명, 서울·경기·인천은 693만 명이다. 3년차 목표 MAU 7만 명은 수도권 잠재 이용자의 약 1%에 해당한다. 초기에는 연령층 전체를 동시에 공략하지 않고 콘텐츠와 이동 인프라가 밀집한 상권에서 반복 사용을 먼저 만든다.")
    add_table(doc, ["시장 변화", "확인 지표", "사업에 주는 의미"], [
        ["모바일 기반 일상 의사결정", "2024년 스마트폰 보유율 97.3% [4]", "계획·공유·지도 실행을 한 앱에서 제공할 기반"],
        ["AI 서비스 대중화", "2025년 생성형 AI 경험률 44.5% [5]", "AI가 만든 계획을 검토하고 선택하는 진입장벽 하락"],
        ["반복적인 여가 소비", "2024년 월평균 여가비 18만7천원 [6]", "외식·전시·체험을 묶은 코스 의사결정이 반복"],
    ], [4.2, 5.1, 7.5], 8.4)
    add_heading(doc, "시장 진입 타이밍", 2)
    add_para(doc, "지도와 장소 콘텐츠는 이미 충분하고 생성형 AI 사용 경험도 확산됐다. 현재의 기회는 새로운 검색 서비스를 만드는 데 있지 않다. 기존 데이터와 AI 결과를 실제 공동 선택, 이동, 현장 변경, 완주까지 연결해 행동 품질을 관리하는 제품에 있다.", after=0)

    # 6. Target market and customer strategy
    add_page_break(doc)
    add_section_title(doc, "6", "목표시장 및 고객전략", "초기 타깃을 구체적으로 좁히고 한 지역에서 재사용 가능한 코스 밀도를 만든다.")
    add_table(doc, ["구분", "정의", "선정 이유"], [
        ["핵심 고객", "수도권 거주 또는 서울 주요 상권을 이용하는 24~34세 커플", "모바일 장소 탐색과 외식·체험 소비가 자연스러움"],
        ["핵심 행동", "월 2회 이상 데이트 장소 링크를 공유하고 한 사람이 계획을 주도", "계획 부담과 공동 합의 문제가 선명함"],
        ["핵심 상황", "주말 3~6시간, 예산 5만~15만원, 대중교통 중심", "시간·비용·이동을 코스로 묶는 가치가 큼"],
        ["초기 제외", "장거리 여행, 단체 모임, 가족 일정, 전국 단위 장소 검색", "초기 장소 검증과 행동 데이터가 분산되는 것을 방지"],
    ], [3.2, 7.2, 6.4], 8.3)
    add_heading(doc, "초기 고객의 구매 순간", 2)
    add_para(doc, "무료 첫 사용은 ‘내일 또는 이번 주말 코스를 지금 정해야 하는 순간’에 발생한다. 두 번째 사용부터는 저장된 공동 취향과 기록이 입력 시간을 줄이고, 현장 변수가 잦거나 개인 기록을 계속 보관하려는 이용자가 프리미엄으로 전환한다. 따라서 단순 가입보다 코스 선택, 실제 출발, 완주, 4주 내 재사용을 고객 전환의 기준으로 삼는다.")
    add_heading(doc, "지역 확장 순서", 2)
    add_table(doc, ["순서", "지역", "목표"], [
        ["1", "성수", "식사·카페·전시·체험이 밀집한 한 지역에서 장소 정확도와 완주율 검증"],
        ["2", "연남·홍대", "젊은 이용자·콘텐츠·야간 코스가 많은 인접 유형으로 운영 모델 복제"],
        ["3", "강남", "예약·유료 체험·직장인 저녁 수요를 통해 거래 매출 검증"],
        ["4", "잠실 및 수도권", "대형 복합시설·공연·공원형 코스로 범위를 넓혀 확장성 검증"],
    ], [2.1, 4.0, 10.7], 8.4)

    # 7. Competition
    add_page_break(doc)
    add_section_title(doc, "7", "경쟁환경 및 차별화", "지도·콘텐츠·SNS를 대체하기보다 그 위에서 실행 흐름을 완성한다.")
    add_table(doc, ["대안", "주요 강점", "이용자가 계속 해야 하는 일", "오늘!뭐해?의 역할"], [
        ["네이버·카카오 지도", "국내 장소 정보, 길찾기, 예약", "여러 장소를 시간·예산에 맞춰 직접 조립", "검증된 장소를 코스로 구성하고 현장에서 재계획"],
        ["데이트팝·데이트립", "데이트 콘텐츠, 후기, 할인·큐레이션", "두 사람 조건과 현재 상황에 맞게 다시 설계", "조건별 코스와 공동 선택·실행 연결"],
        ["SNS·블로그", "영감, 사진, 상세 경험", "최신성·광고성 판단, 거리·가격·영업 재확인", "실행 가능성 검증과 코스 재사용"],
        ["일반 AI 플래너", "빠른 아이디어와 일정 초안", "국내 실제 장소 검증, 공동 결정, 변경 대응", "지도·장소 데이터와 완주 행동을 결합"],
    ], [3.5, 4.2, 4.8, 4.3], 7.9)
    add_heading(doc, "선택 이유", 2)
    add_para(doc, "기존 대안은 장소 탐색, 후기, 길찾기 중 한 단계를 잘 해결한다. 오늘!뭐해?는 두 사람의 조건 입력부터 세 코스 비교, 공동 선택, 지도 실행, 현장 변경, 완주 기록까지 이어진다. 이용자는 더 많은 정보를 얻는 대신 결정과 실행에 필요한 일을 줄인다. [7][8][9][10][11][12]")
    add_heading(doc, "복제하기 어려운 부분", 2)
    add_para(doc, "코스 생성 화면은 복제 가능하지만 지역별 유효 장소와 대체 후보, 실제 비용, 장소 조합별 완주율, 두 사람의 합의·거절·재선택 패턴은 시간이 지나야 쌓인다. 이 데이터는 클릭이나 좋아요보다 강한 실행 신호이며, 다음 지역과 파트너를 선택하는 운영 자산이 된다.")
    add_callout(doc, "시장 포지셔닝", "실제 영업 중인 장소로 코스를 구성하고, 이동 중 변수에 따라 남은 일정을 재계획하며, 다녀온 커플의 완주 데이터로 다음 추천을 검증하는 데이트 실행 플랫폼")

    # 8. Business model
    add_page_break(doc)
    add_section_title(doc, "8", "비즈니스 모델", "무료 핵심 경험으로 진입하고 반복 사용, 거래, 파트너 성과에서 매출을 만든다.")
    add_table(doc, ["매출원", "제공 가치", "가격·과금", "도입 시점"], [
        ["소비자 프리미엄", "공동 취향 프로필, 추가 현장 재계획, 비공개 추억 보관, 프리미엄 코스", "월 5,900원", "공개 출시 후 반복 사용 확인 시"],
        ["예약·티켓 거래", "식당 예약, 전시·공연·체험 티켓, 코스 묶음 구매", "거래액의 8~15% 목표", "파트너·예약 연동 후"],
        ["로컬 파트너", "코스 포함, 예약, 실제 방문·완주 기반 성과 리포트", "성과형 캠페인·도구 이용료", "거점 지역 방문 데이터 확보 후"],
    ], [3.4, 6.4, 3.8, 3.2], 8.1)
    add_heading(doc, "전환 구조", 2)
    add_para(doc, "기본 코스 생성, 저장, 공유와 실행은 무료로 제공한다. 무료 경험이 실제 데이트 완주로 이어져야 결제도 설득력을 갖기 때문이다. 두 번째 코스를 만들거나 현장 재계획을 반복 사용하고, 두 사람의 기록을 계속 보관하려는 시점에 프리미엄을 제안한다. 거래 기능은 코스를 확정한 직후 노출해 예약 의도가 가장 높은 순간과 연결한다.")
    add_heading(doc, "반복 매출 구조", 2)
    add_para(doc, "데이트는 새로운 지역, 날씨, 예산과 목적에 따라 반복된다. 공동 취향과 과거 완주 기록이 쌓일수록 추천 입력은 줄고 적합도는 높아져 서비스 교체 비용이 생긴다. 파트너 매출은 노출이 아니라 예약·방문·완주 성과와 연결하고, 스폰서 장소는 명확히 표시해 추천 신뢰와 분리한다.")
    add_table(doc, ["단위경제성 관리 항목", "운영 목표"], [
        ["공헌이익률", "결제·스토어 비용과 AI·지도 변동비 반영 후 65% 이상"],
        ["유료 획득", "지역별 4주 반복 사용과 LTV가 확인된 이후 집행"],
        ["추천 신뢰", "제휴 여부와 추천 순위 분리, 유료 노출 명시"],
    ], [6.0, 10.8], 8.5)

    # 9. Marketing and sales
    add_page_break(doc)
    add_section_title(doc, "9", "마케팅 및 영업전략", "한 지역의 코스 밀도와 공유 성장을 만든 뒤 같은 운영 모델을 인접 상권에 복제한다.")
    add_table(doc, ["단계", "핵심 실행", "주요 채널", "판단 기준"], [
        ["성수 파일럿", "유효 장소 300곳, 씨드 코스 80개, 주말 상황별 테스트", "직접 모집·로컬 크리에이터", "무효 장소율·선택률·완주율"],
        ["공개 출시", "공유 카드, 공동 선택 링크, 완주 코스 따라가기", "카카오톡 공유·검색 콘텐츠", "시작률·4주 반복 사용"],
        ["인접 지역 복제", "연남·홍대 콘텐츠와 파트너 확보", "크리에이터·매장 QR·제휴", "지역별 코스 밀도·CAC"],
        ["거래 확대", "예약·티켓·코스 묶음, 파트너 성과 리포트", "파트너 영업·공동 프로모션", "거래 전환·공헌이익"],
    ], [2.8, 6.3, 4.1, 3.6], 8.0)
    add_heading(doc, "이용자 획득", 2)
    add_bullet(doc, "검색: ‘비 오는 날 성수 데이트’, ‘8만원 이하 연남 데이트’처럼 실행 의도가 높은 지역·상황 페이지")
    add_bullet(doc, "공유: 설치 전에도 확인 가능한 코스 카드와 두 사람의 공동 선택 링크")
    add_bullet(doc, "콘텐츠: 장소 한 곳의 홍보가 아니라 시간·비용·동선이 검증된 완주 코스")
    add_bullet(doc, "리텐션: 다음 데이트 제안, 공동 취향 업데이트, 지난 코스 재사용과 기념일 리마인드")
    add_heading(doc, "파트너 영업", 2)
    add_para(doc, "초기에는 예약 연동보다 실제 방문 의도가 높은 코스에 파트너를 포함하고, 클릭·저장·출발·도착·완주를 연결한 리포트를 제공한다. 60개 파트너까지는 지역별 대체 후보를 충분히 확보해 특정 제휴처가 휴무이거나 대기시간이 길어도 코스 전체 품질이 흔들리지 않게 한다.")
    add_callout(doc, "확장 원칙", "다음 지역은 설치 수가 아니라 시작 대비 완주율 50%, 4주 반복 사용률 25%를 통과한 뒤 연다.")

    # 10. Operations and quality
    add_page_break(doc)
    add_section_title(doc, "10", "서비스 운영 및 품질관리", "AI의 생성 결과보다 실제 장소, 동선, 비용, 실패 대응을 운영 품질의 기준으로 둔다.")
    add_table(doc, ["운영 영역", "관리 방식", "실패 시 대응", "모니터링"], [
        ["장소 유효성", "좌표·영업정보·중복·폐업·거리 규칙 검증", "대체 후보 제공, 최근 확인 시각 표시", "무효 장소율·좌표 누락률"],
        ["동선·시간", "이동·체류시간 합산, 운영시간과 방문 순서 확인", "해당 장소만 교체하고 남은 코스 재계산", "경로 실패율·현장 교체율"],
        ["비용", "메뉴·티켓 가격을 범위로 관리하고 실제 지출 반영", "불확실 가격 표시, 예산 초과 전 경고", "예상·실제 비용 오차"],
        ["추천 시스템", "AI 조합 후 규칙 검증, 지역별 검증 코스 캐시", "외부 API 장애 시 검증 코스와 수동 편집 제공", "생성 실패율·코스 선택률"],
        ["커뮤니티", "기본 비공개, 공개 동의, 신고·차단·삭제·운영자 검수", "노출 제한, 검수 큐, 계정 제재", "신고율·처리시간"],
    ], [3.1, 6.0, 4.9, 2.8], 7.8)
    add_heading(doc, "출시 품질 기준", 2)
    add_para(doc, "장소 무효율 1% 이하, 경로 계산 성공률 97% 이상, 시작 대비 완주율 50% 이상을 우선 목표로 관리한다. 추천 클릭보다 실제 출발과 완주를 최종 품질 기준으로 삼고, 비용 오차와 현장 교체 사유는 지역·장소·코스 조합별로 회고한다.")
    add_heading(doc, "개인정보·신뢰 운영", 2)
    add_para(doc, "위치와 사진은 기능 수행에 필요한 범위만 수집하고, 공개 범위는 이용자가 직접 선택한다. 위치 이력, 사진, 후기, 차단·신고 정보의 보관 목적과 기간을 분리하고 내보내기·삭제 절차를 제공한다. 고객지원은 결제·예약 문제와 추천 오류를 구분해 처리하며 파트너 수정 요청은 장소 검증 큐에 반영한다.")
    add_heading(doc, "비용 관리", 2)
    add_para(doc, "동일 조건 재사용, 지역별 검증 후보 캐시, 지도 호출 최소화, 생성 결과 검증 실패 시 재호출 제한으로 AI·지도 비용을 관리한다. 품질 저하와 비용 급증을 동시에 감지할 수 있도록 코스당 외부 API 비용을 핵심 운영지표에 포함한다.", after=0)

    # 11. Roadmap and KPI
    add_page_break(doc)
    add_section_title(doc, "11", "추진일정 및 핵심지표", "24개월 동안 제품, 시장, 반복 사용, 수익화를 순서대로 검증한다.")
    add_table(doc, ["기간", "제품·운영", "시장·매출", "단계 종료 조건"], [
        ["0~6개월", "Android 핵심 흐름, 계정·저장·공유, 장소 검증·운영 도구", "성수 장소 300곳·씨드 코스 80개, 제한 베타", "선택률 30%, 무효 장소율 1% 이하"],
        ["7~12개월", "현장 재계획, 완주 기록, 공개 코스·따라가기, 신고·검수", "성수 공개 출시, 연남·홍대 준비, MAU 8천", "시작률 20%, 완주율 50%"],
        ["13~18개월", "공동 취향, 프리미엄, 예약·티켓 연동, 파트너 리포트", "연남·홍대 확장, 파트너 60곳, MAU 2만", "4주 반복 25%, 유료전환 2%"],
        ["19~24개월", "추천 개인화, 지역 운영 자동화, 비용 최적화", "강남·잠실 확장, MAU 3.5만", "지역별 공헌이익과 확장 기준 통과"],
    ], [2.6, 5.7, 4.9, 3.6], 7.8)
    add_heading(doc, "핵심지표", 2)
    add_table(doc, ["지표", "목표", "사업적 의미"], [
        ["코스 선택률", "35% 이상", "세 가지 결과가 실제 결정에 충분한가"],
        ["코스 시작률", "20% 이상", "탐색을 넘어 행동으로 이어지는가"],
        ["시작 대비 완주율", "50% 이상", "장소·동선·시간이 실제로 실행 가능한가"],
        ["4주 반복 사용률", "25% 이상", "다음 데이트에도 다시 찾는가"],
        ["3년차 유료전환율", "4% 이상", "누적가치를 반복 매출로 전환할 수 있는가"],
    ], [4.5, 3.2, 9.1], 8.3)
    add_para(doc, "기준을 통과하지 못하면 기능이나 지역을 늘리지 않는다. 선택률이 낮으면 결과 비교와 공동 결정 경험을, 완주율이 낮으면 장소 검증과 재계획을, 반복 사용이 낮으면 공동 취향과 기록 가치를 우선 개선한다.", size=9.6, color=GRAY, after=0)

    # 12. Organization, capability and funding
    add_page_break(doc)
    add_section_title(doc, "12", "조직·사업수행 역량 및 자금조달", "핵심 추천 흐름을 코드로 구현한 기반 위에 상용 제품과 시장 실행 역량을 보강한다.")
    add_heading(doc, "현재 확보한 실행 기반", 2)
    add_para(doc, "React·FastAPI 기반 웹 구현을 통해 사용자 조건 입력, AI 기반 코스 콘셉트 생성, 국내 장소 탐색, 예산 필터링, 구간별 경로 계산, 지도 시각화로 이어지는 핵심 흐름을 코드 수준에서 구축했다. 또한 Android 상용 서비스에 필요한 사용자·코스·장소·경로·미디어·반응·신고·알림·추천 로그의 데이터 구조와 운영지표를 설계했다. 현재 구현은 최종 서비스가 아니라 상용화를 위한 기술·제품 기반이다.")
    add_table(doc, ["역할", "책임", "확보·보강 계획"], [
        ["대표·제품", "고객 문제, 코스 경험, 지표, 지역·파트너 우선순위 총괄", "현재 제품 기획·핵심 구현 경험 활용"],
        ["Android", "Jetpack Compose 앱, 지도·공유·알림·상태 관리", "0~3개월 핵심 채용"],
        ["백엔드·데이터", "장소 검증, 추천 파이프라인, 이벤트·비용·품질 운영", "0~3개월 핵심 채용"],
        ["성장·파트너", "지역 콘텐츠, 크리에이터, 예약·제휴 영업", "4~6개월 영입·지역 파트너 협업"],
        ["신뢰·운영", "UGC 검수, 고객지원, 개인정보·파트너 데이터 운영", "공개 출시 전 운영 체계 구축"],
    ], [3.2, 7.8, 5.8], 8.0)
    add_heading(doc, "1차 자금조달 및 사용계획", 2)
    add_table(doc, ["사용처", "비중", "18개월 산출물"], [
        ["제품·개발", "45% · 3.15억원", "Android 앱, 백엔드·데이터, 파트너·관리자 도구"],
        ["시장·성장", "20% · 1.40억원", "성수→연남·홍대 출시, 크리에이터·공유·검색 채널"],
        ["데이터·클라우드", "15% · 1.05억원", "장소 검증, 지도·AI 비용, 모니터링·분석"],
        ["신뢰·운영", "12% · 0.84억원", "UGC 검수, 고객지원, 개인정보·약관·운영"],
        ["예비비", "8% · 0.56억원", "API 가격·파트너 연동·출시 리스크 대응"],
    ], [4.0, 4.0, 8.8], 8.1)
    add_para(doc, "7억원은 18개월 동안 MAU 2만, 파트너 60곳, 시작 대비 완주율 50%, 4주 반복 사용률 25%를 만드는 데 사용한다. 후속 조달은 이 네 지표와 지역별 공헌이익이 확인된 뒤 진행한다.", size=9.7, color=GRAY, after=0)

    # 13. Financial plan and risks
    add_page_break(doc)
    add_section_title(doc, "13", "재무계획 및 위험관리", "MAU, 유료전환, 거래·파트너 매출과 운영비를 연결한 기준 시나리오다.")
    add_image(doc, assets["financial"], 16.2, 2)
    add_caption(doc, "그림 3. 5개년 매출·영업비용 전망")
    add_table(doc, ["구분", "1년차", "2년차", "3년차", "4년차", "5년차"], [
        ["MAU", "1만", "3.5만", "7만", "16만", "30만"],
        ["유료전환율", "1%", "3%", "4%", "4.5%", "5%"],
        ["매출", "0.3억원", "1.6억원", "4.2억원", "9.7억원", "20.0억원"],
        ["영업비용", "3.8억원", "6.0억원", "7.8억원", "10.0억원", "13.5억원"],
        ["영업이익", "-3.5억원", "-4.4억원", "-3.6억원", "-0.3억원", "6.5억원"],
    ], [3.8, 2.6, 2.6, 2.6, 2.6, 2.6], 7.8)
    add_para(doc, "월 5,900원 구독 매출은 3년차 약 2.0억원, 5년차 약 10.6억원으로 계산했다. 나머지 매출은 예약·티켓 거래와 파트너 캠페인에서 발생한다. 4년차 손익분기점에 근접하고 5년차 영업이익 6.5억원을 목표로 한다.", size=9.3, color=GRAY, after=4)
    add_table(doc, ["주요 위험", "대응"], [
        ["장소·영업정보 오류", "외부 데이터 교차 확인, 최근 확인 시각, 대체 후보와 수정 요청 운영"],
        ["추천은 많지만 실제 출발이 낮음", "세 코스 비교와 공동 선택을 개선하고 시작률을 확장 게이트로 사용"],
        ["반복 사용·유료전환 부족", "공동 취향·완주 기록·현장 재계획 가치를 강화하고 유료 획득 제한"],
        ["AI·지도 비용 증가", "캐시·검증 코스·호출 한도·코스당 원가 모니터링"],
        ["커뮤니티 신뢰·개인정보", "기본 비공개, 명시적 공개, 신고·차단·검수, 최소 수집·삭제 절차"],
    ], [5.0, 11.8], 7.9)
    add_callout(doc, "사업성의 핵심", "코스를 확정하는 높은 구매 의도, 반복되는 데이트 계획, 완주 행동 데이터의 누적, 예약·구독·파트너 매출의 결합이 5년차 수익성의 근거다.")

    # References
    add_page_break(doc)
    add_section_title(doc, "", "참고자료", "사업기획서 구조, 시장지표와 경쟁 비교에 사용한 공식 자료다.")
    sources = [
        ("SBA, Write your business plan", "https://www.sba.gov/business-guide/plan-your-business/write-your-business-plan"),
        ("중소벤처기업부, 2026년 예비창업패키지 공고", "https://www.mss.go.kr/site/smba/ex/bbs/View.do?bcIdx=1066579&cbIdx=310"),
        ("행정안전부, 지역별 성별 연령별 주민등록 인구수", "https://www.data.go.kr/data/15099158/fileData.do"),
        ("과학기술정보통신부, 2024 인터넷이용실태조사", "https://www.msit.go.kr/eng/bbs/view.do?bbsSeqNo=42&mId=4&nttSeqNo=1098&sCode=eng"),
        ("한국지능정보사회진흥원, 2025 인터넷이용실태조사", "https://nia.or.kr/site/nia_kor/ex/bbs/View.do?bcIdx=29198&cbIdx=99870"),
        ("문화체육관광부, 2024 국민여가활동조사", "https://www.mcst.go.kr/site/s_notice/press/pressView.jsp?pSeq=21576"),
        ("데이트팝 공식 서비스·회사 소개", "https://10fingers.datepop.co.kr/"),
        ("데이트립 공식 앱 소개", "https://www.daytrip.io/ko/app"),
        ("네이버 지도 Google Play", "https://play.google.com/store/apps/details?hl=ko&id=com.nhn.android.nmap"),
        ("카카오맵 Google Play", "https://play.google.com/store/apps/details?hl=ko&id=net.daum.android.map"),
        ("Cobble App Store", "https://apps.apple.com/us/app/cobble-ai-group-planner/id1472811526"),
        ("Cupple App Store", "https://apps.apple.com/us/app/cupple-date-planner/id6757566178"),
    ]
    for idx, (label, url) in enumerate(sources, 1):
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(5)
        paragraph.paragraph_format.line_spacing = 1.08
        run = paragraph.add_run(f"[{idx}]  ")
        set_run_font(run, 8.8, MINT, True)
        add_hyperlink(paragraph, label, url)
    add_heading(doc, "문서 작성 기준", 2)
    add_para(doc, "SBA의 일반 사업계획 구성과 국내 창업사업화의 문제·실현·성장·팀 관점을 함께 참고하되, 문서는 사업 개요부터 고객, 제품, 시장, 경쟁, 수익, 실행, 조직, 재무로 자연스럽게 읽히도록 재구성했다. 숫자는 2026년 7월 16일 기준 자료와 본 문서의 기준 시나리오를 사용했다.", size=9.2, color=GRAY, after=0)

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_PATH)
    return OUT_PATH


def main() -> None:
    assets = {
        "service_flow": make_standard_service_flow(),
        "market": make_standard_market_funnel(),
        "financial": make_standard_financial_chart(),
    }
    output = build_document(assets)
    print(output)


if __name__ == "__main__":
    main()
