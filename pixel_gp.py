# -*- coding: utf-8 -*-
"""
PIXEL GP v4 - 바탕화면을 돌아다니는 가상 레이싱 드라이버들
=======================================================

실행:  pythonw pixel_gp.py   (또는 파일 이름을 pixel_gp.pyw 로 바꾸고 더블클릭)
       python  pixel_gp.py   (콘솔과 함께 - 오류 확인용)

모드 (오른쪽 클릭 메뉴 > 레이싱 모드)
- 자유 모드(기본): 캐릭터들이 바탕화면 전체를 돌아다녀. 걷기, 뛰기, 앉기, 자기(z),
  스트레칭, 손 흔들기, 서로 수다 떨기, 창 위로 기어 올라가기 / 점프해서 올라가기.
  창을 옮기면 위에 탄 애들도 같이 움직이고, 창을 닫거나 내리면 떨어져.
- 레이싱 모드: 화면 아래 띠에서 레이스. 끄면 언제든 자유 모드로 돌아가.

조작
- 내 드라이버(▼ YOU)는 키보드를 누르거나 마우스를 움직일 때 달려(자유 모드에선 걸어).
  빠르게 연타하면 BOOST(발밑 불꽃), 손을 놓으면 숨 고르다가 주저앉고, 오래 쉬면 잠들어.
- 왼쪽 클릭: 손 흔들기 / 끌어서 아무 데나 옮기기
  자유 모드에선 던질 수도 있고, 창 위에 올려놓을 수도 있어.
  레이스 중엔 놓은 위치로 순위가 바뀜 (뒤에 놓으면 밀림 ㅋㅋ)
- 드라이버나 순위판 오른쪽 클릭: 메뉴(커리어, 이적 오퍼, 능력치, 헬멧 꾸미기, 이름, 비, 숨기기, 끄기)

커리어
- 나는 내 드라이버(기본 이름 Rookie / ROK)로 한 팀의 시트에 앉아. 처음엔 가장 느린 팀에서 데뷔
  (첫 레이스 전까지는 데뷔 팀을 자유롭게 고를 수 있어)
- 레이스마다 XP -> 레벨 업 -> 능력치 포인트 (최고 속도 / 타이어 관리 / 스타트, 각 10까지)
- 팀마다 머신 성능이 다르고 시즌마다 조금씩 변해. 10라운드 = 1시즌, 월드 챔피언 횟수 기록
- 시즌이 끝나면 성적에 따라 다른 팀 이적 오퍼가 와 (그 팀 드라이버와 자리 교환)
- 헬멧 메인 색 / 줄무늬 색을 직접 골라서 꾸미기

레이스 요소
- 출발 전 몸풀기 -> 신호등 5개 -> 출발
- 슬립스트림(바람선) -> DRS(짧은 가속), 추월 시 레인 변경 / 추월당하면 뒤돌아보기
- 타이어 S(빨강) M(노랑) H(흰색) I(초록, 비) - 마모되면 크루 2명이 나와서 피트스톱
- 가끔 스핀 -> 옐로 플래그, 확률적으로 세이프티카 출동(추월 금지)
- 비 이벤트(인터 타이어), 밤에는 헬멧 라이트, 패스티스트 랩(보라색)
- 팀 라디오 말풍선, 포디움 + 샴페인, 10라운드 챔피언십(포인트 저장)

필요한 것: Windows + Python 3.8 이상 (python.org 설치판, tkinter 포함). 추가 설치 없음.
저장: 사용자 폴더의 .pixel_gp.json
모든 팀·드라이버·서킷은 가상이야. TEAMS / CIRCUITS 표는 마음대로 바꿔도 돼.
"""

import datetime
import json
import math
import os
import random
import sys
import time

try:
    import tkinter as tk
except ImportError:  # 테스트 환경용
    tk = None

# ---------------------------------------------------------------------------
# 설정
# ---------------------------------------------------------------------------
VERSION = "1.10.4"
FPS = 30
SPRITE_SCALE = 2             # 캐릭터 크기 (2 = 작게, 3 = 예전 크기)
RACE_BAND = 200              # 레이스 때 쓰는 화면 아래 띠 높이 (96dpi 기준)
SHOW_TRACK_LINE = True
TRANSPARENT_KEY = "#010203"  # 투명 처리 색 (스프라이트에 쓰지 말 것)
NIGHT_MODE = "auto"          # "auto"(19시~6시), True, False
RAIN_ENABLED = True

KEY_BOOST = 24.0             # 키 한 번(클릭 한 번)에 붙는 힘
MOUSE_BOOST = 0.22           # 마우스 1px 이동당 힘
ENERGY_DECAY = 1.4
PLAYER_MAX_SPEED = 175.0     # px/s (96dpi 기준)
COMBO_KPS = 8                # 1초에 이만큼 누르면 BOOST
AI_PACE_MIN, AI_PACE_MAX = 66.0, 84.0

# (팀, 수트, 수트 포인트, (이름, 코드, 헬멧, 헬멧 줄무늬))
TEAMS = [
    ("Tempest Corse",      "#d63a3a", "#2a2c33", ("Marco Valli",   "VAL", "#c8102e", "#2a2c33")),  # 빨강
    ("Ember Works",        "#f08a24", "#23252b", ("Kenji Arata",   "ARA", "#ff6a00", "#23252b")),  # 주황
    ("Aurora GP",          "#6fe0c0", "#1f5f5a", ("Ines Carvalho", "CAR", "#00d4a6", "#0f4f47")),  # 민트
    ("Halcyon Racing",     "#1f2f5c", "#efe6cf", ("Theo Marchand", "MAR", "#14246b", "#efe6cf")),  # 남색
    ("Granite & Fern",     "#2e8b4a", "#c9b48a", ("Felix Moreau",  "MRU", "#138a3a", "#c9b48a")),  # 녹색
    ("Sakura Dynamics",    "#f08bb4", "#ffffff", ("Hina Morikawa", "MOR", "#ff4fa0", "#ffffff")),  # 분홍
    ("Kestrel Motorsport", "#3d7fd1", "#f4f4f4", ("Rafe Okafor",   "OKA", "#1e6bff", "#f4f4f4")),  # 파랑
    ("Nova Velocita",      "#f2f2f2", "#4b2a8c", ("Luca Ferrandi", "FER", "#ffffff", "#4b2a8c")),  # 흰색
    ("Solstice Racing",    "#f5c518", "#2f8fd8", ("Sora Kim",      "KIM", "#ffb000", "#2f8fd8")),  # 노랑
    ("Amethyst GP",        "#6a3fb5", "#7fe0c4", ("Elena Varga",   "VRG", "#8a4dff", "#7fe0c4")),  # 보라
    ("Slate Motorsport",   "#5b6472", "#ff7b6b", ("Bastian Holt",  "HOL", "#3f4652", "#ff7b6b")),  # 회색
]

# (서킷 이름, 랩 수, 비 확률)
CIRCUITS = [
    ("Harbor Lights GP", 5, 0.15),
    ("Cedar Valley GP",  5, 0.30),
    ("Sunreef GP",       4, 0.10),
    ("Northwind Ring",   6, 0.45),
    ("Ochre Desert GP",  5, 0.05),
    ("Glasspine City GP", 4, 0.25),
    ("Misthollow GP",    5, 0.55),
    ("Tidewater Bay GP", 5, 0.35),
    ("Redstone Park GP", 6, 0.20),
    ("Aurora Peaks GP",  5, 0.40),
]
POINTS = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1]

SAVE_PATH = os.path.join(os.path.expanduser("~"), ".pixel_gp.json")

# 설정 창에서 바꾸는 값들 (저장 파일의 "settings"에 기록됨)
DEFAULT_SETTINGS = {
    "scale": 2,                   # 캐릭터 크기 2 / 3 / 4 (다시 켜면 적용)
    "key_boost": 24.0,            # 키보드 감도
    "mouse_boost": 0.22,          # 마우스 감도
    "talk": "보통",               # 나한테 말 걸기: 자주 / 보통 / 가끔 / 끄기
    "solo": "보통",               # 혼잣말: 자주 / 보통 / 가끔 / 끄기
    "volume": 100,                # 효과음 볼륨 0~150 (%)
    "hotkey": "Ctrl+Shift+H",     # 숨기기 단축키
    "auto_hide": True,            # 전체 화면 앱이 켜지면 자동으로 숨기
    "winter": "자동",             # 겨울 이벤트: 자동(12~2월) / 켜기 / 끄기
    "startup": False,             # 컴퓨터 켜면 같이 켜기
    "update_url": "",             # 자동 업데이트 주소 (version.json)
    "csv": True,                  # 레이스 기록 CSV 저장
    "garage": True,               # 개러지 보이기
    "focus": False,
    "cursor": True,               # 커서 반응 (머리 위 간지럼, 베프가 커서 따라오기)
    "f1": True,                   # 실제 F1 일정 받아오기
    "cake_day": "",               # 생일 케이크를 이미 받은 날 (하루 한 번)               # 집중 모드: 메인 드라이버가 왼쪽 아래 책상에서 컴퓨터
    "events": "보통",             # 랜덤 이벤트 빈도: 자주 / 보통 / 가끔 / 끄기
    "pit_spot": 0.93,             # 피트 위치 (한 바퀴 중 비율, 0.93 = 체커기 조금 앞)
}
EVENT_RANGES = {"자주": (15 * 60, 30 * 60), "보통": (40 * 60, 80 * 60), "가끔": (90 * 60, 150 * 60), "끄기": None}
TALK_RANGES = {"자주": (25, 60), "보통": (50, 120), "가끔": (150, 300), "끄기": None}
SOLO_RANGES = {"자주": (5, 12), "보통": (8, 20), "가끔": (20, 45), "끄기": None}
HOTKEYS = {"Ctrl+Shift+H": (0x11, 0x10, 0x48), "Ctrl+Alt+H": (0x11, 0x12, 0x48), "F9": (0x78,),
           "Pause": (0x13,), "끄기": ()}


def fix_settings(st):
    out = dict(DEFAULT_SETTINGS)
    if isinstance(st, dict):
        for k, d in DEFAULT_SETTINGS.items():
            if k in st and _same_type(st[k], d):
                out[k] = st[k]
    out["scale"] = int(min(4, max(2, out["scale"])))
    out["key_boost"] = float(min(60, max(8, out["key_boost"])))
    out["mouse_boost"] = float(min(0.8, max(0.05, out["mouse_boost"])))
    out["volume"] = int(min(150, max(0, out["volume"])))
    if out["talk"] not in TALK_RANGES:
        out["talk"] = "보통"
    if out["solo"] not in SOLO_RANGES:
        out["solo"] = "보통"
    if out["hotkey"] not in HOTKEYS:
        out["hotkey"] = "Ctrl+Shift+H"
    if out["winter"] not in ("자동", "켜기", "끄기"):
        out["winter"] = "자동"
    if out["events"] not in EVENT_RANGES:
        out["events"] = "보통"
    out["pit_spot"] = float(min(0.99, max(0.0, out["pit_spot"]))) % 1.0
    return out

# 타이어: 색, 맑을 때 속도, 비 올 때 속도, 마모 속도
TYRES = {
    "S": ("#ff3b3b", 1.05, 0.74, 0.0030),
    "M": ("#ffd23f", 1.00, 0.74, 0.0020),
    "H": ("#f2f2f2", 0.96, 0.74, 0.0014),
    "I": ("#3fcf55", 0.86, 0.95, 0.0016),
}
SPIN_TIME = 2.8

# ---------------------------------------------------------------------------
# 픽셀 스프라이트
#   . 투명  O 테두리  H 헬멧  h 헬멧 줄  V 바이저  v 반사  S 수트  s 포인트
#   G 장갑  B 신발  L 헬멧 라이트  C 모자  F 피부  K 타이어  k 휠
# ---------------------------------------------------------------------------
HEAD = [
    "....OOOO....",
    "..OOHHHHOO..",
    ".OHHhhhhHHO.",
    ".OHHHHVVVVVO",
    ".OHHHHVvvVVO",
    ".OhhhhVVVVVO",
    ".OHHHHHHHHO.",
    "..OOOOOOOO..",
]
HEAD_BACK = [row[::-1] for row in HEAD]   # 뒤돌아보기
CREW_HEAD = [
    "............",
    "............",
    "....OOOO....",
    "...OCCCCOO..",
    "..OCCCCCCCO.",
    "...OFFFFO...",
    "...OFFFFO...",
    "....OOOO....",
]
BODY_FWD = ["...OSSSSO...", "..OSsSSSSGO.", "..OSsSSSSO..", "..OSsSSSSO..", "...OssssO..."]
BODY_BACK = ["...OSSSSO...", "..OSsSSSSO..", ".OGSsSSSSO..", "..OSsSSSSO..", "...OssssO..."]
BODY_NEUTRAL = ["...OSSSSO...", "..OSsSSSSO..", "..OSsSSSSO..", "..OGsSSSGO..", "...OssssO..."]
LEGS_SPREAD = ["..OSSOOSSO..", ".OSSO..OSSO.", ".OBBO..OBBO.", "..OO....OO.."]
LEGS_PASS = ["...OSSSSO...", "...OSSSO....", "...OBBBBO...", "....OOOO...."]
LEGS_STAND = ["...OSSSSO...", "...OSOOSO...", "...OBOOBO...", "...OO..OO..."]
LEGS_CROUCH = ["..OSSOOSSO..", ".OBBO..OBBO."]
BLANK = "." * 12

ARMS_UP_LEFT = [(0, 1, "O"), (0, 2, "G"), (0, 3, "S"), (0, 4, "S"), (0, 5, "S"), (0, 6, "S"),
                (0, 7, "S"), (1, 8, "S"), (2, 8, "S")] + [(-1, y, "O") for y in range(2, 9)]
ARMS_UP_RIGHT = [(12, 1, "O"), (12, 2, "G"), (12, 3, "S"), (12, 4, "S"), (12, 5, "S"),
                 (12, 6, "S"), (12, 7, "S"), (11, 8, "S"), (10, 8, "S"), (9, 8, "S")] + \
                [(13, y, "O") for y in range(2, 9)]
WAVE_ALT = [(12, 2, "S"), (13, 1, "G"), (13, 2, "O"), (14, 1, "O")]
HELMET_LIGHT = [(11, 4, "L")]
TIRE_IN_HAND = [(10, 12, "K"), (11, 12, "K"), (12, 12, "K"), (10, 13, "K"), (11, 13, "k"),
                (12, 13, "K"), (10, 14, "K"), (11, 14, "K"), (12, 14, "K")]

# 정면 / 뒷모습
HEAD_FRONT = ["....OOOO....", "..OOHHHHOO..", ".OHHhhhhHHO.", ".OHVVVVVVHO.",
              ".OHVvvVVVHO.", ".OHVVVVVVHO.", ".OHHHHHHHHO.", "..OOOOOOOO.."]
HEAD_REAR = ["....OOOO....", "..OOHHHHOO..", ".OHHhhhhHHO.", ".OHHHHHHHHO.",
             ".OHHHHHHHHO.", ".OHhhhhhhHO.", ".OHHHHHHHHO.", "..OOOOOOOO.."]
BODY_FRONT = ["..OOSSSSOO..", ".OSOSsSSOSO.", ".OSOSsSSOSO.", ".OGOSsSSOGO.", "..O.OssO.O.."]
BODY_FRONT_NOARM = ["...OSSSSO...", "..OSSsSSSO..", "..OSSsSSSO..", "..OSSsSSSO..", "...OssssO..."]
BODY_REAR = ["..OOSSSSOO..", ".OSOSSSSOSO.", ".OSOssssOSO.", ".OGOSSSSOGO.", "..O.OSSO.O.."]
BODY_REAR_NOARM = ["...OSSSSO...", "..OSSSSSSO..", "..OSssssSO..", "..OSSSSSSO..", "...OSSSSO..."]
LEGS_FRONT_JUMP = ["...OSSSSO...", "..OSO..OSO..", "..OBO..OBO..", "..OO....OO.."]

# 팔 올리기: 어깨에서 비스듬히 바깥 위로 (V자). 테두리는 자동으로 그림
ARM_V_LEFT = [(2, 9, "S"), (1, 8, "S"), (0, 7, "S"), (-1, 6, "S"), (-2, 5, "G"), (-2, 4, "G")]
ARM_V_RIGHT = [(11 - x, y, ch) for x, y, ch in ARM_V_LEFT]
ARM_WAVE2_RIGHT = [(9, 9, "S"), (10, 8, "S"), (11, 7, "S"), (12, 6, "S"), (13, 6, "G"), (14, 5, "G")]
ARM_CLIMB_HI_L = [(2, 9, "S"), (1, 8, "S"), (0, 7, "S"), (-1, 6, "S"), (-1, 5, "S"), (-1, 4, "S"), (-1, 3, "S"),
                  (-1, 2, "G"), (-1, 1, "G")]
ARM_CLIMB_LO_L = [(2, 9, "S"), (1, 8, "S"), (0, 7, "S"), (-1, 6, "G"), (-1, 5, "G")]
ARM_CLIMB_HI_R = [(11 - x, y, ch) for x, y, ch in ARM_CLIMB_HI_L]
ARM_CLIMB_LO_R = [(11 - x, y, ch) for x, y, ch in ARM_CLIMB_LO_L]
TROPHY = [(12, 1, "Y"), (13, 1, "Y"), (14, 1, "Y"), (12, 2, "Y"), (13, 2, "Y"), (14, 2, "Y"), (13, 3, "Y")]
PHONE = [(13, 2, "b"), (13, 3, "b")]
SNACK_CHEST = [(5, 10, "c"), (6, 10, "c"), (5, 11, "c"), (6, 11, "c"), (4, 11, "G"), (7, 11, "G")]
SNACK_MOUTH = [(5, 6, "c"), (6, 6, "c"), (5, 7, "c"), (6, 7, "c"), (4, 7, "G"), (7, 7, "G")]

# 집중 모드 책상 / 의자 (오리지널 픽셀)
DESK_ROWS = [
    ["....OOOOOOOO......", "....OBBBBBBO......", "....OBLLLBBO......", "....OBBLLLBO......", "....OBLLBBBO......",
     "....OBBBBBBO......", "....OOOOOOOO......", "......OkkO........", "OkkkkkkkkO.mm.....", "OWWWWWWWWWWWWWWWWO",
     "OwwwwwwwwwwwwwwwwO", ".OO............OO.", ".Od............dO.", ".Od............dO.", ".Od............dO.",
     ".Od............dO.", ".OO............OO."],
    ["....OOOOOOOO......", "....OBBBBBBO......", "....OBLLBBBO......", "....OBLLLLBO......", "....OBBBLLBO......",
     "....OBLBBBBO......", "....OOOOOOOO......", "......OkkO........", "OkkkkkkkkO.mm.....", "OWWWWWWWWWWWWWWWWO",
     "OwwwwwwwwwwwwwwwwO", ".OO............OO.", ".Od............dO.", ".Od............dO.", ".Od............dO.",
     ".Od............dO.", ".OO............OO."],
]
MUG_ROWS = ["OOOO.", "OUUOO", "OrrOO", "OUUO.", "OOOO."]
MUG_PAL = {"O": "#15171d", "U": "#f2f2f2", "r": "#e0242f"}
TV_ROWS = [
    ["OOOOOOOOOOOOOOOO", "OkkkkkkkkkkkkkkO", "OkSSSSSSSSSSSSkO", "OkggggggggggggkO", "OkaaRaaaaaYaaakO",
     "OkaaaaaaaaaaaakO", "OkggggggggggggkO", "OkkkkkkkkkkkkkkO", "OOOOOOOOOOOOOOOO", "......OkkO......",
     "......OkkO......", "....OOOOOOOO...."],
    ["OOOOOOOOOOOOOOOO", "OkkkkkkkkkkkkkkO", "OkSSSSSSSSSSSSkO", "OkggggggggggggkO", "OkaaaaRaaaaaYakO",
     "OkaaaaaaaaaaaakO", "OkggggggggggggkO", "OkkkkkkkkkkkkkkO", "OOOOOOOOOOOOOOOO", "......OkkO......",
     "......OkkO......", "....OOOOOOOO...."],
]
TV_PAL = {"O": "#15171d", "k": "#3a3d46", "S": "#7fb8ff", "g": "#3d9a4a", "a": "#555963", "R": "#ff3b3b",
          "Y": "#ffd400"}
CAKE_ROWS = [
    ["..Y...Y...Y.", "..p...p...p.", ".OpOOOpOOOpO", "OWWWWWWWWWWO", "OrWWrWWrWWrO", "OccccccccccO",
     "OccccccccccO", "OWWWWWWWWWWO", "OccccccccccO", "OOOOOOOOOOOO"],
    ["..d...d...d.", "..p...p...p.", ".OpOOOpOOOpO", "OWWWWWWWWWWO", "OrWWrWWrWWrO", "OccccccccccO",
     "OccccccccccO", "OWWWWWWWWWWO", "OccccccccccO", "OOOOOOOOOOOO"],
    ["............", "..p...p...p.", ".OpOOOpOOOpO", "OWWWWWWWWWWO", "OrWWrWWrWWrO", "OccccccccccO",
     "OccccccccccO", "OWWWWWWWWWWO", "OccccccccccO", "OOOOOOOOOOOO"],
]
CAKE_PAL = {"O": "#15171d", "Y": "#ffd400", "d": "#ff8a1f", "p": "#ff8fc7", "W": "#fff4f0", "r": "#ff3b3b",
            "c": "#c8843a"}
ARM_SIP = [(9, 12, "S"), (10, 11, "S"), (11, 10, "G"), (11, 8, "W"), (12, 8, "W"), (11, 9, "W"), (12, 9, "W")]
DESK_PAL = {"O": "#15171d", "B": "#1e5fbf", "L": "#9fd3ff", "k": "#5b6472", "m": "#c9ced8",
            "W": "#a0683a", "w": "#7d4f2b", "d": "#3a2a1e"}
CHAIR_ROWS = ["OccccccO", ".OOccOO.", "...OO...", "..OccO..", ".OO..OO."]
CHAIR_PAL = {"O": "#15171d", "c": "#3a3d46"}
CHAIR_RAISE = 4       # 의자에 앉으면 몸이 올라가는 높이 (픽셀)
# 책상 포즈 팔 (앉은 자세에서 앞으로 뻗어 키보드/마우스)
ARM_DESK = [(9, 13, "S"), (10, 13, "S"), (11, 13, "G")]
ARM_TYPE_UP = [(9, 13, "S"), (10, 12, "S"), (11, 12, "G")]
ARM_MOUSE_R = [(9, 13, "S"), (10, 13, "S"), (11, 13, "S"), (12, 13, "G")]

CW = CH = 20          # 스프라이트 캔버스 (픽셀)
OX, OY = 4, 3         # 12x17 몸을 놓는 위치


def _canvas():
    return [["."] * CW for _ in range(CH)]


def compose(rows, bob=0, overlay=(), dx=0):
    g = _canvas()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                yy, xx = OY + y + bob, OX + x + dx
                if 0 <= yy < CH and 0 <= xx < CW:
                    g[yy][xx] = ch
    for x, y, ch in overlay:
        yy, xx = OY + y + bob, OX + x + dx
        if 0 <= yy < CH and 0 <= xx < CW:
            g[yy][xx] = ch
    return g


def with_arms(g, pts, bob=0, dx=0):
    """팔 픽셀을 얹고 빈 칸 쪽으로 테두리를 둘러줌"""
    g = [row[:] for row in g]
    for x, y, ch in pts:
        yy, xx = OY + y + bob, OX + x + dx
        if 0 <= yy < CH and 0 <= xx < CW:
            g[yy][xx] = ch
    for x, y, _ch in pts:
        yy, xx = OY + y + bob, OX + x + dx
        for ny, nx in ((yy - 1, xx), (yy + 1, xx), (yy, xx - 1), (yy, xx + 1)):
            if 0 <= ny < CH and 0 <= nx < CW and g[ny][nx] == ".":
                g[ny][nx] = "O"
    return g


def rotate(g):
    n = len(g)
    r = [[g[n - 1 - x][y] for x in range(n)] for y in range(n)]
    # 바닥에 붙이기
    bottom = max((y for y in range(n) if any(c != "." for c in r[y])), default=n - 1)
    shift = (n - 1) - bottom
    if shift > 0:
        r = [["."] * n for _ in range(shift)] + r[: n - shift]
    return r


def build_poses(light=False, pattern="stripes", suit_pattern="basic"):
    """포즈 이름 -> 프레임(문자 격자) 목록"""
    lo = HELMET_LIGHT if light else []
    HEAD = head_for(pattern)
    HEAD_BACK = [row[::-1] for row in HEAD]
    sp = suit_pattern
    BODY_FWD = suit_rows(globals()["BODY_FWD"], sp, "body")
    BODY_BACK = suit_rows(globals()["BODY_BACK"], sp, "body")
    BODY_NEUTRAL = suit_rows(globals()["BODY_NEUTRAL"], sp, "body")
    LEGS_SPREAD = suit_rows(globals()["LEGS_SPREAD"], sp, "legs")
    LEGS_PASS = suit_rows(globals()["LEGS_PASS"], sp, "legs")
    LEGS_STAND = suit_rows(globals()["LEGS_STAND"], sp, "legs")
    LEGS_CROUCH = suit_rows(globals()["LEGS_CROUCH"], sp, "legs")

    def run_frames(head, extra=()):
        ov = (lo if head is HEAD else []) + list(extra)
        return [
            compose(head + BODY_FWD + LEGS_SPREAD, 0, ov),
            compose(head + BODY_BACK + LEGS_PASS, -1, ov),
            compose(head + BODY_BACK + LEGS_SPREAD, 0, ov),
            compose(head + BODY_FWD + LEGS_PASS, -1, ov),
        ]

    HEAD_F = head_for(pattern, HEAD_FRONT)
    HEAD_R = head_for(pattern, HEAD_REAR)
    BF = suit_rows(BODY_FRONT, sp, "body")
    BFN = suit_rows(BODY_FRONT_NOARM, sp, "body")
    BR = suit_rows(BODY_REAR, sp, "body")
    BRN = suit_rows(BODY_REAR_NOARM, sp, "body")
    LJ = suit_rows(LEGS_FRONT_JUMP, sp, "legs")
    BODY_NOARM = [r.replace("G", "O") for r in BODY_NEUTRAL]
    stand_rows = HEAD + BODY_NEUTRAL + LEGS_STAND
    crouch_rows = [BLANK, BLANK] + HEAD + BODY_NEUTRAL + LEGS_CROUCH
    sit_rows = [BLANK] * 4 + HEAD + suit_rows(["...OSSSSO...", "..OSsSSSGO..", "...OssssO..."], sp, "body") + \
               ["..OSSSSSSSBO", "...OOOOOOOO."]
    both_up = ARM_V_LEFT + ARM_V_RIGHT
    up_rows = HEAD + BODY_NOARM + LEGS_STAND
    stand = compose(stand_rows, 0, lo)
    f_stand = compose(HEAD_F + BF + LEGS_STAND)
    f_up = HEAD_F + BFN + LEGS_STAND
    r_stand = compose(HEAD_R + BR + LEGS_STAND)
    r_up = HEAD_R + BRN + LEGS_STAND
    poses = {
        "run": run_frames(HEAD),
        "run_look": run_frames(HEAD_BACK),
        "run_wave": [with_arms(f, ARM_V_RIGHT) for f in run_frames(HEAD)],
        "stand": [stand],
        "stand_look": [compose(HEAD_BACK + BODY_NEUTRAL + LEGS_STAND)],
        "jump": [stand, compose(HEAD + BODY_NEUTRAL + LEGS_PASS, -3, lo)],
        "stretch": [with_arms(compose(up_rows, 0, lo), both_up),
                    with_arms(compose(up_rows, -1, lo), both_up, -1)],
        "crouch": [compose(crouch_rows, 0, lo)],
        "bent": [compose(crouch_rows, 0, lo + [(3, 15, "G"), (8, 15, "G")]),
                 compose(crouch_rows, 1, lo + [(3, 15, "G"), (8, 15, "G")])],
        "sit": [compose(sit_rows, 0, lo)],
        "desk_idle": [with_arms(compose(sit_rows, 0, lo), ARM_DESK)],
        "desk_type": [with_arms(compose(sit_rows, 0, lo), ARM_DESK),
                      with_arms(compose(sit_rows, 0, lo), ARM_TYPE_UP)],
        "desk_mouse": [with_arms(compose(sit_rows, 0, lo), ARM_DESK),
                       with_arms(compose(sit_rows, 0, lo), ARM_MOUSE_R)],
        "desk_sip": [with_arms(compose(sit_rows, 0, lo), ARM_SIP)],
        "wave": [with_arms(compose(stand_rows, 0, lo), ARM_V_RIGHT),
                 with_arms(compose(stand_rows, 0, lo), ARM_WAVE2_RIGHT)],
        "celebrate": [with_arms(compose(up_rows, 0, lo), both_up),
                      with_arms(compose(HEAD + BODY_NOARM + LEGS_PASS, -3, lo), both_up, -3)],
        "dangle": [with_arms(compose(HEAD + BODY_NOARM + LEGS_SPREAD, 0, lo), both_up),
                   with_arms(compose(HEAD + BODY_NOARM + LEGS_PASS, 0, lo), both_up)],
        # 정면
        "front": [f_stand],
        "front_wave": [with_arms(compose(HEAD_F + BF[:1] + BFN[1:4] + BF[4:] + LEGS_STAND), ARM_V_RIGHT),
                       with_arms(compose(HEAD_F + BF[:1] + BFN[1:4] + BF[4:] + LEGS_STAND), ARM_WAVE2_RIGHT)],
        "front_cheer": [with_arms(compose(f_up), both_up),
                        with_arms(compose(HEAD_F + BFN + LJ, -3), both_up, -3)],
        "front_trophy": [with_arms(compose(f_up), both_up + TROPHY),
                         with_arms(compose(f_up, -1), both_up + TROPHY, -1)],
        "front_selfie": [with_arms(compose(f_up), ARM_V_RIGHT + PHONE)],
        "front_eat": [compose(HEAD_F + BF + LEGS_STAND, 0, SNACK_CHEST),
                      compose(HEAD_F + BF + LEGS_STAND, 0, SNACK_MOUTH)],
        # 뒷모습
        "back": [r_stand],
        "back_point": [with_arms(compose(HEAD_R + BR[:1] + BRN[1:4] + BR[4:] + LEGS_STAND), ARM_V_RIGHT),
                       with_arms(compose(HEAD_R + BR[:1] + BRN[1:4] + BR[4:] + LEGS_STAND, -1), ARM_V_RIGHT, -1)],
        "back_climb": [with_arms(compose(r_up), ARM_CLIMB_HI_L + ARM_CLIMB_LO_R),
                       with_arms(compose(r_up, -1), ARM_CLIMB_LO_L + ARM_CLIMB_HI_R, -1)],
    }
    t0 = stand
    t1 = rotate(t0)
    t2 = rotate(t1)
    t3 = rotate(t2)
    poses["tumble"] = [t1, t2, t3, t0]
    poses["lie"] = [rotate(r_stand)]          # 등 돌리고 누워 자기
    # 팔굽혀펴기 (엎드린 옆모습: 내려감 / 올라옴)
    low = rotate(stand)
    high = [row[:] for row in low[1:]] + [["."] * CW]
    for yy, ch in ((18, "S"), (19, "G")):
        high[yy][8] = ch
    for yy in (18, 19):
        for nx in (7, 9):
            if high[yy][nx] == ".":
                high[yy][nx] = "O"
    poses["pushup"] = [low, high]
    # 휴대폰 보기 (정면, 두 손으로 폰)
    phone_pts = [(4, 10, "G"), (7, 10, "G"), (5, 10, "b"), (6, 10, "b")]
    poses["front_phone"] = [with_arms(compose(f_up), phone_pts),
                            with_arms(compose(f_up), phone_pts[:2] + [(5, 10, "V"), (6, 10, "b")])]
    return poses


def build_crew_poses():
    stand_rows = CREW_HEAD + BODY_NEUTRAL + LEGS_STAND
    crouch_rows = [BLANK, BLANK] + CREW_HEAD + BODY_NEUTRAL + LEGS_CROUCH
    return {
        "run": [compose(CREW_HEAD + BODY_FWD + LEGS_SPREAD), compose(CREW_HEAD + BODY_BACK + LEGS_PASS, -1)],
        "work": [compose(crouch_rows, 0, TIRE_IN_HAND), compose(crouch_rows, 1, TIRE_IN_HAND)],
        "stand": [compose(stand_rows)],
    }


BIG_FLAG = [
    ["P...........",
     "PXXXXXXXX...",
     "PXXXXXXXXX..",
     "PXXXXXXXXXX.",
     "PXXXXXXXXX..",
     "PXXXXXXXX...",
     "P...........",
     "P...........",
     "P...........",
     "P..........."],
    ["P...........",
     "PXXXXXXX....",
     "PXXXXXXXXXX.",
     "PXXXXXXXXXXX",
     "PXXXXXXXXXX.",
     "PXXXXXX.....",
     "P...........",
     "P...........",
     "P...........",
     "P..........."],
]
HEART = [".HH.HH.", "HwHHHHH", "HHHHHHH", ".HHHHH.", "..HHH..", "...H..."]

# ---------------------------------------------------------------------------
# 레이스용 포뮬러 카 (위에서 본 모습, 위쪽을 보고 있음) - 오리지널 디자인
#   S 팀 색  W 날개(팀 포인트 색)  s 사이드포드 포인트  H 헬멧  h 헬멧 무늬  K 타이어  O 테두리
# ---------------------------------------------------------------------------
CAR_TOP = [
    "..OOOOOOO..",
    ".OWWWWWWWO.",
    "...OSSSO...",
    "....OSO....",
    "OKO.OSO.OKO",
    "OKOOSSSOOKO",
    "OKO.SSS.OKO",
    "....SSS....",
    "...OSSSO...",
    "..OSSHSSO..",
    "..OSHhHSO..",
    "..OSSHSSO..",
    "..OSSSSSO..",
    "..OSsSsSO..",
    ".OSSsSsSSO.",
    "OKOSSSSSOKO",
    "OKOSSSSSOKO",
    "OKO.SSS.OKO",
    "...OSSSO...",
    ".OWWWWWWWO.",
    ".OOOOOOOOO.",
]
CAR_DIRS = ["up", "right", "down", "left"]

# 세이프티카 (위에서 본 일반 승용차 + 지붕 경광등) - 오리지널 디자인
#   B 차체  G 유리  Y 헤드라이트  S 주황 줄무늬  T 후미등  L/M 경광등 (번갈아 깜빡)
SC_TOP = [
    "...OOOOO...",
    "..OBBBBBO..",
    ".OBYBBBYBO.",
    ".OBBBBBBBO.",
    "OKBBBBBBBKO",
    "OKBBBBBBBKO",
    ".OBGGGGGBO.",
    ".OBGGGGGBO.",
    ".OBBBBBBBO.",
    ".OBLLBMMBO.",
    ".OBBBBBBBO.",
    ".OBBSSSBBO.",
    ".OBBSSSBBO.",
    ".OBGGGGGBO.",
    ".OBBBBBBBO.",
    "OKBBBBBBBKO",
    "OKBBBBBBBKO",
    ".OBBBBBBBO.",
    ".OTBBBBBTO.",
    "..OOOOOOO..",
]

# 레이스 중 내 드라이버 팀 라디오 (상황별)
DRIVER_RADIO = {
    "good": ["The car feels amazing today!", "Grip is unreal right now!", "I'm flying out here!",
             "Love this car. Love it!", "Feeling good, let's keep pushing!", "This is so much fun!"],
    "tyres": ["My tyres are dead!", "No grip! The rears are gone!", "How long on these tyres?!",
              "These tyres feel like ice!", "I'm sliding everywhere!"],
    "rain": ["It's so slippery, I can't see a thing!", "Aquaplaning everywhere!",
             "Who ordered this rain?!"],
    "sc": ["Come on, safety car, go faster!", "My tyres are getting cold...",
           "Is the safety car on a Sunday drive?!"],
    "bad": ["Why is the car so slow?!", "No power on the straights!", "He moved under braking!",
            "Blue flags! He's in my way!", "The steering feels weird...", "Something's wrong with the car!"],
    "fun": ["My drink bottle is empty!", "Is it lunchtime yet?", "My seat is so uncomfortable!",
            "Did someone leave the oven on?", "Tell my cat I said hi."],
}
ENGINEER_REPLY = ["Copy, we're checking.", "Understood. Keep it on track.", "Copy. Stay focused.",
                  "We hear you. Push on.", "Noted. Keep going, mate."]
WIN_RADIO = ["YES! YES! YES! What a race!", "Thank you guys, the car was perfect!",
             "We did it! This one's for the whole team!", "I'm shaking, that was crazy!",
             "Get in there! P1, baby!"]
ENGINEER_WIN = ["Fantastic job. You are the race winner!", "P1! Brilliant drive, mate!",
                "Race winner! Enjoy the champagne!"]
# 포디움 말풍선 (아무 드라이버나 1~3위)
PODIUM_TALK = {
    0: ["우승이다!!", "팀 최고! 다들 고마워!", "샴페인 누가 좀 따줘 ㅋㅋ", "이 맛에 레이싱하지!",
        "엄마 나 우승했어!", "다음 레이스도 내 거야", "타이어 끝까지 버텼다…!", "오늘 차 진짜 날아다녔어",
        "트로피 무거워…!"],
    1: ["아깝다… 다음엔 1등!", "그래도 포디움!", "조금만 더 빨랐으면…", "축하해, 다음엔 내 차례야"],
    2: ["포디움이면 충분해!", "샴페인은 나도 마실래", "3등도 메달이다!", "와 여기 올라와 봤다"],
}


def rotate_grid(rows, quarter_turns):
    """격자를 시계 방향으로 90도씩 돌림"""
    g = [list(r) for r in rows]
    for _ in range(quarter_turns % 4):
        g = [list(row) for row in zip(*g[::-1])]
    return ["".join(r) for r in g]


class TrackPath:
    """화면 가장자리를 도는 둥근 사각형 트랙. 아래(왼쪽으로) -> 왼쪽(위로) -> 위(오른쪽으로) -> 오른쪽(아래로)"""

    def __init__(self, W, bottom, margin, radius, start_x):
        x0, x1, y0, y1, R = margin, W - margin, margin, bottom - margin, radius
        pts = []

        def line(ax, ay, bx, by):
            n = max(1, int(math.hypot(bx - ax, by - ay)))
            for i in range(n):
                pts.append((ax + (bx - ax) * i / n, ay + (by - ay) * i / n))

        def arc(cx, cy, a0, a1):
            n = max(2, int(abs(a1 - a0) * R))
            for i in range(n):
                a = math.radians(a0 + (a1 - a0) * i / n)
                pts.append((cx + R * math.cos(a), cy + R * math.sin(a)))

        start_x = min(max(start_x, x0 + R + 5), x1 - R - 5)
        line(start_x, y1, x0 + R, y1)
        arc(x0 + R, y1 - R, 90, 180)
        line(x0, y1 - R, x0, y0 + R)
        arc(x0 + R, y0 + R, 180, 270)
        line(x0 + R, y0, x1 - R, y0)
        arc(x1 - R, y0 + R, 270, 360)
        line(x1, y0 + R, x1, y1 - R)
        arc(x1 - R, y1 - R, 0, 90)
        line(x1 - R, y1, start_x, y1)
        self.pts = pts
        self.cum = [0.0]
        for i in range(1, len(pts)):
            self.cum.append(self.cum[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
        self.L = self.cum[-1] + math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1])
        self.bounds = (x0, y0, x1, y1)

    def _index(self, s):
        import bisect
        s %= self.L
        i = bisect.bisect_right(self.cum, s) - 1
        return max(0, min(i, len(self.pts) - 1)), s

    def point(self, s, lateral=0.0):
        """트랙 위 위치 s(픽셀) -> (x, y, 방향). lateral = 안쪽으로 밀린 거리"""
        i, s = self._index(s)
        j = (i + 1) % len(self.pts)
        (ax, ay), (bx, by) = self.pts[i], self.pts[j]
        seg = max(1e-6, math.hypot(bx - ax, by - ay))
        t = min(1.0, max(0.0, (s - self.cum[i]) / seg))
        dx, dy = (bx - ax) / seg, (by - ay) / seg
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        nx, ny = -dy, dx                        # 트랙 안쪽 방향
        if abs(dx) >= abs(dy):
            d = "left" if dx < 0 else "right"
        else:
            d = "up" if dy < 0 else "down"
        return x + nx * lateral, y + ny * lateral, d

    def normal(self, s):
        i, _s = self._index(s)
        j = (i + 1) % len(self.pts)
        (ax, ay), (bx, by) = self.pts[i], self.pts[j]
        seg = max(1e-6, math.hypot(bx - ax, by - ay))
        dx, dy = (bx - ax) / seg, (by - ay) / seg
        return -dy, dx, dx, dy

    def nearest_s(self, x, y):
        best, bs = None, 0.0
        for i in range(0, len(self.pts), 3):
            px, py = self.pts[i]
            d = (px - x) ** 2 + (py - y) ** 2
            if best is None or d < best:
                best, bs = d, self.cum[i]
        return bs

    def polyline(self, lateral, step=12):
        out = []
        s = 0.0
        while s < self.L:
            x, y, _d = self.point(s, lateral)
            out += [x, y]
            s += step
        x, y, _d = self.point(0.0, lateral)
        return out + [x, y]


# 보급 상자 / 황금 헬멧으로만 얻는 희귀 꾸미기
RARE_COLORS = [("네온 핑크", "#ff2fd6"), ("형광 초록", "#39ff14"), ("크롬", "#e6edf5"), ("딥 퍼플", "#4b0fa8"),
               ("황금빛", "#ffc83d")]
RARE_PATTERNS = {"stars": "별무늬", "flame": "불꽃"}

# 이벤트 도감
DEX = [("crate", "보급 상자"), ("crate_rare", "상자에서 희귀 아이템"), ("cat", "떠돌이 고양이"),
       ("cat_pet", "고양이 붙잡기 (클릭)"), ("reporter", "기자 인터뷰"), ("invite", "깜짝 레이스 초대"),
       ("invite_join", "깜짝 레이스 참가"), ("meteor", "유성우"), ("golden", "황금 헬멧 방문자"),
       ("golden_click", "황금 헬멧 붙잡기 (클릭)"), ("rainbow", "무지개"), ("fans", "팬 사인회")]

# 오리지널 픽셀: 고양이 / 팬 / 보급 상자
CAT = {
    "walk": [["............O.O.",
              "O..........OgOgO",
              "Og.........OgggO",
              "Og........OgkgkO",
              ".OgOOOOOOOggpggO",
              "..OgggggggggggO.",
              "..OgwgggggwgggO.",
              "..OgO.OgO.OgO.O.",
              "..OO..OO..OO.OO."],
             ["............O.O.",
              "...........OgOgO",
              ".O.........OgggO",
              "Og........OgkgkO",
              "OgOOOOOOOOggpggO",
              ".OgggggggggggO..",
              "..OgwgggggwgggO.",
              "...OgOgO..OgOgO.",
              "...OOOO...OOOO.."]],
    "sit": [["............O.O.",
             "...........OgOgO",
             "...........OgggO",
             "..........OgkgkO",
             "......OOOOggpggO",
             "....OOggggggggO.",
             "O..OgggggwgggO..",
             "OgOggggggggggO..",
             ".OOOOOOOOOOOO..."]],
}
CAT_PAL = {"O": "#15171d", "g": "#9aa3b2", "w": "#e9ecf2", "p": "#ff9ab5", "k": "#15171d"}
FAN = [["..HHH..", ".HHHHH.", ".HFFFH.", "..FFF..", ".SSSSS.", "SSSSSSS", ".SSSSS.", ".PP.PP.", ".PP.PP.", ".BB.BB."],
       ["..HHH..", ".HHHHH.", ".HFFFH.", "..FFF..", ".SSSSS.", "SSSSSSS", ".SSSSS.", ".PPPP..", "PP..PP.", "BB...BB"]]
FAN_COLORS = ["#ff7b6b", "#38b6ff", "#9be000", "#ffd400", "#b9a3ff", "#ff4fa0"]
CRATE = ["OOOOOOOOOOOO",
         "OccdccccdccO",
         "OccdccccdccO",
         "OdddddddddddO"[:12],
         "OccdccccdccO",
         "OccdccccdccO",
         "OccdccccdccO",
         "OOOOOOOOOOOO"]
CRATE_PAL = {"O": "#3a2a1a", "c": "#c08a4a", "d": "#7a5228"}
TIRE_ICON = [".OOOO.", "OccccO", "OcOOcO", "OcOOcO", "OccccO", ".OOOO."]
FLAG_ICON = ["O......", "OYYYYY.", "OYYYYY.", "OYYYYY.", "O......", "O......"]
SC_CAR = [
    "..........LLLL............",
    ".........OOOOOO...........",
    "......OOOWWWWWWOOO........",
    "....OOWWWWbbbWWWWWOOO.....",
    "..OOWWWWWWbbbbWWWWWWWOO...",
    ".OWWWWWWWWWWWWWWWWWWWWWWO.",
    ".OWWdddddddddddddddddWWWO.",
    "..OOKKKOOOOOOOOOOOKKKOOO..",
    "...OKkKO.........OKkKO....",
    "....OOO...........OOO.....",
]
FIXED = {"O": "#15171d", "V": "#26324a", "v": "#9fd3ff", "G": "#2a2c33", "B": "#101114",
         "F": "#e3b98f", "K": "#18191d", "k": "#8a8f99", "L": "#fff3a0", "Y": "#ffd400",
         "W": "#e8eaee", "b": "#2a3446", "d": "#ff8a1f", "c": "#c8843a"}


def build_drivers():
    out = []
    for team, suit, suit2, (name, code, helmet, helmet2) in TEAMS:
        out.append({"team": team, "name": name, "code": code, "suit": suit, "suit2": suit2,
                    "helmet": helmet, "helmet2": helmet2, "id": code, "pattern": "stripes"})
    return out


# ---------------------------------------------------------------------------
# 커리어 (레벨 / 능력치 / 팀 시트 / 이적 / 헬멧)
# ---------------------------------------------------------------------------
PLAYER_ID = "@me"
# 팀 머신 성능 (1.00 = 평균). 시즌마다 조금씩 바뀜
DEFAULT_RATINGS = [1.035, 0.985, 1.010, 1.045, 0.970, 0.995, 1.020, 0.960, 0.975, 1.000, 0.965]
STAT_NAMES = {"pace": "최고 속도", "tyre": "타이어 관리", "start": "스타트"}
STAT_MAX = 10
LEVEL_MAX = 50
HELMET_COLORS = [
    ("빨강", "#e0242f"), ("진홍", "#9e1030"), ("코랄", "#ff7b6b"), ("주황", "#ff7a00"),
    ("금색", "#e8b923"), ("노랑", "#ffd400"), ("라임", "#9be000"), ("초록", "#12a150"),
    ("올리브", "#6b7a2a"), ("민트", "#00d4a6"), ("청록", "#0f8a8a"), ("하늘", "#38b6ff"),
    ("파랑", "#1e5bff"), ("남색", "#14246b"), ("보라", "#7a3cff"), ("라벤더", "#b9a3ff"),
    ("분홍", "#ff4fa0"), ("연분홍", "#ffb3cf"), ("갈색", "#7a4a2a"), ("베이지", "#e6d3a8"),
    ("흰색", "#ffffff"), ("은색", "#b8c0cc"), ("회색", "#5b6472"), ("검정", "#2a2c33"),
]
SUIT_COLORS = HELMET_COLORS
# 헬멧 무늬: (x, y) 칸을 줄무늬 색으로 칠할지
HELMET_PATTERNS = {
    "stripes": ("두 줄", None),
    "solid":   ("단색", lambda x, y: False),
    "split":   ("위아래 반반", lambda x, y: y <= 3),
    "top":     ("윗선 하나", lambda x, y: y in (1, 2)),
    "checker": ("체크", lambda x, y: (x + y) % 2 == 0),
    "dots":    ("물방울", lambda x, y: (x * 3 + y * 5) % 4 == 0),
    "bolt":    ("번개", lambda x, y: x + y in (8, 9) or (y == 3 and x == 5)),
    "band":    ("아랫단", lambda x, y: y >= 5),
    "vstripe": ("세로 줄", lambda x, y: x in (4, 5)),
    "chevron": ("V자", lambda x, y: abs(x - 5) == y - 1 or abs(x - 5) == y - 2),
    "stars":   ("별무늬", lambda x, y: (x, y) in {(3, 2), (5, 4), (8, 2), (2, 5), (9, 1), (4, 1)}),
    "flame":   ("불꽃", lambda x, y: y >= 4 or (y == 3 and x % 2 == 0)),
}
SUIT_PATTERNS = {
    "basic":    "기본",
    "solid":    "단색",
    "shoulder": "어깨 포인트",
    "belt":     "가로 띠",
    "vertical": "세로 줄",
    "diagonal": "사선",
}


def head_for(pattern, base=None):
    base = HEAD if base is None else base
    fn = HELMET_PATTERNS.get(pattern, HELMET_PATTERNS["stripes"])[1]
    if fn is None:
        return base
    out = []
    for y, row in enumerate(base):
        out.append("".join(("h" if fn(x, y) else "H") if ch in "Hh" else ch for x, ch in enumerate(row)))
    return out


def suit_rows(rows, pattern, part):
    """part: 'body' (5줄) / 'legs' / 'other'"""
    if pattern in (None, "basic"):
        return rows
    out = []
    for y, row in enumerate(rows):
        if pattern == "solid":
            row = row.replace("s", "S")
        elif pattern == "shoulder" and part == "body":
            row = row.replace("s", "S")
            if y in (0, 1):
                row = row.replace("S", "s")
        elif pattern == "belt" and part == "body":
            row = row.replace("s", "S")
            if y in (2, 4):
                row = row.replace("S", "s")
        elif pattern in ("vertical", "diagonal") and part == "body":
            chars = list(row)
            for x, ch in enumerate(chars):
                if ch in "Ss":
                    on = x in (5, 6) if pattern == "vertical" else (x + y) % 3 == 0
                    chars[x] = "s" if on else "S"
            row = "".join(chars)
        elif pattern in ("shoulder", "belt", "vertical", "diagonal"):
            row = row.replace("s", "S")
        out.append(row)
    return out


def need_xp(level):
    return 100 + 25 * (level - 1)


def default_career(team=7):
    return {
        "player": {"name": "Rookie", "code": "ROK", "helmet": "#ffd400", "helmet2": "#22242a"},
        "seats": {str(t): TEAMS[t][3][1] for t in range(len(TEAMS))},
        "team": team,
        "ratings": list(DEFAULT_RATINGS),
        "xp": 0, "level": 1, "sp": 0,
        "stats": {"pace": 0, "tyre": 0, "start": 0},
        "titles": 0, "wins": 0, "podiums": 0, "races": 0, "best": None,
        "offers": [], "history": [],
        "custom": {},        # 드라이버별 꾸미기 {id: {name, code, helmet, helmet2, pattern}}
        "team_custom": {},   # 팀별 수트 {팀번호: {suit, suit2, suit_pattern}}
        "bond": default_bond(),
    }


def _same_type(v, d):
    if isinstance(d, bool):
        return isinstance(v, bool)
    if isinstance(d, (int, float)) and not isinstance(d, bool):
        return isinstance(v, (int, float)) and not isinstance(v, bool) and v == v
    if d is None:
        return True
    return isinstance(v, type(d))


def fix_career(c, old_player=None):
    if not isinstance(c, dict):
        c = {}
    if not (isinstance(old_player, int) and 0 <= old_player < len(TEAMS)):
        old_player = None
    base = default_career(old_player if isinstance(old_player, int) else 7)
    # 저장 파일 값이 이상하면(타입이 다르면) 기본값으로
    for k, v in base.items():
        if k in c and not _same_type(c[k], v):
            c[k] = v
    for sub in ("player", "stats", "bond", "seats", "custom", "team_custom"):
        if not isinstance(c.get(sub, {}), dict):
            c[sub] = base[sub]
    for k, v in base.items():
        c.setdefault(k, v)
    for k, v in base["player"].items():
        c["player"].setdefault(k, v)
    for k, v in base["stats"].items():
        c["stats"].setdefault(k, v)
    for k, v in default_bond().items():
        c["bond"].setdefault(k, v)
        if v is not None and not _same_type(c["bond"][k], v):
            c["bond"][k] = v
    for k, v in base["player"].items():
        if not isinstance(c["player"].get(k), str):
            c["player"][k] = v
    for k in base["stats"]:
        c["stats"][k] = int(min(STAT_MAX, max(0, c["stats"][k] if _same_type(c["stats"][k], 0) else 0)))
    c["ratings"] = [float(x) if _same_type(x, 1.0) else DEFAULT_RATINGS[i % len(DEFAULT_RATINGS)]
                    for i, x in enumerate(c["ratings"])]
    c["level"] = int(min(LEVEL_MAX, max(1, c["level"])))
    for k in ("xp", "sp", "titles", "wins", "podiums", "races"):
        c[k] = int(max(0, c[k]))
    c["offers"] = [t for t in c["offers"] if isinstance(t, int) and 0 <= t < len(TEAMS)]
    for sub in ("aff", "hunger", "rel", "dex"):
        if not isinstance(c["bond"].get(sub), dict):
            c["bond"][sub] = {}
    if not isinstance(c["bond"].get("unlocks"), list):
        c["bond"]["unlocks"] = []
    c["seats"] = {k: v for k, v in c["seats"].items() if isinstance(v, str)}
    if len(c["ratings"]) < len(TEAMS):
        c["ratings"] = list(c["ratings"]) + DEFAULT_RATINGS[len(c["ratings"]):len(TEAMS)]
    c["ratings"] = c["ratings"][:len(TEAMS)]
    if not (isinstance(c["team"], int) and 0 <= c["team"] < len(TEAMS)):
        c["team"] = 7
    # 내 팀 시트는 항상 나
    for t in range(len(TEAMS)):
        c["seats"].setdefault(str(t), TEAMS[t][3][1])
        if c["seats"][str(t)] == PLAYER_ID and t != c["team"]:
            c["seats"][str(t)] = TEAMS[t][3][1]
    c["seats"][str(c["team"])] = PLAYER_ID
    return c


def _hex_or(value, default):
    if isinstance(value, str) and len(value) == 7 and value.startswith("#"):
        try:
            int(value[1:], 16)
            return value
        except ValueError:
            pass
    return default


def make_lineup(career):
    """팀 순서대로 드라이버 목록 (내 팀 자리에는 내가 들어감)"""
    ai = {d["id"]: d for d in build_drivers()}
    out = []
    for t, (team, suit, suit2, _m) in enumerate(TEAMS):
        occ = career["seats"][str(t)]
        if occ == PLAYER_ID:
            p = career["player"]
            base = {"name": p["name"], "code": p["code"], "helmet": p["helmet"],
                    "helmet2": p["helmet2"], "id": PLAYER_ID, "pattern": p.get("pattern", "stripes")}
        else:
            base = dict(ai.get(occ) or ai[TEAMS[t][3][1]])
            base.update(career.get("custom", {}).get(base["id"], {}))
        tc = career.get("team_custom", {}).get(str(t), {})
        base.update({"team": team, "suit": tc.get("suit", suit), "suit2": tc.get("suit2", suit2),
                     "suit_pattern": tc.get("suit_pattern", "basic"), "team_idx": t})
        # 머신 색 (따로 안 정하면 수트 색을 따라감)
        base["car"] = _hex_or(tc.get("car"), base["suit"])
        base["car2"] = _hex_or(tc.get("car2"), base["suit2"])
        out.append(base)
    return out


def team_rank(career):
    """머신 성능 순위 (0 = 가장 빠름)"""
    order = sorted(range(len(TEAMS)), key=lambda t: -career["ratings"][t])
    return {t: k for k, t in enumerate(order)}


def palette_for(d):
    p = dict(FIXED)
    p.update({"H": d["helmet"], "h": d["helmet2"], "S": d["suit"], "s": d["suit2"], "C": d["suit"]})
    return p


# ---------------------------------------------------------------------------
# 레이스 로직 (화면과 분리)
# ---------------------------------------------------------------------------
class Runner:
    def __init__(self, idx, d):
        self.idx, self.d = idx, d
        self.held = False
        self.reset(0.0, 1)

    def reset(self, pos, lane):
        self.pos = pos
        self.speed = 0.0
        self.pace = random.uniform(AI_PACE_MIN, AI_PACE_MAX)
        self.lane = lane
        self.lane_y = [0, 6, 12][lane]
        self.compound = random.choice("SSMMMH")
        self.next_compound = None
        self.wear = 0.0
        self.pit_t = 0.0
        self.pit_total = 0.0
        self.pit_pending = None
        self.spin_t = 0.0
        self.finished_at = None
        self.lap_done = 0
        self.lap_start = 0.0
        self.best_lap = None
        self.look_t = 0.0
        self.slip = False
        self.slip_t = 0.0
        self.drs_t = 0.0
        self.drs_cd = 0.0
        self.anim = random.random() * 4
        self.warm = random.random() * 4
        self.pits = 0
        self.pit_go = False        # 피트 박스로 가는 중
        self.pit_exit_left = 0.0   # 피트 박스에서 피트 레인 출구까지 남은 거리


class Race:
    GRID, RACE, RESULTS = "grid", "race", "results"
    LANES = [0, 6, 12]

    def __init__(self, drivers, lap_len, player_idx=0, season=None, career=None):
        self.lap_len = float(lap_len)
        self.runners = [Runner(i, d) for i, d in enumerate(drivers)]
        self.player_idx = player_idx
        self.career = career if career is not None else fix_career({})
        self.season = season if season is not None else {}
        self.season.setdefault("season", 1)
        self.season.setdefault("round", 0)
        self.season.setdefault("points", {})
        self.season.setdefault("champions", [])
        self.season.setdefault("wins", 0)
        self.rain_enabled = RAIN_ENABLED
        self.pit_frac = 0.93       # 피트 레인 가운데 (PIT 표지판)
        self.pit_gap = 0.01        # 피트 박스 사이 간격 (한 바퀴 비율)
        self.pit_merge = 0.03      # 피트 레인 들어가고 나오는 길이
        self.t = 0.0
        self.last_input = 0.0
        self.key_times = []
        self.energy = 0.0
        self.boost_t = 0.0
        self.radio = []
        self.last_result = None
        self.new_race()

    def set_lineup(self, drivers, player_idx):
        for r, d in zip(self.runners, drivers):
            r.d = d
        self.player_idx = player_idx

    def stat(self, k):
        return self.career["stats"].get(k, 0)

    # --- 준비 ---
    @property
    def circuit(self):
        return CIRCUITS[self.season["round"] % len(CIRCUITS)]

    @property
    def laps(self):
        return self.circuit[1]

    @property
    def total(self):
        return self.laps * self.lap_len

    def new_race(self):
        order = list(range(len(self.runners)))
        random.shuffle(order)
        self.grid_order = order
        for g, i in enumerate(order):
            self.runners[i].reset(-g * 16.0, g % 3)
            self.runners[i].pace *= self.career["ratings"][i]
        self.state = Race.GRID
        self.hold = random.uniform(0.3, 2.0)
        self.grid_total = 9.0 + self.hold
        self.timer = self.grid_total
        self.red_t = 0.0
        self.red_used = False
        self.relight_t = 0.0
        self.relight_total = 0.0
        self.lights_off_t = 0.0
        self.clock = 0.0
        self.finish_order = []
        self.leader_finish = None
        self.energy = 0.0
        self.sc_t = 0.0
        self.sc_pos = None
        self.sc_leave_t = 0.0
        self.sc_used = False
        self.yellow_t = 0.0
        self.fastest = None          # (시간, idx)
        self.gap_radio_t = 12.0
        self.mood_radio_t = random.uniform(15.0, 25.0)
        self.last_gain_t = -99.0
        self.last_loss_t = -99.0
        self.idle_radio_done = False
        self.radio_cd = {}
        self.boost_t = 0.0
        self.ovt_count = 0
        self.ovt_player = 0
        exp_dur = self.total / 75.0
        self.raining = False
        self.rain_start = self.rain_end = None
        if self.rain_enabled and random.random() < self.circuit[2]:
            self.rain_start = random.uniform(0.2, 0.55) * exp_dur
            self.rain_end = self.rain_start + random.uniform(25, 45)
        self.player_overtook = False
        self.lap_log = []
        self.hand_moved = False
        self.say("Radio check. Warm up!", "start", 0)

    def lights(self):
        """출발 신호등 켜진 개수 (몸풀기 중이면 0)"""
        if self.state == Race.GRID:
            el = self.grid_total - self.timer
            return 0 if el < 4.0 else min(5, int(el - 4.0) + 1)
        if self.state == Race.RACE and self.relight_t > 0:
            el = self.relight_total - self.relight_t
            return 0 if el < 1.0 else min(5, int(el - 1.0) + 1)
        return 0

    def gantry_visible(self):
        return (self.state == Race.GRID and self.grid_total - self.timer >= 3.0) or \
               (self.state == Race.RACE and (self.relight_t > 0 or self.lights_off_t > 0))

    def red_flag(self):
        self.red_used = True
        self.red_t = 8.0
        self.sc_t = 0.0
        self.sc_leave_t = 0.0
        self.sc_pos = None
        self.say("RED FLAG! Session suspended.")

    # --- 입력 ---
    def add_input(self, keys=0, mouse_dist=0.0):
        if keys or mouse_dist > 0.5:
            self.last_input = self.t
        if keys:
            self.key_times.extend([self.t] * keys)
        eff = 1.0 + 0.03 * self.stat("pace")
        self.energy += (keys * KEY_BOOST + mouse_dist * MOUSE_BOOST) * eff
        self.energy = min(self.energy, PLAYER_MAX_SPEED * 1.5)

    @property
    def idle(self):
        return self.t - self.last_input

    N_BOXES = 11

    def box_frac(self, r):
        """팀마다 자기 피트 박스 (팀 순서대로 나란히)"""
        slot = r.d.get("team_idx", r.idx) % self.N_BOXES
        return (self.pit_frac + (slot - (self.N_BOXES - 1) / 2) * self.pit_gap) % 1.0

    def lane_entry_frac(self):
        return (self.pit_frac - ((self.N_BOXES - 1) / 2 + 0.6) * self.pit_gap - self.pit_merge) % 1.0

    def lane_exit_frac(self):
        return (self.pit_frac + ((self.N_BOXES - 1) / 2 + 0.6) * self.pit_gap + self.pit_merge) % 1.0

    def say(self, text, key=None, cooldown=4.0, room=3):
        if key is not None:
            if self.t < self.radio_cd.get(key, -1):
                return
            self.radio_cd[key] = self.t + cooldown
        if len(self.radio) < room:
            self.radio.append(text)

    def driver_radio(self, player):
        """내 드라이버가 가끔 하는 불평/자랑"""
        p = self.position_of(player.idx)
        if self.sc_t > 0:
            kind = "sc"
        elif self.raining and random.random() < 0.6:
            kind = "rain"
        elif player.wear > 0.14 and random.random() < 0.7:
            kind = "tyres"
        elif self.t - self.last_gain_t < 12 or (p <= 3 and random.random() < 0.6):
            kind = "good"
        elif self.t - self.last_loss_t < 12 or p >= 6:
            kind = "bad"
        else:
            kind = random.choice(["good", "bad", "fun"])
        if random.random() < 0.15:
            kind = "fun"
        self.say(f"{player.d['code']}: {random.choice(DRIVER_RADIO[kind])}")
        if kind in ("tyres", "bad", "sc", "rain") and random.random() < 0.5:
            self.say(random.choice(ENGINEER_REPLY))

    # --- 순위 ---
    def standings(self):
        fo = self.finish_order

        def key(r):
            if r.finished_at is not None:
                return (1, -fo.index(r.idx))
            return (0, r.pos)
        return sorted(self.runners, key=key, reverse=True)

    def position_of(self, idx):
        for p, r in enumerate(self.standings(), 1):
            if r.idx == idx:
                return p
        return 0

    def lap_of(self, r):
        return min(self.laps, max(1, int(max(0.0, r.pos) // self.lap_len) + 1))

    def racing(self, r):
        return r.finished_at is None and r.pit_t <= 0 and r.spin_t <= 0 and not r.held

    def tyre_mult(self, r):
        col, dry, wet, _ = TYRES[r.compound]
        return wet if self.raining else dry

    # --- 진행 ---
    def tick_input(self, dt):
        self.t += dt
        self.energy *= math.exp(-ENERGY_DECAY * dt)
        self.key_times = [k for k in self.key_times if self.t - k < 1.0]

    def move_runner(self, r, new_pos):
        """레이스 중 손으로 옮겨 놓았을 때"""
        if self.state == Race.RACE:
            self.hand_moved = True
        r.pos = max(-150.0, new_pos)
        r.lap_done = max(0, int(r.pos // self.lap_len)) if r.pos >= 0 else 0
        r.speed = 0.0
        r.lane = random.randint(0, 2)
        if r.finished_at is None and r.pos >= self.total:
            r.pos = self.total - 1.0

    def step(self, dt):
        self.tick_input(dt)
        if len(self.key_times) >= COMBO_KPS and self.state == Race.RACE:
            if self.boost_t <= 0:
                self.say("BOOST! Keep it flat!", "boost", 12)
            self.boost_t = 0.5
        self.boost_t = max(0.0, self.boost_t - dt)
        for r in self.runners:
            r.look_t = max(0.0, r.look_t - dt)

        if self.state == Race.GRID:
            self.timer -= dt
            for r in self.runners:
                r.speed = 0.0
                r.anim += dt * 4
            if self.timer <= 0:
                self.state = Race.RACE
                self.lights_off_t = 1.5
                for r in self.runners:
                    r.lap_start = 0.0
                self.say("Lights out! Go! Go! Go!", "go", 0)
            return
        if self.state == Race.RESULTS:
            self.timer -= dt
            for r in self.runners:
                r.speed = 20.0
                r.pos += r.speed * dt
                r.anim += dt * 5
            if self.timer <= 0:
                self.season["round"] += 1
                if self.season["round"] >= len(CIRCUITS):
                    self.season["season"] += 1
                    self.season["round"] = 0
                    self.season["points"] = {}
                    rt = self.career["ratings"]
                    for t in range(len(rt)):
                        rt[t] = round(min(1.06, max(0.94, rt[t] + random.uniform(-0.012, 0.012))), 4)
                self.new_race()
            return
        self._step_race(dt)

    def _ahead_of(self, r):
        best, gap = None, None
        for o in self.runners:
            if o is r or not self.racing(o):
                continue
            g = o.pos - r.pos
            if g > 0 and (gap is None or g < gap):
                best, gap = o, g
        return best, gap

    def _start_pit(self, r):
        remaining = (self.total - r.pos) / 75.0
        if self.raining:
            new = "I"
        elif remaining < 70:
            new = "S"
        elif remaining < 110:
            new = "M"
        else:
            new = "H"
        r.next_compound = new
        r.pits += 1
        r.pit_total = random.uniform(2.4, 3.1) if r.idx != self.player_idx else 2.6
        r.pit_t = r.pit_total
        r.pit_pending = None
        r.speed = 0.0
        r.drs_t = 0.0

    def _step_race(self, dt):
        self.clock += dt
        player = self.runners[self.player_idx]
        L = self.lap_len
        self.lights_off_t = max(0.0, self.lights_off_t - dt)

        # 레드 플래그: 모두 멈춤 -> 다시 신호등 -> 재출발
        if self.red_t > 0 or self.relight_t > 0:
            for r in self.runners:
                r.speed = 0.0
                r.drs_t = 0.0
            if self.red_t > 0:
                self.red_t -= dt
                if self.red_t <= 0:
                    self.relight_total = 7.0 + random.uniform(0.3, 1.5)
                    self.relight_t = self.relight_total
                    self.say("Restart! Watch the lights.")
            else:
                self.relight_t -= dt
                if self.relight_t <= 0:
                    self.lights_off_t = 1.5
                    self.say("Lights out! Racing again!")
            return

        # 날씨
        if self.rain_start is not None:
            now_rain = self.rain_start <= self.clock < self.rain_end
            if now_rain != self.raining:
                self.raining = now_rain
                for r in self.runners:
                    if r.finished_at is not None:
                        continue
                    wrong = (r.compound != "I") if now_rain else (r.compound == "I")
                    if wrong:
                        r.pit_pending = 2.0 if r.idx == self.player_idx else random.uniform(0.5, 7.0)
                self.say("Rain! Box for inters." if now_rain else "Track is drying, box for slicks.")
                if now_rain and not self.red_used and random.random() < 0.15:
                    self.red_flag()

        # 세이프티카
        if self.sc_t > 0:
            self.sc_t -= dt
            self.sc_pos += 46.0 * dt
            if self.sc_t <= 0:
                self.sc_leave_t = 3.0
                self.say("Safety car in. Get ready!")
        elif self.sc_leave_t > 0:
            self.sc_leave_t -= dt
            self.sc_pos += 160.0 * dt
            if self.sc_leave_t <= 0:
                self.sc_pos = None
        self.yellow_t = max(0.0, self.yellow_t - dt)
        sc_on = self.sc_t > 0

        # 세이프티카 중 한계 위치 (순서대로)
        limits = {}
        if sc_on:
            limit = self.sc_pos - 40.0
            for r in sorted([r for r in self.runners if self.racing(r)], key=lambda r: -r.pos):
                limits[r.idx] = limit
                limit = min(limit, r.pos) - 22.0

        prev = {r.idx: r.pos for r in self.runners}
        for r in self.runners:
            is_p = r.idx == self.player_idx
            r.drs_t = max(0.0, r.drs_t - dt)
            r.drs_cd = max(0.0, r.drs_cd - dt)
            if r.held:
                r.speed = 0.0
                continue
            if r.spin_t > 0:
                r.spin_t -= dt
                r.speed = 0.0
                continue
            if r.pit_t > 0:
                r.pit_t -= dt
                r.speed = 0.0
                if r.pit_t <= 0:
                    r.pit_exit_left = ((self.lane_exit_frac() - self.box_frac(r)) % 1.0) * L
                    r.compound = r.next_compound or r.compound
                    r.next_compound = None
                    r.wear = 0.0
                    if is_p:
                        self.say("Good stop! Push now.")
                continue
            if r.finished_at is not None:
                r.speed += (25.0 - r.speed) * min(1.0, dt * 2)
                r.pos += r.speed * dt
                r.anim += dt * 5
                continue

            # 피트 결정
            remaining = self.total - r.pos
            if r.pit_pending is None and r.wear > 0.18 and remaining > 0.5 * L:
                r.pit_pending = 1.6 if is_p else 0.0
                if is_p:
                    self.say("Box this lap, box box.")
            if r.pit_pending is not None:
                r.pit_pending -= dt
                if r.pit_pending <= 0 and remaining > 0.15 * L:
                    r.pit_go = True                 # 이제 피트 박스까지 달려감
                    r.pit_pending = None
                if remaining <= 0.15 * L:
                    r.pit_pending = None
            if r.pit_go and remaining <= 0.1 * L:
                r.pit_go = False
            pit_point = self.box_frac(r) * L
            to_box = (pit_point - (r.pos % L)) % L
            entry_to_box = ((self.box_frac(r) - self.lane_entry_frac()) % 1.0) * L

            mult = self.tyre_mult(r) * (1.0 - r.wear)
            ahead, gap = self._ahead_of(r)
            r.slip = ahead is not None and gap < 42 and not sc_on
            if r.slip:
                r.slip_t += dt
                mult *= 1.06
                if r.slip_t > 1.4 and r.drs_cd <= 0 and not self.raining:
                    r.drs_t, r.drs_cd = 2.0, 7.0
                    if is_p:
                        self.say("DRS enabled!", "drs", 6)
            else:
                r.slip_t = 0.0
            if r.drs_t > 0:
                mult *= 1.18

            if is_p:
                car = self.career["ratings"][r.idx]
                cap = PLAYER_MAX_SPEED * (1.0 + 0.02 * self.stat("pace")) * (1.3 if self.boost_t > 0 else 1.0)
                start = 1.0 + 0.04 * self.stat("start") if self.clock < 5 else 1.0
                target = min(self.energy, cap) * mult * car * start
                r.speed += (target - r.speed) * min(1.0, dt * 6)
            else:
                noise = math.sin(self.clock * 0.7 + r.idx * 1.7) * 4.0
                target = r.pace * mult + noise
                r.speed += (target - r.speed) * min(1.0, dt * 2)
            if (r.pit_go and to_box < entry_to_box) or r.pit_exit_left > 0:
                r.speed = min(r.speed, 40.0)        # 피트 레인 속도 제한
            if r.pit_exit_left > 0:
                r.pit_exit_left = max(0.0, r.pit_exit_left - r.speed * dt)
            if r.pit_go and to_box <= r.speed * dt + 0.5:
                r.pos += to_box                     # 피트 박스에 딱 멈춤
                r.pit_go = False
                self._start_pit(r)
                continue
            if sc_on:
                r.speed = min(r.speed, 46.0)
                lim = limits.get(r.idx)
                if lim is not None and r.pos + r.speed * dt > lim:
                    r.speed = max(0.0, (lim - r.pos) / dt)
            r.speed = max(0.0, r.speed)
            r.pos += r.speed * dt
            care = (1.0 - 0.06 * self.stat("tyre")) if is_p else 1.0
            r.wear = min(0.35, r.wear + TYRES[r.compound][3] * care * dt * (r.speed / 70.0))
            if r.speed > 1:
                r.anim += dt * (4 + r.speed / 12.0)

            # 레인 (추월 준비 / 세이프티카 한 줄)
            if sc_on:
                r.lane = 1
            elif ahead is not None and gap < 28 and ahead.lane == r.lane and r.speed > ahead.speed + 2:
                r.lane = random.choice([l for l in (0, 1, 2) if l != ahead.lane])

            # 랩
            if r.pos >= 0:
                done = int(r.pos // L)
                if done > r.lap_done:
                    lt = self.clock - r.lap_start
                    r.lap_start = self.clock
                    r.lap_done = done
                    if r.best_lap is None or lt < r.best_lap:
                        r.best_lap = lt
                    self.lap_log.append({"driver": r.d["code"], "id": r.d["id"], "lap": done,
                                         "lap_time": round(lt, 3), "pos": self.position_of(r.idx),
                                         "compound": r.compound, "raining": self.raining,
                                         "safety_car": self.sc_t > 0})
                    if self.fastest is None or lt < self.fastest[0]:
                        self.fastest = (lt, r.idx)
                        if is_p and done >= 1:
                            self.say("Purple lap! Fastest of the race!")
                    if is_p and done == self.laps - 1:
                        self.say("Last lap, bring it home!")

            # 완주
            if r.pos >= self.total:
                r.finished_at = self.clock
                self.finish_order.append(r.idx)
                if self.leader_finish is None:
                    self.leader_finish = self.clock
                if is_p:
                    p = len(self.finish_order)
                    if p == 1:
                        self.radio.clear()
                        self.say("P1!! You won it!")
                        self.say(f"{r.d['code']}: {random.choice(WIN_RADIO)}", room=4)
                        self.say(random.choice(ENGINEER_WIN), room=4)
                    else:
                        self.say(f"Chequered flag. P{p}.")
                continue

            # 스핀 (AI만)
            if not is_p and not sc_on and self.clock > 6:
                rate = 0.0022 * (3.0 if self.raining else 1.0)
                if random.random() < rate * dt:
                    r.spin_t = SPIN_TIME
                    r.speed = 0.0
                    self.yellow_t = 5.0
                    self.say(f"Yellow flag, {r.d['code']} has spun.", "yellow", 6)
                    leader = self.standings()[0]
                    roll = random.random()
                    if (not self.red_used and roll > 0.92 and self.total - leader.pos > 1.2 * L):
                        self.red_flag()
                    elif (not self.sc_used and roll < 0.55
                            and self.total - leader.pos > 1.2 * L):
                        self.sc_used = True
                        self.sc_t = 14.0
                        self.sc_pos = leader.pos + 140.0
                        self.say("Safety car, safety car. No overtaking.")

        # 레인 부드럽게 + 추월 감지
        for r in self.runners:
            r.lane_y += (Race.LANES[r.lane] - r.lane_y) * min(1.0, dt * 5)
        active = [r for r in self.runners if r.finished_at is None]
        for a in active:
            for b in active:
                if a is b or not self.racing(a) or not self.racing(b):
                    continue
                if prev[a.idx] < prev[b.idx] and a.pos >= b.pos:
                    b.look_t = 0.9
                    self.ovt_count += 1
                    if self.player_idx in (a.idx, b.idx):
                        self.ovt_player += 1
                    if a.idx == self.player_idx:
                        self.say(f"Nice move! Up to P{self.position_of(a.idx)}.", "ovt", 3)
                        self.last_gain_t = self.t
                        self.player_overtook = True
                    elif b.idx == self.player_idx:
                        self.say("Lost a place. Keep pushing!", "lost", 5)
                        self.last_loss_t = self.t

        # 라디오: 갭, 대기
        self.gap_radio_t -= dt
        if self.gap_radio_t <= 0 and player.finished_at is None and self.racing(player):
            self.gap_radio_t = 20.0
            st = [r for r in self.standings()]
            p = st.index(player)
            if p > 0:
                ah = st[p - 1]
                g = (ah.pos - player.pos) / max(30.0, ah.speed or 60.0)
                self.say(f"Gap to P{p}: {g:.1f}s")
            elif len(st) > 1:
                g = (player.pos - st[1].pos) / max(30.0, player.speed or 60.0)
                self.say(f"You're leading by {g:.1f}s!")
        self.mood_radio_t -= dt
        if self.mood_radio_t <= 0:
            self.mood_radio_t = random.uniform(22.0, 40.0)
            if player.finished_at is None and self.racing(player) and self.state == Race.RACE and not self.radio:
                self.driver_radio(player)
        if self.idle > 6 and not self.idle_radio_done and player.finished_at is None:
            self.idle_radio_done = True
            self.say("Hello? Push now! Push!")
        if self.idle < 1:
            self.idle_radio_done = False

        # 끝
        ai_left = [r for r in self.runners if r.idx != self.player_idx and r.finished_at is None]
        done = not ai_left and player.finished_at is not None
        timeout = self.leader_finish is not None and self.clock - self.leader_finish > 30.0
        if done or timeout:
            self.finish()

    def finish(self):
        st = self.standings()
        pts = self.season["points"]
        for p, r in enumerate(st):
            pts[r.d["id"]] = pts.get(r.d["id"], 0) + (POINTS[p] if p < len(POINTS) else 0)
        player = self.runners[self.player_idx]
        pos = self.position_of(self.player_idx)
        cr = self.career
        cr["races"] += 1
        if pos == 1:
            cr["wins"] += 1
        if pos <= 3:
            cr["podiums"] += 1
        if cr["best"] is None or pos < cr["best"]:
            cr["best"] = pos
        laps_down = 0
        if player.finished_at is None:
            laps_down = int(max(0.0, self.total - player.pos) // self.lap_len) + 1

        # 경험치
        fl = self.fastest is not None and self.fastest[1] == self.player_idx
        laps_run = min(self.laps, max(0, int(player.pos // self.lap_len)))
        xp_mult = getattr(self, "xp_mult", 1.0)
        xp = 20 + (POINTS[pos - 1] * 3 if pos - 1 < len(POINTS) else 0) + (30 if pos == 1 else 0) \
            + (15 if fl else 0) + laps_run * 2
        xp = int(xp * xp_mult)
        cr["xp"] += xp
        levelups = 0
        while cr["level"] < LEVEL_MAX and cr["xp"] >= need_xp(cr["level"]):
            cr["xp"] -= need_xp(cr["level"])
            cr["level"] += 1
            cr["sp"] += 1
            levelups += 1
        if levelups:
            self.say(f"Level up! Lv {cr['level']}")

        # 시즌 끝
        champion = None
        offers = []
        if self.season["round"] == len(CIRCUITS) - 1:
            champion = max(pts.items(), key=lambda kv: kv[1])[0]
            self.season["champions"].append([self.season["season"], champion])
            table = self.champ_table()
            my_rank = [r.d["id"] for _, r in table].index(PLAYER_ID) + 1
            cr["history"].append([self.season["season"], my_rank, pts.get(PLAYER_ID, 0),
                                  TEAMS[cr["team"]][0]])
            cr["history"] = cr["history"][-20:]
            if champion == PLAYER_ID:
                cr["titles"] += 1
                self.say("WORLD CHAMPION!! Unbelievable!")
            offers = self.make_offers(my_rank)
            cr["offers"] = offers
            if offers:
                self.say(f"{len(offers)} team(s) want you. Check the menu!")

        self.last_result = {"pos": pos, "laps_down": laps_down, "podium": [r.idx for r in st[:3]],
                            "gained": POINTS[pos - 1] if pos - 1 < len(POINTS) else 0,
                            "fastest": self.fastest, "champion": champion, "xp": xp,
                            "levelups": levelups, "offers": offers}
        self.state = Race.RESULTS
        self.timer = 16.0 if champion else 13.0
        self.raining = False
        self.sc_t = 0.0
        self.sc_pos = None

    def make_offers(self, my_rank):
        cr = self.career
        rank = team_rank(cr)
        floor = max(0, my_rank - 2 - cr["level"] // 10)
        pool = [t for t in range(len(TEAMS)) if t != cr["team"] and rank[t] >= floor]
        random.shuffle(pool)
        return sorted(pool[:3], key=lambda t: rank[t])

    def champ_table(self):
        pts = self.season["points"]
        rows = [(pts.get(r.d["id"], 0), r) for r in self.runners]
        rows.sort(key=lambda x: -x[0])
        return rows


# ---------------------------------------------------------------------------
# Windows 도우미
# ---------------------------------------------------------------------------
IS_WIN = sys.platform.startswith("win")
if IS_WIN:
    import ctypes
    from ctypes import wintypes

    class LASTINPUTINFO(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]

    def set_dpi_aware():
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass

    def work_area():
        rect = wintypes.RECT()
        ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0)
        return rect.left, rect.top, rect.right, rect.bottom

    def last_input_tick():
        lii = LASTINPUTINFO()
        lii.cbSize = ctypes.sizeof(LASTINPUTINFO)
        ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))
        return lii.dwTime

    def cursor_pos():
        pt = wintypes.POINT()
        ctypes.windll.user32.GetCursorPos(ctypes.byref(pt))
        return pt.x, pt.y

    def key_down(vk):
        return bool(ctypes.windll.user32.GetAsyncKeyState(vk) & 0x8000)

    class MONITORINFO(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                    ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]

    SHELL_CLASSES = {"Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd", "MultitaskingViewFrame",
                     "XamlExplorerHostIslandWindow", "TaskSwitcherWnd", "ForegroundStaging",
                     "Windows.UI.Core.CoreWindow", "Shell_InputSwitchTopLevelWindow",
                     "TopLevelWindowForOverflowXamlIsland", "NotifyIconOverflowWindow", "#32768"}
    SHELL_PROCESSES = {"explorer.exe", "shellexperiencehost.exe", "startmenuexperiencehost.exe",
                       "searchhost.exe", "searchapp.exe", "searchui.exe", "lockapp.exe",
                       "textinputhost.exe", "applicationframehost.exe_shell"}
    _proc_cache = {}

    def process_name(pid):
        if pid in _proc_cache:
            return _proc_cache[pid]
        name = ""
        try:
            k32 = ctypes.windll.kernel32
            h = k32.OpenProcess(0x1000, False, pid)          # PROCESS_QUERY_LIMITED_INFORMATION
            if h:
                buf = ctypes.create_unicode_buffer(520)
                size = wintypes.DWORD(520)
                if k32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(size)):
                    name = os.path.basename(buf.value).lower()
                k32.CloseHandle(h)
        except Exception:
            pass
        if len(_proc_cache) > 200:
            _proc_cache.clear()
        _proc_cache[pid] = name
        return name

    def foreground_fullscreen():
        """지금 맨 앞 창이 모니터 전체를 덮는 전체 화면 앱인지 (게임, 영상 등)"""
        user32 = ctypes.windll.user32
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return False
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value == os.getpid():
            return False
        cls = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(hwnd, cls, 64)
        if cls.value in SHELL_CLASSES:
            return False
        if process_name(pid.value) in SHELL_PROCESSES:   # 시작 메뉴, 검색, Alt+Tab 화면 등
            return False
        # 최대화(□)한 창은 전체 화면이 아님 - 게임·영상·F11 같은 진짜 전체 화면만
        if user32.IsZoomed(hwnd):
            return False
        rect = wintypes.RECT()
        # 보이지 않는 테두리를 뺀 실제 창 크기
        if ctypes.windll.dwmapi.DwmGetWindowAttribute(hwnd, 9, ctypes.byref(rect), ctypes.sizeof(rect)) != 0:
            user32.GetWindowRect(hwnd, ctypes.byref(rect))
        mon = user32.MonitorFromWindow(hwnd, 2)
        mi = MONITORINFO()
        mi.cbSize = ctypes.sizeof(MONITORINFO)
        if not user32.GetMonitorInfoW(mon, ctypes.byref(mi)):
            return False
        m = mi.rcMonitor
        # 모니터와 (거의) 정확히 같은 크기일 때만 - 2px 오차 허용
        return (abs(rect.left - m.left) <= 2 and abs(rect.top - m.top) <= 2
                and abs(rect.right - m.right) <= 2 and abs(rect.bottom - m.bottom) <= 2)

    _WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    _SKIP_CLASSES = {"Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd"}

    def list_windows():
        """보이는 창들의 사각형 (위에 있는 창부터)"""
        user32 = ctypes.windll.user32
        dwm = ctypes.windll.dwmapi
        my_pid = os.getpid()
        out = []

        def cb(hwnd, _lp):
            try:
                if not user32.IsWindowVisible(hwnd) or user32.IsIconic(hwnd):
                    return True
                pid = wintypes.DWORD()
                user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                if pid.value == my_pid:
                    return True
                cloaked = ctypes.c_int(0)
                dwm.DwmGetWindowAttribute(hwnd, 14, ctypes.byref(cloaked), ctypes.sizeof(cloaked))
                if cloaked.value:
                    return True
                if user32.GetWindowTextLengthW(hwnd) == 0:
                    return True
                cls = ctypes.create_unicode_buffer(64)
                user32.GetClassNameW(hwnd, cls, 64)
                if cls.value in _SKIP_CLASSES:
                    return True
                rect = wintypes.RECT()
                if dwm.DwmGetWindowAttribute(hwnd, 9, ctypes.byref(rect), ctypes.sizeof(rect)) != 0:
                    user32.GetWindowRect(hwnd, ctypes.byref(rect))
                if rect.right - rect.left < 60 or rect.bottom - rect.top < 40:
                    return True
                out.append((rect.left, rect.top, rect.right, rect.bottom, bool(user32.IsZoomed(hwnd))))
            except Exception:
                pass
            return True

        proc = _WNDENUMPROC(cb)
        user32.EnumWindows(proc, 0)
        return out


def build_platforms(rects, left, top, W, ground, min_top):
    """창 윗변 중 다른 창에 가려지지 않은 구간 = 올라설 수 있는 발판"""
    segs = [(0.0, float(W), float(ground))]
    above = []
    for l, t, r, b, zoomed in rects:
        cl, ct, cr, cb = l - left, t - top, r - left, b - top
        if not zoomed and min_top < ct < ground - 30:
            parts = [(max(0.0, cl), min(float(W), cr))]
            for al, at, ar, ab in above:
                if at - 2 <= ct <= ab:
                    nxt = []
                    for a, z in parts:
                        if ar <= a or al >= z:
                            nxt.append((a, z))
                        else:
                            if al > a:
                                nxt.append((a, al))
                            if ar < z:
                                nxt.append((ar, z))
                    parts = nxt
            for a, z in parts:
                if z - a >= 30:
                    segs.append((a, z, float(ct)))
        above.append((cl, ct, cr, cb))
    return segs


def load_save():
    try:
        with open(SAVE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def write_save(data):
    try:
        with open(SAVE_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# 애정도 / 관계 / 기분 / 기념일 / 시즌 / 효과음 / 개러지
# ---------------------------------------------------------------------------
AFF_TIERS = [(0, "낯가림"), (20, "친구"), (50, "친한 친구"), (80, "베프")]


def aff_tier(v):
    k = 0
    for i, (lo, _n) in enumerate(AFF_TIERS):
        if v >= lo:
            k = i
    return k


def default_bond():
    return {"aff": {}, "rel": {}, "hunger": {}, "birthday": None,
            "installed": datetime.date.today().isoformat(), "sound": True, "celebrated": "",
            "dex": {}, "unlocks": []}


def rel_key(a, b):
    return "|".join(sorted((a, b)))


# 설날 / 추석 (양력, 한국천문연구원 음양력 기준)
SEOLLAL = {2026: (2, 17), 2027: (2, 7), 2028: (1, 27), 2029: (2, 13), 2030: (2, 3)}
CHUSEOK = {2026: (9, 25), 2027: (9, 15), 2028: (10, 3), 2029: (9, 22), 2030: (9, 12)}
FIXED_DAYS = {
    (1, 1): ("newyear", "새해"), (2, 14): ("valentine", "발렌타인데이"), (3, 14): ("white", "화이트데이"),
    (5, 5): ("kids", "어린이날"), (10, 31): ("halloween", "할로윈"), (11, 11): ("pepero", "빼빼로데이"),
    (12, 24): ("xmas", "크리스마스 이브"), (12, 25): ("xmas", "크리스마스"), (12, 31): ("yearend", "한 해 마지막 날"),
}
EVENT_LINES = {
    "newyear": ["새해 복 많이 받아!", "올해도 같이 달리자!", "새해 목표 세웠어?"],
    "seollal": ["새해 복 많이 받아!", "떡국 먹었어?", "세배하면 세뱃돈 줘?"],
    "chuseok": ["추석 잘 보내!", "송편 먹었어?", "보름달 보면서 소원 빌어"],
    "valentine": ["초콜릿 받았어?", "우리가 줄게 ♥"],
    "white": ["사탕 받았어?", "달달한 하루 보내~"],
    "kids": ["어린이날이다!", "오늘은 다 같이 노는 날!"],
    "halloween": ["트릭 오어 트릿!", "사탕 안 주면 장난칠 거야~"],
    "pepero": ["빼빼로 먹었어?", "하나만 나눠줘~"],
    "xmas": ["메리 크리스마스!", "산타 할아버지 오셨어?", "선물 받았어?"],
    "yearend": ["올해도 수고 많았어!", "내년에도 같이 달리자", "카운트다운 준비됐어?"],
    "birthday": ["생일 축하해!!", "오늘의 주인공!", "생일 선물로 우리 귀여움 줄게", "케이크 먹었어?"],
    "anniv": ["우리 만난 기념일이야!", "앞으로도 잘 부탁해!", "벌써 이렇게 됐네"],
}
HAT_COLORS = {"xmas": ("#e0242f", "#ffffff"), "birthday": (None, "#ffd400"), "newyear": ("#e8b923", "#ffffff"),
              "seollal": ("#e0242f", "#ffd400"), "halloween": ("#ff7a00", "#2a2c33"), "kids": (None, "#ffffff"),
              "anniv": ("#ff4fa0", "#ffffff"), "yearend": ("#e8b923", "#ffffff")}


def events_today(d, bond):
    out = []
    if (d.month, d.day) in FIXED_DAYS:
        out.append(FIXED_DAYS[(d.month, d.day)])
    for table, key, name in ((SEOLLAL, "seollal", "설날"), (CHUSEOK, "chuseok", "추석")):
        md = table.get(d.year)
        if md:
            center = datetime.date(d.year, *md)
            if abs((d - center).days) <= 1:
                out.append((key, name))
    bd = bond.get("birthday")
    if bd and bd == f"{d.month:02d}-{d.day:02d}":
        out.append(("birthday", "생일"))
    try:
        inst = datetime.date.fromisoformat(bond.get("installed", ""))
        days = (d - inst).days
        if days > 0 and (days % 100 == 0 or (d.month, d.day) == (inst.month, inst.day)):
            label = f"함께한 지 {days}일" if days % 100 == 0 else f"함께한 지 {d.year - inst.year}년"
            out.append(("anniv", label))
    except Exception:
        pass
    return out


def season_phase(d):
    """실제 F1 달력 느낌 (대략적인 시기)"""
    md = (d.month, d.day)
    if md >= (12, 10) or md < (2, 20):
        return "winter", "윈터 브레이크"
    if md < (3, 10):
        return "testing", "프리시즌 테스트"
    if md < (4, 1):
        return "opener", "시즌 개막"
    if (8, 1) <= md < (8, 25):
        return "summer", "서머 브레이크"
    if md >= (11, 15):
        return "finale", "시즌 막바지"
    return "season", "시즌 중"


PHASE_LINES = {
    "winter": ["윈터 브레이크라 심심해", "새 시즌 머신 궁금하다", "겨울엔 이불 밖은 위험해", "휴가 중~"],
    "testing": ["프리시즌 테스트 중!", "새 머신 감 좋다", "롱런 테스트 해야 해", "이번 시즌 기대돼"],
    "opener": ["드디어 개막이다!", "첫 레이스 떨린다", "시즌 시작! 다 같이 달리자"],
    "summer": ["서머 브레이크! 바다 가고 싶다", "여름휴가 중~", "더워서 녹겠다"],
    "finale": ["챔피언 결정전 다가온다!", "마지막까지 포인트 싸움이야", "시즌 막바지라 긴장돼"],
    "season": ["다음 레이스 준비해야지", "이번 주말 레이스 있나?"],
}


# ---------------------------------------------------------------------------
# 실제 F1 일정 (Jolpica 공개 API) - 받은 일정은 사용자 폴더에 저장해두고 인터넷이 없어도 씀
# ---------------------------------------------------------------------------
F1_URL = "https://api.jolpi.ca/ergast/f1/{}.json"
F1_CACHE = os.path.join(os.path.expanduser("~"), ".pixel_gp_f1.json")
F1_SESSIONS = [("FirstPractice", "FP1", 60, "practice"), ("SecondPractice", "FP2", 60, "practice"),
               ("ThirdPractice", "FP3", 60, "practice"), ("SprintQualifying", "스프린트 퀄리", 45, "quali"),
               ("Sprint", "스프린트", 60, "sprint"), ("Qualifying", "퀄리파잉", 60, "quali")]


def parse_f1(data):
    """API 응답 -> [[시작(UTC 초), 끝, 그랑프리, 세션 이름, 종류], ...] 시간순"""
    import calendar
    out = []
    try:
        races = data["MRData"]["RaceTable"]["Races"]
    except (KeyError, TypeError):
        return out
    for race in races:
        gp = str(race.get("raceName", "그랑프리")).replace(" Grand Prix", " GP")
        items = [(race.get(k), name, dur, kind) for k, name, dur, kind in F1_SESSIONS if isinstance(race.get(k), dict)]
        items.append((race, "레이스", 120, "race"))
        for sess, name, dur, kind in items:
            try:
                t = time.strptime(f"{sess['date']} {sess['time'][:8]}", "%Y-%m-%d %H:%M:%S")
            except (KeyError, ValueError, TypeError):
                continue
            ts = calendar.timegm(t)
            out.append([ts, ts + dur * 60, gp, name, kind])
    out.sort()
    return out


def f1_state(events, now):
    """지금 F1이 어떤 상황인지: live / soon / weekend / after / break / normal (일정이 없으면 None)"""
    if not events:
        return None
    for e in events:
        if e[0] <= now < e[1]:
            return {"kind": "live", "ev": e}
    nxt = next((e for e in events if e[0] > now), None)
    last_race = None
    for e in events:
        if e[4] == "race" and e[1] <= now:
            last_race = e
    next_race = next((e for e in events if e[4] == "race" and e[0] > now), None)
    days = None if next_race is None else (next_race[0] - now) / 86400.0
    if nxt is not None and nxt[0] - now <= 30 * 60:
        return {"kind": "soon", "ev": nxt, "days": days, "next_race": next_race}
    if last_race is not None and now - last_race[1] < 6 * 3600:
        return {"kind": "after", "ev": last_race, "days": days, "next_race": next_race}
    if next_race is not None and days <= 3.5:
        return {"kind": "weekend", "ev": next_race, "days": days, "next_race": next_race}
    if nxt is None or nxt[0] - now > 10 * 86400:
        return {"kind": "break", "ev": None, "days": days, "next_race": next_race}
    return {"kind": "normal", "ev": None, "days": days, "next_race": next_race}


F1_LIVE_LINES = {
    "practice": ["FP 보는 중~", "롱런 페이스 괜찮은데?", "타이어 테스트 하네", "셋업 찾는 중인가 봐"],
    "quali": ["퀄리 떨린다...", "폴 누가 가져갈까", "Q3 간다!", "랩 하나에 다 걸었다"],
    "sprint": ["스프린트다! 짧고 굵게", "첫 랩 조심!", "포인트 챙겨야 해"],
    "race": ["레이스 시작!", "피트 전략 어떻게 할까", "추월 나왔다!!", "세이프티카 나오면 안 돼...",
             "타이어 버틸까?", "마지막 랩까지 몰라!"],
}
F1_BREAK_LINES = ["레이스 없는 주말 너무 심심해...", "윈터 테스트라도 보고 싶다", "작년 레이스 다시보기 할까",
                  "타이어 블랭킷 덮고 낮잠이나...", "언제 달려 우리...", "하아... 심심해", "새 시즌 머신 궁금하다",
                  "온보드 영상만 계속 돌려보는 중"]


WINTER_SOLO = ["추워...", "손 시려", "개러지 히터 틀어줘", "눈이다!", "목도리 따뜻하다", "입김 나온다~",
               "눈 밟는 소리 좋다", "코 빨개졌어", "붕어빵 먹고 싶다"]
WINTER_OWNER = ["따뜻하게 입고 다녀!", "감기 조심해", "핫초코 한 잔 어때?", "밖에 눈 와?", "손 시리지 않아?"]


def winter_on(setting, d=None):
    d = d or datetime.date.today()
    if setting == "켜기":
        return True
    if setting == "끄기":
        return False
    return d.month in (12, 1, 2)


# 효과음: 프로그램이 직접 만든 짧은 소리 (WAV)
def synth_sounds(folder, volume=100):
    import struct
    import wave
    rate = 22050
    os.makedirs(folder, exist_ok=True)

    def write(name, samples):
        path = os.path.join(folder, name + ".wav")
        with wave.open(path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            g_ = volume / 100.0
            w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v * g_)) * 32767)) for v in samples))
        return path

    def tone(freqs, dur, amp=0.22, kind="sine", decay=6.0):
        out = []
        n = int(rate * dur)
        for i in range(n):
            t = i / rate
            f = freqs[0] + (freqs[-1] - freqs[0]) * (i / n)
            ph = 2 * math.pi * f * t
            v = math.sin(ph) if kind == "sine" else (1.0 if math.sin(ph) > 0 else -1.0) * 0.6 if kind == "square" \
                else ((t * f) % 1.0) * 2 - 1
            env = min(1.0, i / (rate * 0.005)) * math.exp(-decay * t)
            out.append(v * amp * env)
        return out

    def noise(dur, amp=0.2, decay=10.0, bursts=1):
        rnd = random.Random(7)
        out = []
        n = int(rate * dur)
        for i in range(n):
            t = i / rate
            b = 1.0 if bursts == 1 else (0.3 + 0.7 * (math.sin(t * bursts * math.pi / dur) ** 2))
            out.append((rnd.random() * 2 - 1) * amp * b * math.exp(-decay * t))
        return out

    def engine(segments, amp=0.16):
        """엔진 소리: (시작 Hz, 끝 Hz, 길이) 구간들. 톱니파 + 배음 + 약간의 잡음"""
        rnd = random.Random(3)
        out, ph = [], 0.0
        for f0, f1, dur in segments:
            n = int(rate * dur)
            for i in range(n):
                f = f0 + (f1 - f0) * (i / max(1, n))
                ph += f / rate
                v = ((ph % 1.0) * 2 - 1) * 0.6 + math.sin(2 * math.pi * ph * 2) * 0.3 + (rnd.random() * 2 - 1) * 0.1
                out.append(v * amp)
        k = int(rate * 0.03)
        for i in range(min(k, len(out))):            # 시작/끝 부드럽게
            out[i] *= i / k
            out[-1 - i] *= i / k
        return out

    def mix(*tracks):
        n = max(len(t) for t in tracks)
        return [sum(t[i] for t in tracks if i < len(t)) for i in range(n)]

    def delay(track, sec):
        return [0.0] * int(rate * sec) + track

    def applause(dur, amp=0.12):
        rnd = random.Random(11)
        out = []
        n = int(rate * dur)
        for i in range(n):
            t = i / n
            env = min(1.0, t * 8) * (1 - t) ** 0.6
            clap = 1.0 if rnd.random() < 0.02 else 0.35
            out.append((rnd.random() * 2 - 1) * amp * env * clap)
        return out

    jingle = (tone([523], 0.13, 0.17) + tone([659], 0.13, 0.17) + tone([784], 0.13, 0.17)
              + tone([1047], 0.22, 0.18, decay=3) + tone([784], 0.13, 0.15) + tone([1047], 0.5, 0.18, decay=2))

    paths = {
        "light": write("light", tone([880], 0.14, 0.18, "square", 8)),
        "light_rev": write("light_rev", mix(tone([880], 0.14, 0.15, "square", 8),
                                            engine([(90, 150, 0.25), (150, 210, 0.2), (210, 120, 0.4)], 0.12))),
        "launch": write("launch", mix(tone([1320], 0.25, 0.15, "square", 6),
                                      engine([(120, 260, 0.5), (260, 330, 0.6), (330, 300, 0.5)], 0.17))),
        "zoom": write("zoom", engine([(320, 420, 0.12), (420, 260, 0.22)], 0.09)),
        "checker": write("checker", mix(tone([988], 0.16, 0.16, "square", 6) + tone([1319], 0.32, 0.16, "square", 4),
                                        delay(applause(1.2, 0.07), 0.1))),
        "podium": write("podium", mix(jingle, applause(3.0, 0.11))),
        "go": write("go", tone([1320], 0.3, 0.2, "square", 5)),
        "pop": write("pop", tone([600, 1300], 0.08, 0.2, "sine", 20)),
        "thud": write("thud", [a + b for a, b in zip(tone([110, 60], 0.15, 0.3, "sine", 18), noise(0.15, 0.08, 25))]),
        "whoosh": write("whoosh", noise(0.28, 0.16, 4)),
        "crunch": write("crunch", noise(0.25, 0.2, 3, bursts=4)),
        "engine": write("engine", tone([110, 230], 0.4, 0.14, "saw", 3)),
        "fanfare": write("fanfare", tone([523], 0.12, 0.2) + tone([659], 0.12, 0.2) + tone([784], 0.28, 0.2, decay=4)),
        "flag": write("flag", tone([660], 0.12, 0.16, "square", 6) + tone([440], 0.16, 0.16, "square", 6)),
        "door": write("door", noise(0.2, 0.1, 6) + tone([140, 90], 0.08, 0.2, "sine", 20)),
        "overtake": write("overtake", [
            (((t * (150 + 260 * (t / 0.34)) + 0.004 * math.sin(2 * math.pi * 28 * t)) % 1.0) * 2 - 1)
            * 0.16 * min(1.0, t / 0.02) * (1.0 - t / 0.34) ** 0.6
            for t in (i / rate for i in range(int(rate * 0.34)))]),
    }
    return paths


GARAGE = [
    "...OOOOOOOOOOOOOOOOOOOOOOOOOO...",
    "..ORRRRRRRRRRRRRRRRRRRRRRRRRRO..",
    ".ORRRRRRRRRRRRRRRRRRRRRRRRRRRRO.",
    "OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO",
    "OWWWWWWWAAAAAAAAAAAAAAAAWWWWWWWO",
    "OWvvvWWWAAAAAAAAAAAAAAAAWWWvvvWO",
    "OWvvvWWWWWWWWWWWWWWWWWWWWWWvvvWO",
    "OWWWWWWOOOOOOOOOOOOOOOOOOWWWWWWO",
    "OWWWWWWODDDDDDDDDDDDDDDDOWWWWWWO",
    "OWWWWWWOddddddddddddddddOWWWWWWO",
    "OWWWWWWODDDDDDDDDDDDDDDDOWWWWWWO",
    "OWWWWWWOddddddddddddddddOWWWWWWO",
    "OWWWWWWODDDDDDDDDDDDDDDDOWWWWWWO",
    "OWWWWWWOddddddddddddddddOWWWWWWO",
    "OWWWWWWODDDDDDDDDDDDDDDDOWWWWWWO",
    "OWWWWWWOddddddddddddddddOWWWWWWO",
    "OWWWWWWODDDDDDDDDDDDDDDDOWWWWWWO",
    "OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO",
]
GARAGE_OPEN = GARAGE[:8] + [r[:8] + ("dddddddddddddddd" if k == 0 else "IIIIIIIIIIIIIIII") + r[24:]
                            for k, r in enumerate(GARAGE[8:17])] + GARAGE[17:]
GARAGE_PAL = {"O": "#15171d", "R": "#3a3d46", "W": "#9aa3b2", "A": "#ff7a00", "v": "#9fd3ff",
              "D": "#c8ccd4", "d": "#a3aab6", "I": "#0f1116"}
SNACKS = {
    "cookie": ("쿠키", [".OOOO.", "OccdcO", "OcccdO", "OdcccO", "OccdcO", ".OOOO."],
               {"c": "#d9a35b", "d": "#5a3418"}),
    "riceball": ("주먹밥", ["..OO..", ".OwwO.", "OwwwwO", "OwwwwO", "OKKKKO", ".OOOO."],
                 {"w": "#ffffff", "K": "#1f3d2a"}),
    "bar": ("에너지바", ["OOOOOOOO", "OyyyyyyO", "OyRRRRyO", "OOOOOOOO"],
            {"y": "#ffd400", "R": "#e0242f"}),
}


# ---------------------------------------------------------------------------
# 친구 리그: 결과 코드 (아직 미완성이라 메뉴에서 숨김. 다시 켜려면 True)
LEAGUE_ENABLED = False
# ---------------------------------------------------------------------------
def make_code(payload):
    import base64
    import hashlib
    import zlib
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    body = base64.urlsafe_b64encode(zlib.compress(raw, 9)).decode("ascii").rstrip("=")
    return f"PGP.{body}.{hashlib.sha256(raw).hexdigest()[:6]}"


def parse_codes(text):
    """붙여넣은 글에서 결과 코드를 전부 찾아서 (성공 목록, 실패 개수)"""
    import base64
    import hashlib
    import re
    import zlib
    ok, bad = [], 0
    for body, chk in re.findall(r"PGP\.([A-Za-z0-9_\-]+)\.([0-9a-f]{6})", text or ""):
        try:
            raw = zlib.decompress(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
            if hashlib.sha256(raw).hexdigest()[:6] != chk:
                bad += 1
                continue
            p = json.loads(raw.decode("utf-8"))
            if not (isinstance(p, dict) and p.get("v") == 1 and isinstance(p.get("u"), str)
                    and isinstance(p.get("s"), int) and isinstance(p.get("r"), int) and 1 <= p["r"] <= 10):
                bad += 1
                continue
            ok.append(p)
        except Exception:
            bad += 1
    return ok, bad


def round_order(entries):
    """한 라운드 결과 순위: 완주한 사람(빠른 순) -> 못 한 사람(많이 달린 순)"""
    fin = sorted([e for e in entries if e.get("ft") is not None], key=lambda e: e["ft"])
    dnf = sorted([e for e in entries if e.get("ft") is None], key=lambda e: -(e.get("lp") or 0))
    return fin + dnf


def version_tuple(v):
    import re
    return tuple(int(x) for x in re.findall(r"\d+", str(v))[:4]) or (0,)


def default_league():
    return {"name": "", "uid": "%08x" % random.getrandbits(32), "joined_season": 1,
            "mine": {}, "friends": {}, "titles": [], "last_code": ""}


ERROR_LOG = os.path.join(os.path.expanduser("~"), "pixel_gp_error.log")


def log_error(where):
    import traceback
    text = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {where}\n{traceback.format_exc()}\n"
    print(text, file=sys.stderr)
    try:
        with open(ERROR_LOG, "a", encoding="utf-8") as f:
            f.write(text)
    except Exception:
        pass


def is_night():
    if NIGHT_MODE == "auto":
        h = time.localtime().tm_hour
        return h >= 19 or h < 6
    return bool(NIGHT_MODE)


# ---------------------------------------------------------------------------
# 화면
# ---------------------------------------------------------------------------
class App:
    def __init__(self):
        if IS_WIN:
            set_dpi_aware()
        self.root = tk.Tk()
        self.root.title("PIXEL GP")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.configure(bg=TRANSPARENT_KEY)
        self.root.report_callback_exception = lambda *a: self.show_error("menu/click", a[1] if len(a) > 1 else None)
        try:
            self.root.attributes("-transparentcolor", TRANSPARENT_KEY)
        except tk.TclError:
            pass

        self.ui = max(1.0, self.root.winfo_fpixels("1i") / 96.0)
        _save0 = load_save()
        self.settings = fix_settings(_save0.get("settings") if isinstance(_save0, dict) else None)
        self.apply_settings_globals()
        self.scale = max(2, int(round(self.settings["scale"] * self.ui)))
        if IS_WIN:
            left, top, right, bottom = work_area()
        else:
            left, top = 0, 0
            right, bottom = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.left, self.top = left, top
        self.W = right - left
        self.H = bottom - top                      # 화면 전체(작업 표시줄 제외)를 씀
        self.root.geometry(f"{self.W}x{self.H}+{left}+{top}")
        self.c = tk.Canvas(self.root, width=self.W, height=self.H, bg=TRANSPARENT_KEY,
                           highlightthickness=0, bd=0)
        self.c.pack(fill="both", expand=True)

        u = self.ui
        self.f_code = ("Consolas", max(7, int(7 * u)), "bold")
        self.f_hud = ("Malgun Gothic", max(8, int(8 * u)))
        self.f_hud_b = ("Malgun Gothic", max(8, int(9 * u)), "bold")
        self.f_radio = ("Malgun Gothic", max(10, int(11 * u)), "bold")
        self.f_chat = ("Malgun Gothic", max(8, int(8 * u)), "bold")

        save = load_save()
        if not isinstance(save, dict):
            save = {}
        try:
            self.career = fix_career(save.get("career") or {}, save.get("player"))
        except Exception:
            log_error("save file broken - starting fresh career")
            try:
                os.replace(SAVE_PATH, SAVE_PATH + ".broken")
            except Exception:
                pass
            save = {}
            self.career = fix_career({})
        season = save.get("season_data")
        if not isinstance(season, dict):
            season = {}
        for k, d in (("season", 1), ("round", 0), ("points", {}), ("champions", []), ("wins", 0)):
            if k in season and not _same_type(season[k], d):
                season[k] = d
        season["round"] = int(min(len(CIRCUITS) - 1, max(0, season.get("round", 0))))
        season["season"] = int(max(1, season.get("season", 1)))
        if "wins" in season and not save.get("career"):
            self.career["wins"] = season.get("wins", 0)
        self.drivers = make_lineup(self.career)
        self.bond = self.career["bond"]
        lg = save.get("league")
        base_lg = default_league()
        if not isinstance(lg, dict):
            lg = base_lg
        for k, v in base_lg.items():
            if not _same_type(lg.get(k), v):
                lg[k] = v
        self.league = lg
        self.league_view_t = 0.0
        self.league_msg = ""
        self.events = events_today(datetime.date.today(), self.bond)
        self.phase = season_phase(datetime.date.today())
        self.sfx = {}
        if IS_WIN:
            try:
                import tempfile
                self.sfx = synth_sounds(os.path.join(tempfile.gettempdir(), "pixel_gp_sfx"),
                                        self.settings["volume"])
            except Exception:
                self.sfx = {}
        self.race = Race(self.drivers, self.W / u, self.career["team"], season, self.career)
        self.career_view_t = 0.0
        self.bond_view_t = 0.0
        self.race.rain_enabled = bool(save.get("rain", RAIN_ENABLED))
        self.hud_visible = bool(save.get("hud", True))
        self.racing_on = save.get("racing") is True
        self.night = is_night()

        self.build_images()
        self.ground_y = self.H - int(8 * u)
        self.start_x = int(70 * u)
        self.build_scene()

        self.fx = {}            # 떨어지는 연출 {idx: [dx, dy, vy]}
        self.wave_t = {}
        self.drag = None
        self.particles = []     # [item, x, y, vx, vy, life, gravity]
        self.podium_items = []
        self.radio_cur = None
        self.radio_t = 0.0
        self.frame_no = 0
        self.platforms = [(0.0, float(self.W), float(self.ground_y))]
        self.plat_t = 0.0
        self.free = {}
        self.duos = []
        self.groups = []
        self.dizzy = {}
        self.mood = {}
        self.snacks = []
        self.last_key_t = -99.0
        self.last_mouse_t = -99.0
        self.type_streak = 0.0
        self.sip_wait = random.uniform(70, 140)
        self.cake = None
        self.cake_check_t = 20.0
        self.f1_events = []
        try:
            with open(F1_CACHE, encoding="utf-8") as fp:
                cached = json.load(fp)
            if isinstance(cached, dict) and isinstance(cached.get("events"), list):
                self.f1_events = [e for e in cached["events"] if isinstance(e, list) and len(e) == 5]
        except (OSError, ValueError):
            pass
        self.f1_fetch_t = 5.0
        self.f1_new = None
        self.f1_st = None
        self.f1_said = set()
        self.f1_gather_t = 0.0
        self.focus_talk_t = random.uniform(40, 80)
        self.feed_mode = False
        self.feed_prev_btn = True
        self.feed_cd = 0.0
        self.feed_idle = 0.0
        self.cur = None
        self.door_t = 0.0
        self.clean_mode = False
        self.clean_t = 0.0
        self.visitor = None
        self.rainbow = None
        self.meteors = []
        self.meteors_t = 0.0
        self.invite_until = -1.0
        self.event_race = False
        self.dex_view_t = 0.0
        self.owner_t = random.uniform(20, 40)
        self.solo_t = random.uniform(5, 12)
        self.hidden_manual = False
        self.hidden_auto = False
        self.is_hidden = False
        self.start_t = 0.0
        self.init_free(spread=True)
        self.apply_mode()

        self.last_tick = last_input_tick() if IS_WIN else None
        self.last_cursor = cursor_pos() if IS_WIN else None
        if not IS_WIN:
            self.root.bind_all("<Key>", lambda e: self.race.add_input(keys=1))
            self._mx = None
            self.root.bind_all("<Motion>", self._motion_fallback)

        self.prev_state = self.race.state
        self.prev = time.perf_counter()
        self.loop()
        self.root.after(1000, self.watchdog)

    # ---------------- 이미지 ----------------
    def grid_to_image(self, grid, pal, s, img=None):
        h, w = len(grid), len(grid[0])
        if img is None:
            img = tk.PhotoImage(width=w * s, height=h * s)
        else:
            img.blank()      # 같은 그림 객체를 지우고 그 위에 다시 칠함 (새로 만들거나 삭제하지 않음)
        for y, row in enumerate(grid):
            x = 0
            while x < w:
                ch = row[x]
                if ch == "." or ch not in pal:
                    x += 1
                    continue
                x2 = x
                while x2 + 1 < w and row[x2 + 1] == ch:
                    x2 += 1
                img.put(pal[ch], to=(x * s, y * s, (x2 + 1) * s, (y + 1) * s))
                x = x2 + 1
        return img

    def driver_images(self, d, reuse=None):
        s = self.scale
        if not hasattr(self, "_pose_cache"):
            self._pose_cache = {}
            self._crew = build_crew_poses()
        key = (d.get("pattern", "stripes"), d.get("suit_pattern", "basic"))
        if key not in self._pose_cache:
            poses = build_poses(light=False, pattern=key[0], suit_pattern=key[1])
            mirrored = {k + "_L": [[row[::-1] for row in g] for g in fr] for k, fr in poses.items()}
            self._pose_cache[key] = dict(poses, **mirrored)
        pal = palette_for(d)
        cpal = dict(pal)
        cpal["S"], cpal["s"] = d["suit"], d["suit2"]
        if reuse is not None:
            spr, crew = reuse
            for k, fr in self._pose_cache[key].items():
                for n, g in enumerate(fr):
                    self.grid_to_image(g, pal, s, spr[k][n])
            for k, fr in self._crew.items():
                for n, g in enumerate(fr):
                    self.grid_to_image(g, cpal, s, crew[k][n])
            return spr, crew
        spr = {k: [self.grid_to_image(g, pal, s) for g in fr] for k, fr in self._pose_cache[key].items()}
        crew = {k: [self.grid_to_image(g, cpal, s) for g in fr] for k, fr in self._crew.items()}
        return spr, crew

    NO_HAT_POSES = ("lie", "pushup", "tumble", "dangle")

    def head_anchor(self, d, pose, fr):
        """그 프레임 그림에서 헬멧 맨 윗줄 가운데 (스프라이트 가운데 기준 x, 위에서부터 y). 누운 포즈는 None"""
        base = pose[:-2] if pose.endswith("_L") else pose
        if base in self.NO_HAT_POSES:
            return None
        key = (d.get("pattern", "stripes"), d.get("suit_pattern", "basic"))
        cache = self.__dict__.setdefault("_hat_cache", {})
        ck = (key, pose, fr)
        if ck in cache:
            return cache[ck]
        frames = getattr(self, "_pose_cache", {}).get(key, {}).get(pose)
        res = None
        if frames:
            g = frames[fr % len(frames)]
            for ty, row in enumerate(g):
                xs = [x for x, ch in enumerate(row) if ch in ("H", "h")]
                if xs:
                    res = ((min(xs) + max(xs) + 1) / 2 - CW / 2, ty - 1)    # 테두리 줄 위에 얹음
                    break
        cache[ck] = res
        return res

    def car_images(self, d, reuse=None):
        s = self.scale
        pal = dict(FIXED)
        car, car2 = d.get("car", d["suit"]), d.get("car2", d["suit2"])
        pal.update({"S": car, "W": car2, "s": car2, "H": d["helmet"], "h": d["helmet2"], "K": "#18191d"})
        out = reuse if reuse is not None else {}
        for k, name in enumerate(CAR_DIRS):
            g_ = [list(r) for r in rotate_grid(CAR_TOP, k)]
            out[name] = self.grid_to_image(g_, pal, s, out.get(name) if reuse is not None else None)
        return out

    def sc_images(self):
        """세이프티카 2프레임 (경광등 주황/초록 번갈아)"""
        out = []
        for f in range(2):
            pal = {"O": "#15171d", "B": "#e8eaee", "G": "#2a3550", "Y": "#fff6c0", "S": "#ff8a1f",
                   "T": "#ff3b3b", "K": "#18191d",
                   "L": "#ffb020" if f == 0 else "#5a4a20", "M": "#2fd35a" if f == 1 else "#1f4a2a"}
            frame = {}
            for k, name in enumerate(CAR_DIRS):
                frame[name] = self.grid_to_image([list(r) for r in rotate_grid(SC_TOP, k)], pal, self.scale)
            out.append(frame)
        return out

    def build_images(self):
        s = self.scale
        # 예전 이미지는 바로 지우지 않고 잠깐 보관 (화면에 아직 쓰이는 중일 수 있어서)
        self._old_images = (getattr(self, "sprites", None), getattr(self, "crew_sprites", None))
        self.sprites = []
        self.crew_sprites = []
        self.car_sprites = []
        for d in self.drivers:
            spr, crew = self.driver_images(d)
            self.sprites.append(spr)
            self.crew_sprites.append(crew)
            self.car_sprites.append(self.car_images(d))
        self.sc_car = self.sc_images()
        small = max(2, s - 1)
        self.tire_imgs = {}
        for k, (col, *_r) in TYRES.items():
            p = dict(FIXED)
            p["c"] = col
            self.tire_imgs[k] = self.grid_to_image([list(r) for r in TIRE_ICON], p, small)
        self.flag_img = self.grid_to_image([list(r) for r in FLAG_ICON], FIXED, small)
        self.big_flags = {}
        for key, col in (("yellow", "#ffd400"), ("red", "#e0242f")):
            p = dict(FIXED)
            p.update({"X": col, "P": "#c8ccd4"})
            self.big_flags[key] = [self.grid_to_image([list(r) for r in fr], p, s) for fr in BIG_FLAG]
        gs = s * 2
        gp = dict(GARAGE_PAL)
        self.garage_imgs = [self.grid_to_image([list(r) for r in GARAGE], gp, gs),
                            self.grid_to_image([list(r) for r in GARAGE_OPEN], gp, gs)]
        self.garage_size = (len(GARAGE[0]) * gs, len(GARAGE) * gs)
        dp = dict(FIXED)
        dp.update(DESK_PAL)
        self.desk_imgs = [self.grid_to_image([list(r) for r in rows], dp, s) for rows in DESK_ROWS]
        cp = dict(FIXED)
        cp.update(CHAIR_PAL)
        self.chair_img = self.grid_to_image([list(r) for r in CHAIR_ROWS], cp, s)

        def pimg(rows, pal_):
            p_ = dict(FIXED)
            p_.update(pal_)
            w_ = max(len(r) for r in rows)
            return self.grid_to_image([list(r.ljust(w_, ".")) for r in rows], p_, s)
        self.mug_img = pimg(MUG_ROWS, MUG_PAL)
        tvp = dict(FIXED)
        tvp.update(TV_PAL)
        self.tv_imgs = [self.grid_to_image([list(r) for r in rows], tvp, s * 2) for rows in TV_ROWS]   # 크게
        self.cake_imgs = [pimg(rows, CAKE_PAL) for rows in CAKE_ROWS]
        self.snack_imgs = {}
        for k, (_n, rows, pal) in SNACKS.items():
            p = dict(FIXED)
            p.update(pal)
            w = max(len(r) for r in rows)
            self.snack_imgs[k] = self.grid_to_image([list(r.ljust(w, ".")) for r in rows], p, s)
        def grid(rows):
            w = max(len(r) for r in rows)
            return [list(r.ljust(w, ".")) for r in rows]

        def with_mirror(frames_by_name, pal, sc):
            out = {}
            for name, frames in frames_by_name.items():
                gs_ = [grid(f) for f in frames]
                out[name] = [self.grid_to_image(g, pal, sc) for g in gs_]
                out[name + "_L"] = [self.grid_to_image([row[::-1] for row in g], pal, sc) for g in gs_]
            return out

        self.cat_imgs = with_mirror(CAT, CAT_PAL, s)
        self.fan_imgs = {}
        for col in FAN_COLORS:
            fp = {"O": "#15171d", "H": "#5a3418", "F": "#e3b98f", "S": col, "P": "#2a3446", "B": "#15171d"}
            m_ = with_mirror({"f": FAN}, fp, s)
            self.fan_imgs[col], self.fan_imgs[col + "_L"] = m_["f"], m_["f_L"]
        self.crate_img = self.grid_to_image(grid(CRATE), CRATE_PAL, s)
        self.crate_h = len(CRATE) * s
        gold = {"helmet": "#ffc83d", "helmet2": "#fff3b0", "suit": "#e8b923", "suit2": "#fff3b0",
                "pattern": "stripes", "suit_pattern": "basic"}
        gspr, _gc = self.driver_images(gold)
        self.golden_imgs = {"run": gspr["run"], "run_L": gspr["run_L"]}
        rpal = palette_for({"helmet": "#1f2f5c", "helmet2": "#1f2f5c", "suit": "#5b6472", "suit2": "#c8ccd4"})
        rpal["C"] = "#1f2f5c"          # 기자 모자
        self.reporter_imgs = {}
        for name in ("run", "stand"):
            frames = self._crew[name]
            self.reporter_imgs[name] = [self.grid_to_image(g, rpal, s) for g in frames]
            self.reporter_imgs[name + "_L"] = [self.grid_to_image([row[::-1] for row in g], rpal, s) for g in frames]
        hp = dict(FIXED)
        hp.update({"H": "#ff4f8b", "w": "#ffffff"})
        self.heart_img = self.grid_to_image([list(r) for r in HEART], hp, small)
        w = max(len(r) for r in SC_CAR)
        car = [list(r.ljust(w, ".")) for r in SC_CAR]
        p2 = dict(FIXED)
        p2["L"] = "#ffb020"
        self.sc_imgs = [self.grid_to_image(car, FIXED, s), self.grid_to_image(car, p2, s)]
        self.sw = CW * s
        self.sh = CH * s

    # ---------------- 장면 ----------------
    def build_scene(self):
        c, u = self.c, self.ui
        hidden = "hidden"
        self.rain_items = [c.create_line(0, 0, 0, 0, fill="#7d9cc4", width=max(1, int(u)), state=hidden)
                           for _ in range(60)]
        self.rain_pos = [[random.uniform(0, self.W), random.uniform(0, self.H)] for _ in range(60)]
        # 화면 테두리를 도는 서킷
        cw = len(CAR_TOP[0]) * self.scale                               # 차 폭
        self.car_w = cw
        self.trackp = TrackPath(self.W, self.ground_y, int(6 * u), int(3 * cw), self.W * 0.5)
        self.lane_px = lambda lane_y: cw * (0.65 + lane_y / 12.0 * 1.1)   # 레인 -> 안쪽으로 밀린 거리
        self.fast_lat = cw * 2.7                                         # 피트 레인 (달리는 줄)
        self.pit_lat = cw * 3.8                                          # 피트 박스 줄
        self.box_len = cw * 2.6                                          # 박스 하나 길이
        self.race.pit_frac = float(self.settings.get("pit_spot", 0.93))
        self.race.pit_gap = self.box_len / self.trackp.L
        self.race.pit_merge = max(0.02, cw * 4 / self.trackp.L)
        self.track_items = []
        lw = max(2, int(2 * u))
        q = max(3, int(3 * u))
        for i in range(12):                                            # 체크무늬 출발선
            for j in range(2):
                x, y, _d = self.trackp.point(j * q, i * q)
                if i * q > cw * 2.4:
                    break
                col = "#f2f2f2" if (i + j) % 2 == 0 else "#15171d"
                self.track_items.append(c.create_rectangle(x, y, x + q, y + q, fill=col, outline=""))
        # 피트 레인 + PIT 표지판 (끌어서 옮길 수 있음)
        self.pit_lane = c.create_line(0, 0, 0, 0, 0, 0, fill="#ffb020", width=max(1, int(u)), dash=(4, 3))
        # 팀별 피트 박스 (팀 색 테두리 + 팀 코드)
        self.pit_boxes = [c.create_rectangle(0, 0, 0, 0, fill="", outline="#ffb020", width=max(1, int(u)))
                          for _ in range(Race.N_BOXES)]
        self.pit_box_txt = [c.create_text(0, 0, text="", fill="#8a93a3", font=self.f_code)
                            for _ in range(Race.N_BOXES)]
        self.pit_box = self.pit_boxes[0]
        self.pit_bg = c.create_rectangle(0, 0, 0, 0, fill="#ffb020", outline="#15171d")
        self.pit_txt = c.create_text(0, 0, text="PIT", fill="#15171d", font=("Consolas", max(8, int(8 * u)), "bold"))
        self.track_items += [self.pit_lane, self.pit_bg, self.pit_txt] + self.pit_boxes + self.pit_box_txt
        for it in (self.pit_bg, self.pit_txt):
            c.tag_bind(it, "<ButtonPress-1>", self.start_pit_drag)
            c.tag_bind(it, "<B1-Motion>", self.move_pit_drag)
            c.tag_bind(it, "<ButtonRelease-1>", self.end_pit_drag)
            c.tag_bind(it, "<Button-3>", lambda e: self.open_menu(e, None))
        self.pit_drag = None
        self.place_pit()
        self.start_x = int(self.trackp.point(0)[0])

        self.sc_item = c.create_image(-200, 0, image=self.sc_car[0]["left"], anchor="center", state=hidden)
        self.sc_label = c.create_text(-200, 0, text="SAFETY CAR", fill="#ffb020", font=self.f_hud_b, state=hidden)
        # 개러지 (오른쪽 아래 구석)
        gw, gh = self.garage_size
        self.garage_x = self.W - gw / 2 - int(16 * u)
        self.garage_roof = (self.garage_x - gw / 2 + 2 * u, self.garage_x + gw / 2 - 2 * u, float(self.ground_y - gh))
        self.garage_item = c.create_image(self.garage_x, self.ground_y, image=self.garage_imgs[0], anchor="s")
        self.garage_sign = c.create_text(self.garage_x, self.ground_y - gh + 5 * 2 * self.scale, text="PIT GARAGE",
                                         fill="#15171d", font=("Consolas", max(7, int(7 * u)), "bold"))
        for it in (self.garage_item, self.garage_sign):
            c.tag_bind(it, "<Button-1>", lambda e: self.call_everyone_out())
            c.tag_bind(it, "<Button-3>", lambda e: self.open_menu(e, None))
        self.moon = c.create_oval(0, 0, 0, 0, fill="#fff3b0", outline="#e8d27a", state=hidden)
        # 겨울: 눈송이 / 창 위에 쌓인 눈
        self.desk_item = c.create_image(-200, 0, image=self.desk_imgs[0], anchor="sw", state=hidden)
        self.chair_item = c.create_image(-200, 0, image=self.chair_img, anchor="s", state=hidden)
        self.mug_item = c.create_image(-200, 0, image=self.mug_img, anchor="sw", state=hidden)
        self.tv_item = c.create_image(-200, 0, image=self.tv_imgs[0], anchor="s", state=hidden)
        self.cake_item = c.create_image(-200, 0, image=self.cake_imgs[0], anchor="s", state=hidden)
        k0 = next(iter(SNACKS))
        self.feed_icon = c.create_image(-100, -100, image=self.snack_imgs[k0], anchor="s", state=hidden)
        self.feed_txt = c.create_text(-100, -100, text="클릭 = 간식 · Esc 끄기", anchor="n", fill="#ffe27a",
                                      font=self.f_code, state=hidden)
        self.snow_items = [c.create_rectangle(0, 0, 0, 0, fill="#ffffff", outline="", state=hidden) for _ in range(70)]
        self.snow_pos = [[random.uniform(0, self.W), random.uniform(0, self.H), random.uniform(25, 60),
                          random.uniform(0, 6.28)] for _ in range(70)]
        self.snow_caps = [c.create_line(0, 0, 0, 0, fill="#f4f8ff", width=max(3, int(3 * u)),
                                        capstyle="round", state=hidden) for _ in range(16)]
        self.snowmen = []
        # 출발 신호등 (5개) - 출발선 안쪽 위에
        sx0, sy0, _d = self.trackp.point(0, cw * 2.4)
        lr = int(6 * u)
        gap = int(16 * u)
        gx = sx0 - (4 * gap + 2 * lr) / 2
        gy = sy0 - int(70 * u)
        self.gantry = [c.create_rectangle(gx - 4 * u, gy - lr - 4 * u, gx + 4 * gap + 2 * lr + 4 * u,
                                          gy + lr + 4 * u, fill="#1b1d24", outline="#5b6472", state=hidden),
                       c.create_line(gx - 4 * u, gy, gx - 4 * u, sy0, fill="#5b6472",
                                     width=max(2, int(2 * u)), state=hidden)]
        self.lights_items = []
        for k in range(5):
            cx = gx + lr + k * gap
            self.lights_items.append(c.create_oval(cx - lr, gy - lr, cx + lr, gy + lr, fill="#3a1416",
                                                   outline="#000000", state=hidden))
        self.big_flag_item = c.create_image(gx + 4 * gap + int(40 * u), sy0 - int(20 * u),
                                            image=self.big_flags["yellow"][0], anchor="sw", state=hidden)
        self.R = []
        for r in self.race.runners:
            i = r.idx
            it = {
                "car": c.create_image(0, 0, image=self.car_sprites[i]["left"], anchor="center", state=hidden),
                "crew": [c.create_image(0, 0, image=self.crew_sprites[i]["stand"][0], anchor="s",
                                        state=hidden) for _ in range(4)],
                "wind": [c.create_line(0, 0, 0, 0, fill="#dfe6f0", width=max(1, int(u)), state=hidden)
                         for _ in range(3)],
                "beam": [c.create_line(0, 0, 0, 0, fill="#fff3a0", width=max(1, int(u)), state=hidden)
                         for _ in range(2)],
                "img": c.create_image(0, 0, image=self.sprites[i]["stand"][0], anchor="s"),
                "tire": c.create_image(0, 0, image=self.tire_imgs[r.compound], anchor="s"),
                "label": c.create_text(0, 0, text=r.d["code"], font=self.f_code, fill="#e9ecf2", anchor="s"),
                "flag": c.create_image(0, 0, image=self.flag_img, anchor="s", state=hidden),
                "chat_bg": c.create_rectangle(0, 0, 0, 0, fill="#ffffff", outline="#15171d",
                                              width=max(1, int(1.5 * u)), state=hidden),
                "ptr": c.create_line(0, 0, 0, 0, fill="#15171d", width=max(1, int(u)), state=hidden),
                "stars": [c.create_rectangle(0, 0, 0, 0, fill="#ffe27a", outline="#c47a00", state=hidden)
                          for _ in range(3)],
                "hat": c.create_polygon(0, 0, 0, 0, 0, 0, fill="#e0242f", outline="#15171d", state=hidden),
                "scarf": c.create_rectangle(0, 0, 0, 0, fill="#e0242f", outline="#15171d", state=hidden),
                "tail": c.create_rectangle(0, 0, 0, 0, fill="#e0242f", outline="#15171d", state=hidden),
                "pom": c.create_oval(0, 0, 0, 0, fill="#ffffff", outline="", state=hidden),
                "chat": c.create_text(0, 0, text="", font=self.f_chat, fill="#15171d", anchor="s",
                                      state=hidden),
            }
            for key in ("img", "label", "tire"):
                c.tag_bind(it[key], "<ButtonPress-1>", lambda e, i=i: self.on_press(e, i))
                c.tag_bind(it[key], "<Button-3>", lambda e, i=i: self.open_menu(e, i))
            self.R.append(it)
        c.bind("<B1-Motion>", self.on_drag)
        c.bind("<ButtonRelease-1>", self.on_release)
        self.you_tag = c.create_text(0, 0, text="▼ YOU", font=self.f_code, fill="#ffd84a", anchor="s")
        self.radio_bg = c.create_rectangle(0, 0, 0, 0, fill="#0f1116", outline="#ffd84a",
                                           width=max(2, int(2 * u)), state=hidden)
        self.radio_txt = c.create_text(0, 0, text="", font=self.f_radio, fill="#ffffff", anchor="s",
                                       state=hidden)
        self.hud_w = int(250 * u)
        self.hud_x = self.W - self.hud_w - int(12 * u)
        self.hud_y = int(4 * u)   # 실제 위치는 draw_hud에서 띠 위로 계산
        self.hud_bg = c.create_rectangle(0, 0, 1, 1, fill="#14161c", outline="#3a3d46")
        c.tag_bind(self.hud_bg, "<Button-3>", lambda e: self.open_menu(e, None))
        self.hud_text = []

    def build_menu(self, clicked=None):
        """오른쪽 클릭 메뉴: 자주 하는 '행동'만. 켜기/끄기 설정은 설정 창으로"""
        cr = self.career
        m = tk.Menu(self.root, tearoff=0)
        self.menu = m
        who = clicked if clicked is not None else self.race.player_idx
        d = self.drivers[who]
        me = "  (나)" if who == self.race.player_idx else ""
        m.add_command(label=f"{d['code']}  {d['name']} · {d['team']}{me}", state="disabled")
        m.add_separator()
        if self.race.t < self.invite_until and not self.racing_on:
            left = int(self.invite_until - self.race.t)
            m.add_command(label=f"★ 이벤트 레이스 참가! (XP 2배, {left}초 남음)", command=self.join_event_race)

        # 모드
        self.racing_var = tk.BooleanVar(value=self.racing_on)
        m.add_checkbutton(label="레이싱 모드", variable=self.racing_var, command=self.toggle_racing)
        self.focus_var = tk.BooleanVar(value=bool(self.settings.get("focus")))
        m.add_checkbutton(label="집중 모드 (책상에서 같이 컴퓨터)", variable=self.focus_var, command=self.toggle_focus,
                          state="disabled" if self.racing_on else "normal")

        sn = tk.Menu(m, tearoff=0)
        sn.add_command(label="간식 주기 모드 끄기" if self.feed_mode else "간식 주기 모드 켜기 (클릭한 곳에 떨어짐)",
                       command=self.toggle_feed)
        sn.add_separator()
        for k, (name, _rows, _p) in SNACKS.items():
            sn.add_command(label=f"{name} (커서 위치에)", command=lambda k=k: self.drop_snack(k))
        sn.add_separator()
        sn.add_command(label="간식 왕창 (5개)", command=lambda: [self.drop_snack() for _ in range(5)])
        m.add_cascade(label="간식", menu=sn, state="disabled" if self.racing_on else "normal")

        gm = tk.Menu(m, tearoff=0)
        if self.settings["garage"]:
            gm.add_command(label="모두 개러지로 들여보내기 (화면 정리)", command=self.send_everyone_home)
            gm.add_command(label="개러지에서 모두 나오기", command=self.call_everyone_out)
            gm.add_separator()
            gm.add_command(label="개러지 숨기기", command=lambda: self.set_garage(False))
        else:
            gm.add_command(label="개러지 꺼내기", command=lambda: self.set_garage(True))
        m.add_cascade(label="개러지", menu=gm)
        m.add_separator()

        # 커리어
        cm = tk.Menu(m, tearoff=0)
        cm.add_command(label="커리어 보기", command=self.show_career)
        cm.add_command(label=f"능력치 올리기... (포인트 {cr['sp']})", command=self.open_stats)
        if cr["offers"]:
            om = tk.Menu(cm, tearoff=0)
            rank = team_rank(cr)
            for t in cr["offers"]:
                om.add_command(label=f"{TEAMS[t][0]}  (머신 {rank[t] + 1}위)  이적하기",
                               command=lambda t=t: self.transfer(t))
            om.add_separator()
            om.add_command(label="전부 거절하고 잔류", command=self.decline_offers)
            cm.add_cascade(label=f"이적 오퍼 ({len(cr['offers'])}) !", menu=om)
        if cr["races"] == 0:
            tm = tk.Menu(cm, tearoff=0)
            rank = team_rank(cr)
            for t in range(len(TEAMS)):
                tm.add_command(label=f"{TEAMS[t][0]}  (머신 {rank[t] + 1}위)",
                               command=lambda t=t: self.transfer(t, free=True))
            cm.add_cascade(label="데뷔 팀 고르기 (첫 레이스 전까지만)", menu=tm)
        extra = []
        if cr["offers"]:
            extra.append("오퍼!")
        if cr["sp"]:
            extra.append(f"포인트 {cr['sp']}")
        m.add_cascade(label="커리어" + (f"  ({', '.join(extra)})" if extra else ""), menu=cm)

        # 꾸미기
        km = tk.Menu(m, tearoff=0)
        if clicked is not None and clicked != self.race.player_idx:
            km.add_cascade(label=f"이 드라이버 ({self.drivers[clicked]['code']})", menu=self.custom_menu(km, clicked))
        km.add_cascade(label="내 드라이버", menu=self.custom_menu(km, self.race.player_idx))
        allm = tk.Menu(km, tearoff=0)
        for i, dd in enumerate(self.drivers):
            mine = "  (나)" if i == self.race.player_idx else ""
            allm.add_cascade(label=f"{dd['code']}  {dd['name']}  · {dd['team']}{mine}", menu=self.custom_menu(allm, i))
        km.add_cascade(label="모든 드라이버", menu=allm)
        m.add_cascade(label="꾸미기", menu=km)

        # 보기
        vm = tk.Menu(m, tearoff=0)
        vm.add_command(label="애정도 · 관계 · 기분", command=self.show_bond)
        vm.add_command(label="이벤트 도감", command=self.show_dex)
        vm.add_command(label="순위판 보이기/숨기기", command=self.toggle_hud)
        m.add_cascade(label="보기", menu=vm)

        # 레이스 (레이싱 모드일 때만)
        if self.racing_on:
            rm = tk.Menu(m, tearoff=0)
            self.rain_var = tk.BooleanVar(value=self.race.rain_enabled)
            rm.add_checkbutton(label="비 이벤트", variable=self.rain_var, command=self.toggle_rain)
            rm.add_command(label="이번 라운드 다시 시작", command=self.restart_round)
            rm.add_command(label="시즌 처음부터 (포인트만 초기화)", command=self.reset_season)
            m.add_cascade(label="레이스", menu=rm)
        if LEAGUE_ENABLED:                          # 친구 리그는 아직 미완성이라 꺼둠 (저장된 기록은 그대로)
            lm = tk.Menu(m, tearoff=0)
            lm.add_command(label="리그 이름 정하기 / 바꾸기...", command=self.open_league_name)
            lm.add_command(label="친구 결과 코드 붙여넣기 (복사한 뒤 누르기)", command=self.paste_codes)
            lm.add_command(label="내 마지막 결과 코드 다시 복사", command=self.copy_last_code)
            lm.add_command(label="리그 순위 보기", command=self.show_league)
            lm.add_separator()
            lm.add_command(label="리그 나가기", command=self.leave_league)
            m.add_cascade(label="친구 리그" + (f" ({self.league['name']})" if self.league["name"] else ""), menu=lm)
        m.add_separator()

        hk = self.settings["hotkey"]
        m.add_command(label="숨기기" + (f"  (다시 보이기: {hk})" if hk != "끄기" else "  (1분 뒤 자동으로 다시 보임)"),
                      command=self.toggle_hidden if hk != "끄기" else self.hide_for_a_minute)
        if hk != "끄기":
            m.add_command(label="1분 숨기기", command=self.hide_for_a_minute)
        m.add_command(label="설정...", command=self.open_settings)
        if getattr(self, "update_info", None):
            m.add_command(label=f"★ 업데이트 받기 (v{self.update_info.get('version')})", command=self.do_update)
        m.add_separator()
        m.add_command(label="끄기", command=self.quit)

    def open_menu(self, event, idx):
        self.build_menu(idx)
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    # --- 커리어 동작 ---
    def refresh_lineup(self, only_me=False, only_idx=None):
        self.drivers = make_lineup(self.career)
        self.race.set_lineup(self.drivers, self.career["team"])
        if only_me or only_idx is not None:
            idxs = [self.career["team"] if only_idx is None else only_idx]
        else:
            idxs = range(len(self.drivers))      # 이적 등: 전원 다시 칠하기 (그림 객체는 그대로)
        for i in idxs:
            self.driver_images(self.drivers[i], reuse=(self.sprites[i], self.crew_sprites[i]))
            self.car_images(self.drivers[i], reuse=self.car_sprites[i])
        for r in self.race.runners:
            self.c.itemconfigure(self.R[r.idx]["label"], text=r.d["code"])
        if getattr(self, "pit_boxes", None):
            self.place_pit()                     # 피트 박스 팀 색·코드 갱신

    def transfer(self, t, free=False):
        cr = self.career
        old = cr["team"]
        if t == old:
            return
        seats = cr["seats"]
        seats[str(old)], seats[str(t)] = seats[str(t)], PLAYER_ID   # 그 팀 드라이버와 자리 교환
        cr["team"] = t
        cr["offers"] = []
        self.refresh_lineup()
        self.race.say(f"Welcome to {TEAMS[t][0]}!")
        self.restart_round()

    def decline_offers(self):
        self.career["offers"] = []
        self.persist()

    def add_stat(self, k):
        cr = self.career
        if cr["sp"] > 0 and cr["stats"][k] < STAT_MAX:
            cr["stats"][k] += 1
            cr["sp"] -= 1
            self.persist()
            self.play("pop")
        self.refresh_stats_win()

    STAT_DESC = {"pace": "직선에서 더 빨라져", "tyre": "타이어가 천천히 닳아", "start": "출발 반응이 빨라져"}

    def open_stats(self):
        """능력치 창: 창을 닫을 때까지 여러 번 올릴 수 있음 (메뉴처럼 바로 안 닫힘)"""
        try:
            if getattr(self, "stats_win", None) is not None:
                self.stats_win.lift()
                self.refresh_stats_win()
                return
        except Exception:
            self.stats_win = None
        w = tk.Toplevel(self.root)
        self.stats_win = w
        w.title("능력치 올리기")
        w.attributes("-topmost", True)
        w.resizable(False, False)
        bg, fg = "#1b1d24", "#e9ecf2"
        w.configure(bg=bg)
        font = ("Malgun Gothic", 9)
        bold = ("Malgun Gothic", 10, "bold")
        self.stats_pts = tk.Label(w, text="", fg="#ffd84a", bg=bg, font=bold, anchor="w")
        self.stats_pts.pack(fill="x", padx=12, pady=(10, 4))
        self.stats_rows = {}
        for k, name in STAT_NAMES.items():
            row = tk.Frame(w, bg=bg)
            row.pack(fill="x", padx=12, pady=3)
            tk.Label(row, text=name, width=9, anchor="w", fg=fg, bg=bg, font=bold).pack(side="left")
            bar = tk.Label(row, text="", fg="#5dff7a", bg=bg, font=("Consolas", 11), width=12, anchor="w")
            bar.pack(side="left")
            btn = tk.Button(row, text="+1", width=4, font=font, command=lambda k=k: self.add_stat(k))
            btn.pack(side="left", padx=(6, 0))
            tk.Label(w, text="   " + self.STAT_DESC.get(k, ""), fg="#8a93a3", bg=bg, font=font,
                     anchor="w").pack(fill="x", padx=12)
            self.stats_rows[k] = (bar, btn)

        def close():
            self.stats_win = None
            try:
                w.destroy()
            except Exception:
                pass
        tk.Button(w, text="닫기", width=8, font=font, command=close).pack(pady=(10, 10))
        w.protocol("WM_DELETE_WINDOW", close)
        self.refresh_stats_win()

    def refresh_stats_win(self):
        w = getattr(self, "stats_win", None)
        if w is None:
            return
        try:
            cr = self.career
            self.stats_pts.configure(text=f"남은 포인트: {cr['sp']}   (레벨 {cr.get('level', 1)})")
            for k, (bar, btn) in self.stats_rows.items():
                v = cr["stats"][k]
                bar.configure(text=f"{'■' * v}{'□' * (STAT_MAX - v)} {v}")
                btn.configure(state="normal" if cr["sp"] > 0 and v < STAT_MAX else "disabled")
        except Exception:
            self.stats_win = None

    def custom_menu(self, parent, idx):
        d = self.drivers[idx]
        cm = tk.Menu(parent, tearoff=0)

        def color_menu(field, team=False):
            mm = tk.Menu(cm, tearoff=0)
            for k, (name, col) in enumerate(self.color_list()):
                mm.add_command(label=name, command=lambda c=col: self.set_look(idx, field, c, team),
                               columnbreak=1 if k and k % 12 == 0 else 0)
            mm.add_separator()
            mm.add_command(label="직접 고르기...", command=lambda: self.pick_color(idx, field, team))
            return mm

        cm.add_cascade(label="헬멧 메인 색", menu=color_menu("helmet"))
        cm.add_cascade(label="헬멧 무늬 색", menu=color_menu("helmet2"))
        pm = tk.Menu(cm, tearoff=0)
        for key, (label, _fn) in self.pattern_items():
            mark = "✓ " if d.get("pattern", "stripes") == key else "   "
            pm.add_command(label=mark + label, command=lambda k=key: self.set_look(idx, "pattern", k))
        cm.add_cascade(label="헬멧 무늬", menu=pm)
        cm.add_command(label="꾸미기 창 열기 (이름 / 코드 / 색 / 무늬)...", command=lambda: self.open_editor(idx))
        cm.add_separator()
        cm.add_command(label=f"팀 수트 ({d['team']})", state="disabled")
        cm.add_cascade(label="수트 메인 색", menu=color_menu("suit", True))
        cm.add_cascade(label="수트 포인트 색", menu=color_menu("suit2", True))
        sm = tk.Menu(cm, tearoff=0)
        for key, label in SUIT_PATTERNS.items():
            mark = "✓ " if d.get("suit_pattern", "basic") == key else "   "
            sm.add_command(label=mark + label, command=lambda k=key: self.set_look(idx, "suit_pattern", k, True))
        cm.add_cascade(label="수트 무늬", menu=sm)
        cm.add_separator()
        cm.add_command(label="랜덤으로 꾸미기", command=lambda: self.random_look(idx))
        cm.add_command(label="원래대로 되돌리기", command=lambda: self.reset_look(idx))
        return cm

    def _look_target(self, idx, team):
        d = self.drivers[idx]
        if team:
            return self.career["team_custom"].setdefault(str(d["team_idx"]), {})
        if d["id"] == PLAYER_ID:
            return self.career["player"]
        return self.career["custom"].setdefault(d["id"], {})

    def color_list(self):
        un = self.bond.get("unlocks", [])
        return list(HELMET_COLORS) + [(n, c) for n, c in RARE_COLORS if "color:" + n in un]

    def pattern_items(self):
        un = self.bond.get("unlocks", [])
        return [(k, v) for k, v in HELMET_PATTERNS.items() if k not in RARE_PATTERNS or "pattern:" + k in un]

    def set_look(self, idx, field, value, team=False):
        if isinstance(value, str) and value.lower() == TRANSPARENT_KEY:
            value = "#020304"
        self._look_target(idx, team)[field] = value
        self.refresh_lineup(only_idx=idx)
        self.persist()

    def car_follow_suit(self, idx):
        t = self._look_target(idx, True)
        t.pop("car", None)
        t.pop("car2", None)
        self.refresh_lineup(only_idx=idx)
        self.persist()

    def random_look(self, idx):
        a, b = random.sample(self.color_list(), 2)
        t = self._look_target(idx, False)
        t.update({"helmet": a[1], "helmet2": b[1], "pattern": random.choice([k for k, _ in self.pattern_items()])})
        self.refresh_lineup(only_idx=idx)
        self.persist()

    def reset_look(self, idx):
        d = self.drivers[idx]
        self.career["team_custom"].pop(str(d["team_idx"]), None)
        if d["id"] == PLAYER_ID:
            self.career["player"].update({"helmet": "#ffd400", "helmet2": "#22242a", "pattern": "stripes"})
        else:
            self.career["custom"].pop(d["id"], None)
        self.refresh_lineup(only_idx=idx)
        self.persist()

    # 예전 이름 호환
    def set_helmet(self, part, col):
        self.set_look(self.race.player_idx, part, col)

    def random_helmet(self):
        self.random_look(self.race.player_idx)

    def _dialog_parent(self):
        p = tk.Toplevel(self.root)
        p.overrideredirect(True)
        p.attributes("-topmost", True)
        p.geometry(f"1x1+{self.left + self.W // 2}+{self.top + self.H // 3}")
        return p

    def _dialog_done(self, p):
        try:
            p.destroy()
        except Exception:
            pass
        self._last_loop = time.perf_counter()

    def pick_color(self, idx, field, team=False):
        from tkinter import colorchooser
        d = self.drivers[idx]
        p = self._dialog_parent()
        try:
            res = colorchooser.askcolor(color=d.get(field, "#ffffff"), parent=p, title=f"{d['code']} 색 고르기")
        finally:
            self._dialog_done(p)
        if res and res[1]:
            self.set_look(idx, field, res[1], team)

    def rename(self, idx=None):
        self.open_editor(self.race.player_idx if idx is None else idx)

    def open_editor(self, idx):
        """프로그램을 멈추지 않는 꾸미기 창 (모달 대화상자 안 씀)"""
        try:
            if getattr(self, "editor", None) is not None:
                self.editor.destroy()
        except Exception:
            pass
        d = self.drivers[idx]
        w = tk.Toplevel(self.root)
        self.editor = w
        w.title(f"드라이버 꾸미기 - {d['code']}")
        w.attributes("-topmost", True)
        w.resizable(False, False)
        w.configure(bg="#1b1d24")
        fg, bg = "#e9ecf2", "#1b1d24"
        font = ("Malgun Gothic", 9)
        bold = ("Malgun Gothic", 10, "bold")

        def title(text):
            tk.Label(w, text=text, fg="#ffd84a", bg=bg, font=bold, anchor="w").pack(fill="x", padx=10, pady=(8, 2))

        title(f"{d['code']}  {d['name']}  ·  {d['team']}")
        row = tk.Frame(w, bg=bg)
        row.pack(fill="x", padx=10)
        tk.Label(row, text="이름", fg=fg, bg=bg, font=font).pack(side="left")
        name_e = tk.Entry(row, width=16, font=font)
        name_e.insert(0, d["name"])
        name_e.pack(side="left", padx=4)
        tk.Label(row, text="코드", fg=fg, bg=bg, font=font).pack(side="left")
        code_e = tk.Entry(row, width=5, font=font)
        code_e.insert(0, d["code"])
        code_e.pack(side="left", padx=4)

        def apply_name():
            t = self._look_target(idx, False)
            name = name_e.get().strip()
            code = "".join(ch for ch in code_e.get().upper() if ch.isascii() and ch.isalnum())[:3]
            if name:
                t["name"] = name[:16]
            if len(code) == 3:
                t["code"] = code
            self.refresh_lineup(only_idx=idx)
            self.persist()
            try:
                w.title(f"드라이버 꾸미기 - {self.drivers[idx]['code']}")
            except Exception:
                pass

        tk.Button(row, text="적용", command=apply_name, font=font).pack(side="left", padx=4)
        name_e.bind("<Return>", lambda e: apply_name())
        code_e.bind("<Return>", lambda e: apply_name())

        def swatches(label, field, team=False):
            title(label)
            fr = tk.Frame(w, bg=bg)
            fr.pack(fill="x", padx=10)
            for k, (cname, col) in enumerate(self.color_list()):
                sw = tk.Label(fr, bg=col, width=2, height=1, relief="raised", bd=1, cursor="hand2")
                sw.grid(row=k // 12, column=k % 12, padx=1, pady=1)
                sw.bind("<Button-1>", lambda e, c=col: self.set_look(idx, field, c, team))
            tk.Button(fr, text="직접...", font=font,
                      command=lambda: self.pick_color(idx, field, team)).grid(row=0, column=12, rowspan=2, padx=4)

        def options(label, items, field, team=False):
            title(label)
            fr = tk.Frame(w, bg=bg)
            fr.pack(fill="x", padx=10)
            for k, (key, text) in enumerate(items):
                tk.Button(fr, text=text, font=font,
                          command=lambda kk=key: self.set_look(idx, field, kk, team)).grid(
                    row=k // 4, column=k % 4, padx=1, pady=1, sticky="we")

        swatches("헬멧 메인 색", "helmet")
        swatches("헬멧 무늬 색", "helmet2")
        options("헬멧 무늬", [(k, v[0]) for k, v in self.pattern_items()], "pattern")
        swatches(f"팀 수트 메인 색 ({d['team']})", "suit", True)
        swatches("팀 수트 포인트 색", "suit2", True)
        options("수트 무늬", list(SUIT_PATTERNS.items()), "suit_pattern", True)
        swatches(f"팀 머신 메인 색 ({d['team']})", "car", True)
        swatches("팀 머신 날개·포인트 색", "car2", True)
        crow = tk.Frame(w, bg=bg)
        crow.pack(fill="x", padx=10)
        tk.Button(crow, text="머신 색을 수트 색이랑 똑같이", font=font,
                  command=lambda: self.car_follow_suit(idx)).pack(side="left", pady=(4, 0))

        bot = tk.Frame(w, bg=bg)
        bot.pack(fill="x", padx=10, pady=10)
        tk.Button(bot, text="랜덤", font=font, command=lambda: self.random_look(idx)).pack(side="left")
        tk.Button(bot, text="원래대로", font=font, command=lambda: self.reset_look(idx)).pack(side="left", padx=4)
        tk.Button(bot, text="닫기", font=font, command=w.destroy).pack(side="right")
        try:
            w.update_idletasks()
            ww, wh = w.winfo_reqwidth(), w.winfo_reqheight()
            w.geometry(f"+{self.left + (self.W - ww) // 2}+{self.top + max(20, (self.H - wh) // 3)}")
        except Exception:
            pass

    # ---------------- 설정 ----------------
    def apply_settings_globals(self):
        global KEY_BOOST, MOUSE_BOOST
        KEY_BOOST = self.settings["key_boost"]
        MOUSE_BOOST = self.settings["mouse_boost"]

    def set_setting(self, key, value):
        old = self.settings.get(key)
        self.settings[key] = value
        self.settings = fix_settings(self.settings)
        self.apply_settings_globals()
        if key == "volume" and IS_WIN and old != self.settings["volume"]:
            try:
                import tempfile
                self.sfx = synth_sounds(os.path.join(tempfile.gettempdir(), "pixel_gp_sfx"), self.settings["volume"])
            except Exception:
                pass
            self.play("pop")
        if key == "startup":
            self.set_startup(bool(value))
        if key == "events":
            rng = EVENT_RANGES.get(self.settings["events"])
            if rng:
                self.ev_t = min(getattr(self, "ev_t", rng[0]), random.uniform(*rng))
        if key in ("talk", "solo"):
            self.owner_t = min(self.owner_t, 20.0)
            self.solo_t = min(self.solo_t, 8.0)
        if key == "auto_hide" and not value:
            self.hidden_auto = False
            self.apply_visibility()
        self.persist()

    def startup_path(self):
        appdata = os.environ.get("APPDATA")
        if not appdata:
            return None
        return os.path.join(appdata, "Microsoft", "Windows", "Start Menu", "Programs", "Startup", "PixelGP.vbs")

    def set_startup(self, on):
        path = self.startup_path()
        if not path:
            return
        try:
            if on:
                if getattr(sys, "frozen", False):
                    cmd = f'""{sys.executable}""'
                else:
                    exe = sys.executable
                    w = os.path.join(os.path.dirname(exe), "pythonw.exe")
                    if os.path.exists(w):
                        exe = w
                    cmd = f'""{exe}"" ""{os.path.abspath(__file__)}""'
                with open(path, "w", encoding="utf-8") as f:
                    f.write(f'Set s = CreateObject("WScript.Shell")\r\ns.Run "{cmd}", 0, False\r\n')
            elif os.path.exists(path):
                os.remove(path)
        except Exception:
            log_error("startup registration")

    def open_settings(self, tab=0):
        """설정 창: 화면·조작 / 애들 / 기타 탭"""
        try:
            if getattr(self, "settings_win", None) is not None:
                self.settings_win.destroy()
        except Exception:
            pass
        st = self.settings
        w = tk.Toplevel(self.root)
        self.settings_win = w
        w.title(f"PIXEL GP 설정 (v{VERSION})")
        w.attributes("-topmost", True)
        w.resizable(False, False)
        bg, fg, tab_bg = "#1b1d24", "#e9ecf2", "#2a2d36"
        w.configure(bg=bg)
        font = ("Malgun Gothic", 9)
        bold = ("Malgun Gothic", 10, "bold")

        # 라디오/체크 변수들을 창에 붙잡아 둠: 함수 안 지역 변수로 두면 파이썬이 지워버려서
        # 마우스만 올려도 모든 버튼이 눌린 것처럼 보이는 문제가 생김
        w._vars = []
        bar = tk.Frame(w, bg=bg)
        bar.pack(fill="x", padx=10, pady=(10, 0))
        body = tk.Frame(w, bg=bg)
        body.pack(fill="both", padx=0, pady=(0, 4))
        pages, buttons = [], []

        def show(k):
            for n_, (pg, bt) in enumerate(zip(pages, buttons)):
                if n_ == k:
                    pg.pack(fill="both")
                    bt.configure(bg="#ffd84a", fg="#15171d")
                else:
                    pg.pack_forget()
                    bt.configure(bg=tab_bg, fg=fg)

        for k, name in enumerate(["화면 · 조작", "애들", "기타"]):
            bt = tk.Button(bar, text=name, font=bold, relief="flat", bg=tab_bg, fg=fg, width=10,
                           command=lambda k=k: show(k))
            bt.pack(side="left", padx=(0, 4))
            buttons.append(bt)
            pages.append(tk.Frame(body, bg=bg))

        def title(p, text):
            tk.Label(p, text=text, fg="#ffd84a", bg=bg, font=bold, anchor="w").pack(fill="x", padx=12, pady=(8, 1))

        def note(p, text):
            tk.Label(p, text=text, fg="#8a93a3", bg=bg, font=font, anchor="w").pack(fill="x", padx=12)

        def choices(p, label, key, options, nt=""):
            title(p, label + (f"  ({nt})" if nt else ""))
            row = tk.Frame(p, bg=bg)
            row.pack(fill="x", padx=12)
            var = tk.StringVar(w, value=str(st[key]))
            w._vars.append(var)
            for opt in options:
                tk.Radiobutton(row, text=str(opt), value=str(opt), variable=var, font=font, fg=fg, bg=bg,
                               selectcolor="#3a3d46", activebackground=bg, activeforeground=fg,
                               tristatevalue="__none__",
                               command=lambda o=opt: self.set_setting(key, o)).pack(side="left", padx=2)
            return var

        def slider(p, label, key, lo, hi, res, cast):
            title(p, label)
            sc = tk.Scale(p, from_=lo, to=hi, resolution=res, orient="horizontal", length=320, font=font,
                          fg=fg, bg=bg, troughcolor="#3a3d46", highlightthickness=0,
                          command=lambda v: self.set_setting(key, cast(float(v))))
            sc.set(st[key])
            sc.pack(padx=12, anchor="w")

        def check(p, label, key):
            var = tk.BooleanVar(w, value=bool(st[key]))
            w._vars.append(var)
            tk.Checkbutton(p, text=label, variable=var, font=font, fg=fg, bg=bg, selectcolor="#3a3d46",
                           activebackground=bg, activeforeground=fg,
                           command=lambda: self.set_setting(key, bool(var.get()))).pack(anchor="w", padx=12)

        # --- 화면 · 조작 ---
        p = pages[0]
        choices(p, "캐릭터 크기", "scale", [2, 3, 4], "다시 켜면 적용")
        choices(p, "숨기기 단축키", "hotkey", list(HOTKEYS))
        title(p, "화면")
        check(p, "전체 화면 앱(게임·영상)이 켜지면 자동으로 숨기", "auto_hide")
        title(p, "소리")
        self.sound_var = tk.BooleanVar(w, value=self.bond.get("sound", True))
        w._vars.append(self.sound_var)
        tk.Checkbutton(p, text="효과음 켜기", variable=self.sound_var, font=font, fg=fg, bg=bg, selectcolor="#3a3d46",
                       activebackground=bg, activeforeground=fg, command=self.toggle_sound).pack(anchor="w", padx=12)
        slider(p, "효과음 볼륨 (%)", "volume", 0, 150, 10, int)
        slider(p, "레이스 키보드 감도 (높을수록 덜 쳐도 빨라짐)", "key_boost", 8, 60, 1, float)
        slider(p, "레이스 마우스 감도", "mouse_boost", 0.05, 0.8, 0.01, float)

        # --- 애들 ---
        p = pages[1]
        choices(p, "나한테 말 거는 빈도", "talk", list(TALK_RANGES))
        choices(p, "혼잣말 빈도", "solo", list(SOLO_RANGES))
        choices(p, "랜덤 이벤트 빈도", "events", list(EVENT_RANGES), "보통 = 1시간에 1번쯤")
        choices(p, "겨울 이벤트", "winter", ["자동", "켜기", "끄기"], "자동 = 12~2월")
        title(p, "반응")
        check(p, "커서 반응 (머리 위에 커서 올리면 간지럼, 베프가 커서 따라오기)", "cursor")
        check(p, "실제 F1 일정 받아오기 (세션 알림·같이 시청·방학 모드, 인터넷 사용)", "f1")
        title(p, "내 생일")
        bd = self.bond.get("birthday")
        brow = tk.Frame(p, bg=bg)
        brow.pack(fill="x", padx=12)
        tk.Label(brow, text=(f"{bd.replace('-', '월 ')}일" if bd else "아직 안 정함"), fg=fg, bg=bg,
                 font=font).pack(side="left")
        tk.Button(brow, text="정하기...", font=font, command=self.open_birthday).pack(side="left", padx=6)

        # --- 기타 ---
        p = pages[2]
        title(p, "편의")
        check(p, "컴퓨터를 켜면 PIXEL GP도 같이 켜기", "startup")
        check(p, "레이스 기록을 CSV로 저장", "csv")
        tk.Button(p, text="기록 폴더 열기", font=font, command=self.open_records).pack(anchor="w", padx=12, pady=(4, 0))
        title(p, "자동 업데이트 주소 (version.json 링크, 비워두면 끔)")
        urow = tk.Frame(p, bg=bg)
        urow.pack(fill="x", padx=12)
        ue = tk.Entry(urow, width=44, font=font)
        ue.insert(0, st["update_url"])
        ue.pack(side="left")
        umsg = tk.Label(p, text="", fg="#7fe08a", bg=bg, font=font, anchor="w")

        def save_url():
            url = ue.get().strip()
            if url and not url.lower().startswith("https://"):
                umsg.configure(text="https:// 로 시작하는 주소만 쓸 수 있어", fg="#ff7b6b")
                return
            self.set_setting("update_url", url)
            umsg.configure(text="저장했어! 업데이트 확인 중..." if url else "자동 업데이트 꺼짐", fg="#7fe08a")
            if url:
                self.check_update(manual=True)

        tk.Button(urow, text="저장", font=font, command=save_url).pack(side="left", padx=4)
        umsg.pack(fill="x", padx=12)
        vrow = tk.Frame(p, bg=bg)
        vrow.pack(fill="x", padx=12, pady=(8, 0))
        tk.Label(vrow, text=f"지금 버전: v{VERSION}", fg=fg, bg=bg, font=font).pack(side="left")
        if st.get("update_url"):
            tk.Button(vrow, text="업데이트 확인", font=font,
                      command=lambda: self.check_update(manual=True)).pack(side="left", padx=6)

        bot = tk.Frame(w, bg=bg)
        bot.pack(fill="x", padx=12, pady=10)
        tk.Button(bot, text="닫기", font=font, command=w.destroy).pack(side="right")
        show(tab if 0 <= tab < 3 else 0)
        try:
            w.update_idletasks()
            w.geometry(f"+{self.left + (self.W - w.winfo_reqwidth()) // 2}+{self.top + 40}")
        except Exception:
            pass

    def show_bond(self):
        self.hud_visible = True
        self.bond_view_t = 15.0
        self.career_view_t = 0.0

    def toggle_sound(self):
        self.bond["sound"] = bool(self.sound_var.get())
        self.persist()
        self.play("pop")

    def open_birthday(self):
        try:
            if getattr(self, "bday_win", None) is not None:
                self.bday_win.destroy()
        except Exception:
            pass
        w = tk.Toplevel(self.root)
        self.bday_win = w
        w.title("내 생일")
        w.attributes("-topmost", True)
        w.resizable(False, False)
        w.configure(bg="#1b1d24")
        font = ("Malgun Gothic", 10)
        cur = (self.bond.get("birthday") or "-").split("-")
        tk.Label(w, text="생일을 알려주면 그날 다 같이 축하해줄게!", fg="#ffd84a", bg="#1b1d24",
                 font=font).pack(padx=12, pady=(10, 6))
        row = tk.Frame(w, bg="#1b1d24")
        row.pack(padx=12)
        me = tk.Entry(row, width=4, font=font)
        de = tk.Entry(row, width=4, font=font)
        if len(cur) == 2:
            me.insert(0, cur[0])
            de.insert(0, cur[1])
        me.pack(side="left")
        tk.Label(row, text="월", fg="#e9ecf2", bg="#1b1d24", font=font).pack(side="left", padx=(2, 8))
        de.pack(side="left")
        tk.Label(row, text="일", fg="#e9ecf2", bg="#1b1d24", font=font).pack(side="left", padx=2)
        msg = tk.Label(w, text="", fg="#ff7b6b", bg="#1b1d24", font=font)
        msg.pack()

        def save():
            try:
                mm, dd = int(me.get()), int(de.get())
                datetime.date(2028, mm, dd)       # 윤년 포함 유효한 날짜인지 확인
            except Exception:
                msg.configure(text="날짜를 다시 확인해줘")
                return
            self.bond["birthday"] = f"{mm:02d}-{dd:02d}"
            self.event_check_t = 0.0
            self.persist()
            w.destroy()

        def clear():
            self.bond["birthday"] = None
            self.persist()
            w.destroy()

        bot = tk.Frame(w, bg="#1b1d24")
        bot.pack(pady=10)
        tk.Button(bot, text="저장", font=font, command=save).pack(side="left", padx=4)
        tk.Button(bot, text="지우기", font=font, command=clear).pack(side="left", padx=4)
        tk.Button(bot, text="닫기", font=font, command=w.destroy).pack(side="left", padx=4)
        try:
            w.update_idletasks()
            w.geometry(f"+{self.left + (self.W - w.winfo_reqwidth()) // 2}+{self.top + self.H // 3}")
        except Exception:
            pass

    def show_career(self):
        self.hud_visible = True
        self.career_view_t = 12.0

    def restart_round(self):
        self.clear_podium()
        self.race.new_race()
        self.persist()

    def reset_season(self):
        s = self.race.season
        s.update({"round": 0, "points": {}, "season": s.get("season", 1) + 1})
        self.restart_round()

    def toggle_hud(self):
        self.hud_visible = not self.hud_visible
        self.persist()

    def toggle_rain(self):
        self.race.rain_enabled = bool(self.rain_var.get())
        if not self.race.rain_enabled:
            self.race.rain_start = None
            self.race.raining = False
        self.persist()

    def hide_for_a_minute(self):
        self.hidden_manual = True
        self.apply_visibility()
        self.root.after(60_000, self._unhide_after_minute)

    def _unhide_after_minute(self):
        self.hidden_manual = False
        self.apply_visibility()

    def toggle_hidden(self):
        self.hidden_manual = not self.hidden_manual
        self.apply_visibility()

    def apply_visibility(self):
        hide = self.hidden_manual or self.hidden_auto
        if hide == self.is_hidden:
            return
        self.is_hidden = hide
        try:
            if hide:
                if self.drag:                       # 잡고 있던 애는 놓기
                    class _P:
                        pass
                    e = _P()
                    e.x, e.y = self.drag.get("mx", 0), self.drag.get("my", 0)
                    self.on_release(e)
                self.root.withdraw()
            else:
                self.root.deiconify()
                self.root.attributes("-topmost", True)
                try:
                    self.root.attributes("-transparentcolor", TRANSPARENT_KEY)
                except tk.TclError:
                    pass
        except Exception:
            log_error("visibility")

    def visibility_step(self, dt):
        if not IS_WIN:
            return
        combo = HOTKEYS.get(self.settings["hotkey"], ())
        if combo:
            down = all(key_down(vk) for vk in combo)
            if down and not getattr(self, "_hk_down", False):
                self.toggle_hidden()
            self._hk_down = down
        self._fs_t = getattr(self, "_fs_t", 0.0) - dt
        if self._fs_t <= 0:
            self._fs_t = 0.25
            fs = bool(self.settings["auto_hide"]) and foreground_fullscreen()
            # 창을 바꿀 때 잠깐 스치는 화면은 무시: 1.5초 이어져야 숨고, 0.5초 이어져야 다시 나옴
            self._fs_on = (getattr(self, "_fs_on", 0.0) + 0.25) if fs else 0.0
            self._fs_off = (getattr(self, "_fs_off", 0.0) + 0.25) if not fs else 0.0
            if not self.hidden_auto and self._fs_on >= 1.5:
                self.hidden_auto = True
                self.apply_visibility()
            elif self.hidden_auto and self._fs_off >= 0.5:
                self.hidden_auto = False
                self.apply_visibility()

    def toggle_racing(self, value=None):
        if value is None:
            value = bool(self.racing_var.get())
        self.racing_on = bool(value)
        self.apply_mode(switching=True)
        self.persist()

    def apply_mode(self, switching=False):
        self.clean_mode = False
        if self.racing_on and hasattr(self, "visitor"):
            self.end_all_events()
        for it in self.track_items:
            self.show(it, self.racing_on)
        self.fx = {}
        if self.racing_on:
            for f in self.free.values():
                f["held"] = False
            if switching:
                self.clear_podium()
                self.race.new_race()
                self.prev_state = self.race.state
        else:
            self.clear_podium()
            self.race.radio = []
            self.radio_cur = None
            for r in self.race.runners:
                r.held = False
            if switching:
                self.init_free()

    def persist(self):
        write_save({"hud": self.hud_visible, "rain": self.race.rain_enabled, "racing": self.racing_on,
                    "settings": self.settings, "league": getattr(self, "league", {}),
                    "season_data": self.race.season, "career": self.career})

    def quit(self):
        self.persist()
        self.root.destroy()

    # ---------------- 마우스: 클릭 / 끌기 ----------------
    def on_press(self, e, idx):
        self.drag = {"idx": idx, "x": e.x, "y": e.y, "moved": False, "vx": 0.0, "vy": 0.0,
                     "t": time.perf_counter(), "mx": e.x, "my": e.y}

    def on_drag(self, e):
        self.drag_to(e.x, e.y)

    def drag_to(self, x, y):
        if not self.drag:
            return
        d = self.drag

        class _P:
            pass
        e = _P()
        e.x, e.y = x, y
        if x == d["mx"] and y == d["my"] and d["moved"]:
            return
        if not d["moved"] and math.hypot(e.x - d["x"], e.y - d["y"]) > 5:
            d["moved"] = True
            if self.racing_on:
                self.race.runners[d["idx"]].held = True
            else:
                self.free[d["idx"]]["held"] = True
                if random.random() < 0.7:
                    self.chat(d["idx"], random.choice(self.HOLD_LINES), 1.8)
        now = time.perf_counter()
        dx = e.x - d["mx"]
        if d["moved"] and abs(dx) > 3 * self.ui:
            sx = 1 if dx > 0 else -1
            if d.get("sx") and sx != d["sx"]:
                idx = d["idx"]
                self.dizzy[idx] = min(10.0, self.dizzy.get(idx, 0.0) + 0.8)
                if self.dizzy[idx] >= 3 and not self.racing_on:
                    f = self.free[idx]
                    if f["chat_t"] <= 0.3:
                        self.chat(idx, random.choice(self.SHAKE_LINES), 1.2)
                if self.dizzy[idx] >= 3 and self.racing_on and idx == self.race.player_idx:
                    self.race.say("Stop shaking me!!", "shake", 3)
            d["sx"] = sx
        dtm = max(1e-3, now - d["t"])
        d["vx"] = 0.6 * d["vx"] + 0.4 * (e.x - d["mx"]) / dtm
        d["vy"] = 0.6 * d["vy"] + 0.4 * (e.y - d["my"]) / dtm
        d["mx"], d["my"], d["t"] = e.x, e.y, now
        if d["moved"] and self.racing_on:
            self.c.coords(self.R[d["idx"]]["car"], e.x, e.y)
        elif d["moved"]:   # 바로 따라오게 즉시 위치 갱신
            it = self.R[d["idx"]]
            hx, hy = self.held_xy(e.x, e.y)
            self.c.coords(it["img"], hx, hy)
            self.c.coords(it["label"], hx, hy - self.sh + 2 * self.scale)

    def poll_drag(self):
        """잡고 있는 동안 마우스 위치와 버튼을 직접 읽음 (이벤트가 새어 나가도 놓치지 않게)"""
        if not self.drag or not IS_WIN:
            return
        cx, cy = cursor_pos()
        x, y = cx - self.left, cy - self.top
        self.drag_to(x, y)
        swapped = ctypes.windll.user32.GetSystemMetrics(23)
        vk = 0x02 if swapped else 0x01
        if not (ctypes.windll.user32.GetAsyncKeyState(vk) & 0x8000):
            class _P:
                pass
            e = _P()
            e.x, e.y = x, y
            self.on_release(e)

    def on_release(self, e):
        if not self.drag:
            return
        d = self.drag
        self.drag = None
        idx = d["idx"]
        if not d["moved"]:
            self.wave_t[idx] = 1.6
            self.hearts(idx)
            return
        hx, hy = self.held_xy(e.x, e.y)
        # 마우스를 멈췄다가 놓으면 던지지 않고 그냥 떨어지게
        age = time.perf_counter() - d["t"]
        keep = max(0.0, 1.0 - age / 0.12)
        d["vx"] *= keep
        d["vy"] *= keep
        if self.racing_on:
            r = self.race.runners[idx]
            r.held = False
            if self.dizzy.get(idx, 0) >= 3 and self.race.state == Race.RACE and r.finished_at is None:
                r.spin_t = SPIN_TIME
                self.race.yellow_t = 4.0
                self.race.say(f"{r.d['code']} is too dizzy... spun out!", "dizzy", 3)
            before = self.race.position_of(idx)
            new_pos = self.pos_from_xy(r, e.x, e.y)               # 놓은 곳에서 가장 가까운 트랙 위치
            self.race.move_runner(r, new_pos)
            after = self.race.position_of(idx)
            if self.race.state == Race.RACE and after != before:
                if idx == self.race.player_idx:
                    self.race.say(f"What?! Someone moved us to P{after}!")
                else:
                    self.race.say(f"{r.d['code']} just teleported to P{after}?!", "tele", 3)
        else:
            f = self.free[idx]
            f["held"] = False
            f["stay"] = False
            cap = 1100 * self.ui
            f.update({"x": hx, "y": hy, "vx": max(-cap, min(cap, d["vx"])),
                      "vy": max(-cap, min(cap, d["vy"])), "mode": "fall", "t": 1.0, "thrown": True,
                      "dizzy_pending": self.dizzy.get(idx, 0) >= 3})
            speed = math.hypot(f["vx"], f["vy"])
            if speed > 500 * self.ui:
                self.chat(idx, random.choice(self.THROW_LINES), 1.8)
                self.play("whoosh")
                self.sulk(idx, 20, 2.0)
            elif random.random() < 0.5:
                self.chat(idx, random.choice(self.DROP_LINES), 2.0)

    def held_xy(self, mx, my):
        y = min(self.ground_y, max(self.sh * 0.8, my + self.sh * 0.55))
        return mx, y

    def pos_from_xy(self, r, x, y):
        L = self.race.lap_len
        off = self.trackp.nearest_s(x, y) / self.trackp.L * L
        base = math.floor(r.pos / L) * L
        cands = [base + off - L, base + off, base + off + L]
        return min(cands, key=lambda p: abs(p - r.pos))

    # ---------------- 자유 모드 ----------------
    HOLD_LINES = ["어어?!", "내려놔!", "높다 높아!", "으아아", "어디 가는 거야?", "멀미 나...", "나 무거워?", "헉!"]
    THROW_LINES = ["날아간다~!", "슈웅~", "으아아아!", "나 새야?!", "이건 DRS가 아니잖아!", "살려줘~"]
    DROP_LINES = ["고마워", "여기 좋네", "...왜 옮긴 거야?", "누가 날 옮겼어?!", "여기 어디야", "내려줘서 다행"]
    OUCH_LINES = ["아야!", "허리...", "엉덩이 아파", "괜찮아... 괜찮아...", "Ouch!", "다시는 안 날아"]
    NICE_LAND = ["착지 성공!", "10점 만점!", "체조 선수 해도 되겠다", "가뿐하다"]
    HIGH_LINES = ["여기 전망 좋네", "높다...", "다 보인다!", "내려가기 무섭다", "창문 위가 제일 편해"]
    SOLO_LINES = ["음~", "타이어 공기압 괜찮나", "랩타임 줄여야 하는데", "바람 좋다", "산책 중~", "다리 아파",
                  "우리 팀 머신 언제 업그레이드해?", "피트스톱 연습 해야지", "오늘 컨디션 좋다", "심심하다",
                  "헬멧 새로 사고 싶다", "슬립스트림 타고 싶다", "아 배고파", "레이스 언제 해?", "흠흠~♪",
                  "어제 스핀한 거 아무도 못 봤겠지", "코너 진입 각도가...", "체커기 보고 싶다",
                  "브레이킹 포인트 하나만 늦추면...", "내 헬멧 오늘따라 반짝이네", "엔지니어가 또 Plan B래",
                  "언더스티어 싫어", "오버스티어는 더 싫어", "물 마시고 싶다", "사인 연습해야지",
                  "다음 서킷 어디였더라", "우리 팀 피트스톱 2초 컷 가능?", "바탕화면 넓어서 좋다",
                  "여기 아이콘 너무 많은 거 아냐?", "오늘 몇 랩 뛰었지", "커서 따라가고 싶다",
                  "인터벌 운동 할까", "머리 감고 싶다... 헬멧 벗고", "팬들 보고 싶다",
                  "포디움 세리머니 연습 중", "타이어 블랭킷 따뜻하겠다", "누가 내 간식 먹었어?",
                  "주인님 오늘 바빠 보이네", "트랙 리밋 조심해야지", "흠... 셋업 바꿔볼까",
                  "파란 깃발 너무 싫어", "DRS 열고 싶다", "로켓 스타트 각!"]
    SHAKE_LINES = ["그만 흔들어!", "으어어어", "멈춰어어", "흔들지 마~!", "으아 세상이 흔들려"]
    DIZZY_LINES = ["어지러워...", "@_@", "세상이 빙글빙글~", "토할 것 같아...", "누가 흔들었어...",
                   "별이 보여...", "여긴 어디 나는 누구"]
    CLIMB_LINES = ["영차 영차", "거의 다 왔다!", "팔 아파...", "포기 안 해!"]
    SLEEP_LINES = ["zZ...", "음냐... 폴 포지션...", "5분만 더...", "zzz",
                   "음냐... 박스 박스...", "...타이어 바꿔줘...", "zz... 체커기다...", "...우승이다... 음냐",
                   "엄마 5분만...", "zzZ (드르렁)", "...DRS 열어...", "샴페인... 맛있다...", "...피트 크루 고마워...",
                   "...간식 더 줘...", "...추월... 추월...", "음... 랩타임 1분 1초...", "Zzz... 쿨쿨",
                   "...거긴 내 자리야...", "...헬멧 어디 갔지..."]
    ACT_LINES = {
        "dance": ["룰루랄라~", "♪ ♬", "이 노래 좋다!", "댄스 타임!", "흥이 난다~"],
        "pushup": ["하나!", "둘!", "셋!", "넷!", "다섯!", "여섯!", "일곱!", "여덟!", "아홉!", "열!!"],
        "phone": ["ㅋㅋㅋㅋ 이거 봐", "랩타임 영상 보는 중", "팬 댓글 읽는 중~", "날씨 확인 중",
                  "온보드 영상 복습 중", "어 단톡방 터졌다"],
        "yawn": ["하아아암~", "기지개 쭉~", "으라차차"],
        "sneeze": ["에... 에... 에취!", "에취!!", "누가 내 얘기 하나?"],
        "lookup": ["구름이 레이스카 모양이다", "비 오려나?", "하늘 예쁘다", "새다!"],
        "lookup_night": ["별 많다~", "저 별은 폴 포지션", "달 밝다", "별똥별 언제 떨어지지"],
    }

    CHAT_LINES = ["타이어 괜찮아?", "배고프다", "다음엔 1등", "Nice helmet", "Box?", "ㅋㅋ", "...",
                  "오늘 날씨 좋다", "Push push!", "피곤해", "레이스 언제 해?", "Lunch?"]

    def init_free(self, spread=False):
        for r in self.race.runners:
            if spread:
                x = self.W * (0.15 + 0.7 * (r.idx + 0.5) / len(self.race.runners))
            else:
                x, _y = self.track_xy(r)
                x = min(self.W - 20 * self.ui, max(20 * self.ui, x))
            self.free[r.idx] = {"x": x, "y": float(self.ground_y), "vx": 0.0, "vy": 0.0,
                                "dir": random.choice([-1, 1]), "mode": "idle",
                                "t": random.uniform(0.5, 3.0), "anim": random.random() * 4,
                                "held": False, "say": None, "chat_t": 0.0}

    def chat(self, idx, text, dur=3.0, owner=False):
        f = self.free.get(idx)
        if f is not None:
            f["say"], f["chat_t"], f["owner"] = text, dur, owner

    def support(self, x, y, tol):
        best = None
        for a, z, py in self.platforms:
            if a - 2 <= x <= z + 2 and abs(py - y) <= tol:
                if best is None or abs(py - y) < abs(best[2] - y):
                    best = (a, z, py)
        return best

    def refresh_platforms(self):
        rects = []
        if IS_WIN:
            try:
                rects = list_windows()
            except Exception:
                rects = []
        if IS_WIN or not getattr(self, "_plat_base", None):
            self._plat_base = build_platforms(rects, self.left, self.top, self.W, self.ground_y, self.sh * 0.9)
        self.platforms = list(self._plat_base) + ([self.garage_roof] if self.settings["garage"] else [])

    def jump_target(self, f):
        u = self.ui
        cands = []
        for a, z, py in self.platforms:
            dy = f["y"] - py
            if 25 * u < dy < 170 * u and z > f["x"] - 140 * u and a < f["x"] + 140 * u:
                cands.append((a, z, py))
        if not cands:
            return None
        a, z, py = random.choice(cands)
        tx = min(max(f["x"], a + 12 * u), z - 12 * u)
        if abs(tx - f["x"]) < 10 * u:
            tx = min(max(f["x"] + random.choice([-40, 40]) * u, a + 12 * u), z - 12 * u)
        return tx, py

    def climb_target(self, f):
        u = self.ui
        cands = [(a, z, py) for a, z, py in self.platforms if py < f["y"] - 30 * u and z - a > 40 * u]
        if not cands:
            return None
        a, z, py = random.choice(cands)
        ex = a + 4 * u if abs(f["x"] - a) < abs(f["x"] - z) else z - 4 * u
        return ex, py

    def act_step(self, r, f, dt):
        """혼자 하는 동작들의 효과 (팔굽혀펴기 세기, 춤 음표, 재채기)"""
        u = self.ui
        f["act_t"] += dt
        a = f["act"]
        x, top = f["x"], f["y"] - self.sh
        if a == "pushup":
            n = int(f["act_t"] / 0.8)
            if n > f["reps"] and n <= 10:
                f["reps"] = n
                self.chat(r.idx, self.ACT_LINES["pushup"][n - 1], 0.7)
        elif a == "dance":
            if random.random() < dt * 2.2:
                self.spawn_text(x + random.uniform(-8, 8) * u, top, random.choice(["♪", "♬"]),
                                random.uniform(-15, 15) * u, -30 * u, 1.2)
        elif a == "sneeze" and f["act_t"] > 0.8 and not f.get("sneezed"):
            f["sneezed"] = True
            for _ in range(6):
                self.spawn(x + f["dir"] * 8 * u, top + self.sh * 0.35, f["dir"] * random.uniform(40, 90) * u,
                           random.uniform(-30, 10) * u, 0.4, "#dfe6f0", 0)
        if f["t"] <= 0.05:
            f.pop("sneezed", None)

    def next_behavior(self, f):
        night = self.night
        opts = [("walk", 30), ("idle", 18), ("look", 8), ("sit", 12), ("sleep", 14 if night else 4),
                ("stretch", 6), ("wave", 4), ("jog", 6), ("jump", 8), ("climb", 10), ("act", 14)]
        if self.f1_break():
            # 레이스 없는 방학: 심심해서 앉아 있거나 뒹굴뒹굴
            opts = [(m_, w * (2.2 if m_ in ("sit", "sleep", "idle") else 0.5 if m_ in ("jog", "jump", "climb") else 1))
                    for m_, w in opts]
        tot = sum(w for _, w in opts)
        k = random.uniform(0, tot)
        for mode, w in opts:
            k -= w
            if k <= 0:
                break
        dur = {"walk": (2, 6), "jog": (1.5, 3), "idle": (1.5, 4), "look": (1.5, 3), "sit": (5, 12),
               "sleep": (10, 25), "stretch": (2, 2.5), "wave": (1.5, 2.5), "jump": (1, 1)}
        if mode == "act":
            # 혼자 하는 동작 (idle의 한 종류)
            act = random.choice(["dance", "pushup", "phone", "yawn", "sneeze", "lookup", "phone", "dance"])
            dur_a = {"dance": (3, 5), "pushup": (4, 6), "phone": (4, 8), "yawn": (1.6, 1.6),
                     "sneeze": (1.4, 1.4), "lookup": (3, 5)}[act]
            f["mode"], f["t"] = "idle", random.uniform(*dur_a)
            f["act"], f["act_t"], f["reps"] = act, 0.0, 0
            if act != "pushup" and f.get("chat_t", 0) <= 0 and random.random() < 0.8:
                key = "lookup_night" if act == "lookup" and night else act
                idx = next((k for k, ff in self.free.items() if ff is f), None)
                if idx is not None:
                    self.chat(idx, random.choice(self.ACT_LINES[key]), 2.2)
            return
        f.pop("act", None)
        if mode == "climb":
            tgt = self.climb_target(f)
            if tgt is None:
                mode = "walk"
            else:
                f.update({"mode": "to_climb", "climb": tgt, "t": 25.0})
                f["dir"] = 1 if tgt[0] >= f["x"] else -1
                return
        if mode == "jump":
            tgt = self.jump_target(f)
            if tgt is None:
                mode = "walk"
            else:
                G = 1400 * self.ui
                tx, py = tgt
                dy = f["y"] - py
                vy0 = -math.sqrt(2 * G * (dy + 24 * self.ui))
                tf = (-vy0 + math.sqrt(max(0.0, vy0 * vy0 - 2 * G * dy))) / G
                f.update({"mode": "jump", "vy": vy0, "vx": (tx - f["x"]) / max(0.2, tf), "t": 2.0})
                f["dir"] = 1 if f["vx"] >= 0 else -1
                return
        if mode in ("walk", "jog") and random.random() < 0.4:
            f["dir"] = -f["dir"]
        f["mode"] = mode
        f["t"] = random.uniform(*dur[mode])

    def free_step(self, dt):
        u = self.ui
        held_idx = self.drag["idx"] if self.drag and self.drag.get("moved") else None
        for k in list(self.dizzy):
            if k != held_idx and self.free[k]["mode"] not in ("dizzy", "fall"):
                self.dizzy[k] = max(0.0, self.dizzy[k] - dt * 1.0)
        self.plat_t -= dt
        if self.plat_t <= 0:
            self.plat_t = 0.3
            self.refresh_platforms()
        race = self.race
        G = 1400 * u
        self.bond_step(dt)
        self.clean_step(dt)
        self.event_step(dt)
        self.cake_step(dt)
        self.read_cursor()
        for r in race.runners:
            f = self.free[r.idx]
            f["chat_t"] = max(0.0, f["chat_t"] - dt)
            if f["held"]:
                f["anim"] += dt * 8
                continue
            is_p = r.idx == race.player_idx
            if is_p and self.focus_on() and not f.get("stay") and \
                    f["mode"] not in ("home", "go_home", "fall", "jump", "dizzy", "duo", "land"):
                if abs(f["y"] - self.ground_y) > 3:
                    # 창 위에 있으면 뛰어내려서 책상으로
                    f.update({"mode": "fall", "vy": -150 * u, "vx": (1 if self.desk_x > f["x"] else -1) * 90 * u})
                elif abs(f["x"] - self.desk_x) > 2 * u:
                    f["mode"], f["t"] = "to_desk", 5.0
                    f["anim"] += dt * 7
                    self._walk_to(f, self.desk_x, 110 * u, dt)
                    continue
                else:
                    f["x"], f["dir"] = self.desk_x, 1
                    if f["mode"] != "desk":
                        f["mode"], f["t"] = "desk", 1.0
                        self.chat(r.idx, random.choice(["집중 모드 ON!", "자 일해볼까", "책상 앞에 착석!"]), 1.6)
                    self.focus_step(r, f, dt)
                    continue
            if f["mode"] == "home":
                f["t"] -= dt
                wake = (not self.night_hours() and f.get("night_stay")) or (not f.get("night_stay") and f["t"] <= 0)
                if wake and not f.get("stay") and random.random() < dt * 0.5:
                    self.leave_garage(r.idx)
                continue
            if f["mode"] in ("fall", "jump"):
                f["vy"] += G * dt
                nx = f["x"] + f["vx"] * dt
                ny = f["y"] + f["vy"] * dt
                if nx < 8:
                    nx, f["vx"] = 8.0, abs(f["vx"]) * 0.5
                elif nx > self.W - 8:
                    nx, f["vx"] = self.W - 8.0, -abs(f["vx"]) * 0.5
                land = None
                if f["vy"] >= 0:
                    for a, z, py in self.platforms:
                        if a <= nx <= z and f["y"] - 1 <= py <= ny + 0.5:
                            if land is None or py < land:
                                land = py
                if land is None and ny >= self.ground_y:
                    land = self.ground_y
                if land is not None:
                    hard = f["vy"] > 900 * u
                    thrown = f.get("thrown", False)
                    if f.get("dizzy_pending"):
                        f.update({"x": nx, "y": land, "vx": 0.0, "vy": 0.0, "thrown": False,
                                  "dizzy_pending": False, "mode": "dizzy",
                                  "t": 2.5 + self.dizzy.get(r.idx, 3) * 0.6, "sway": 0.0})
                        self.chat(r.idx, random.choice(self.DIZZY_LINES), 2.2)
                        self.sulk(r.idx, 30, 3.0)
                        self.play("thud")
                        continue
                    f.update({"x": nx, "y": land, "vx": 0.0, "vy": 0.0, "thrown": False,
                              "mode": "land", "t": 0.6 if hard else 0.25})
                    if hard:
                        self.play("thud")
                    if hard and random.random() < 0.7:
                        self.chat(r.idx, random.choice(self.OUCH_LINES), 1.8)
                    elif thrown and land < self.ground_y - 30 * u and random.random() < 0.6:
                        self.chat(r.idx, random.choice(self.HIGH_LINES), 2.0)
                    elif thrown and random.random() < 0.4:
                        self.chat(r.idx, random.choice(self.NICE_LAND), 1.8)
                else:
                    f["x"], f["y"] = nx, ny
                continue

            if f["mode"] == "climb":
                ex, py = f["climb"]
                still = any(abs(p - py) <= 14 * u and a - 6 * u <= ex <= z + 6 * u
                            for a, z, p in self.platforms)
                if not still:
                    f.update({"mode": "fall", "vy": 0.0, "vx": 0.0})
                    continue
                for a, z, p in self.platforms:
                    if abs(p - py) <= 14 * u and a - 6 * u <= ex <= z + 6 * u:
                        py = p
                        f["climb"] = (ex, p)
                        break
                f["y"] -= 45 * u * dt
                f["anim"] += dt * 5
                if f["y"] <= py:
                    f.update({"y": py, "mode": "stretch", "t": 1.2})
                    f["x"] = ex
                continue

            if f["mode"] == "duo" and f.get("riding"):
                continue
            sup = self.support(f["x"], f["y"], 14 * u)
            if sup is None:
                f.update({"mode": "fall", "vy": 0.0,
                          "vx": f["dir"] * 30 * u if f["mode"] in ("walk", "jog", "go") else 0.0})
                continue
            f["y"] = sup[2]

            # 배경화면 모드에선 메인 드라이버도 키보드·마우스에 반응하지 않고 다른 애들처럼 알아서 지냄
            # (키보드·마우스를 따라 하는 건 집중 모드와 레이스에서만)
            if is_p and f["mode"] == "go":
                f["mode"], f["t"] = "idle", 1.0
            if is_p and f["mode"] in ("sit", "sleep") and f["t"] > 1000:
                f["t"] = random.uniform(3, 8)              # 예전 버전에서 남은 '입력 기다리며 앉기' 정리

            if f.get("act"):
                if f["mode"] != "idle" or f["held"]:
                    f.pop("act", None)
                else:
                    self.act_step(r, f, dt)
            if f["mode"] == "duo":
                continue
            if f["mode"] == "dizzy":
                f["t"] -= dt
                f["sway"] = f.get("sway", 0.0) - dt
                if f["sway"] <= 0:
                    f["sway"] = random.uniform(0.25, 0.6)
                    f["dir"] = random.choice([-1, 1])
                f["x"] = min(max(f["x"] + f["dir"] * 14 * u * dt, 10 * u), self.W - 10 * u)
                f["anim"] += dt * 2
                if f["chat_t"] <= 0 and random.random() < dt * 0.4:
                    self.chat(r.idx, random.choice(self.DIZZY_LINES), 1.8)
                if f["t"] <= 0:
                    f["mode"], f["t"] = "sit", 2.5
                    self.dizzy[r.idx] = 0.0
                    self.chat(r.idx, random.choice(["휴... 이제 좀 괜찮다", "살았다...", "다신 흔들지 마"]), 2.0)
                continue
            if self.special_modes(r, f, dt):
                continue
            f["t"] -= dt
            m = f["mode"]
            if m == "to_climb":
                ex, py = f["climb"]
                f["dir"] = 1 if ex >= f["x"] else -1
                step = 30 * u * dt
                if abs(ex - f["x"]) <= step:
                    f["x"] = ex
                    f["mode"] = "climb"
                else:
                    f["x"] += f["dir"] * step
                    f["anim"] += dt * 3
                if f["t"] <= 0:
                    self.next_behavior(f)
                continue
            if m in ("walk", "jog"):
                spd = (24 if m == "walk" else 62) * u
                f["x"] += f["dir"] * spd * dt
                f["anim"] += dt * (2.5 if m == "walk" else 7)
                if f["x"] < 10 * u:
                    f["dir"] = 1
                elif f["x"] > self.W - 10 * u:
                    f["dir"] = -1
            elif m == "sleep" and random.random() < dt * 0.8:
                self.spawn_text(f["x"] + f["dir"] * 6 * u, f["y"] - self.sh * 0.55, "z",
                                random.uniform(5, 15) * u, -25 * u, 2.0)
            if f["t"] <= 0:
                self.next_behavior(f)

        self.duo_step(dt)
        self.group_step(dt)
        if random.random() < dt * 0.05 and len(self.duos) < 2:
            self.start_duo()
        if random.random() < dt * 0.025 and not self.groups:
            self.start_group()
        self.talk_step(dt)

        # 수다 떨기
        if random.random() < dt * 0.5:
            grounded = [r for r in race.runners
                        if self.free[r.idx]["mode"] in ("idle", "walk", "look")
                        and not self.free[r.idx]["held"] and self.free[r.idx]["chat_t"] <= 0]
            random.shuffle(grounded)
            for a in grounded:
                for b in grounded:
                    fa, fb = self.free[a.idx], self.free[b.idx]
                    if a is b or abs(fa["y"] - fb["y"]) > 3 or not (12 * u < abs(fa["x"] - fb["x"]) < 60 * u):
                        continue
                    fa["dir"] = 1 if fb["x"] > fa["x"] else -1
                    fb["dir"] = -fa["dir"]
                    fa["mode"] = fb["mode"] = "chat"
                    fa["t"] = fb["t"] = 3.5
                    self.chat(a.idx, random.choice(self.CHAT_LINES), 2.2)
                    break
                else:
                    continue
                break

    # --- 컴퓨터 주인에게 말 걸기 / 혼잣말 ---
    def owner_line(self):
        h = time.localtime().tm_hour
        session_min = (self.race.t - getattr(self, "start_t", 0.0)) / 60.0
        recent_keys = len(self.race.key_times)
        pool = ["물 마셨어?", "허리 펴!", "오늘 커밋은 했어?", "에러 나면 나한테 말해 (못 고치지만)",
                "레이스 한 판 할래? 오른쪽 클릭!", "구경만 하지 말고 일해 ㅋㅋ", "화면 너무 가까이 보지 마",
                "오늘도 고생 많아", "우리 던지지 마... 아니 던져도 돼", "나 좀 창문 위에 올려줘",
                "헬멧 색 바꿔줄 수 있어?", "어깨 한번 돌려봐", "잠깐 눈 감고 쉬어", "너도 달리기 좀 해"]
        if 6 <= h < 11:
            pool += ["좋은 아침! 오늘도 달려보자", "아침 먹었어?", "잠 깼어? 기지개 한번 켜!",
                     "오늘 할 일 정리했어?", "아침 공기 좋다~", "출근(출석) 잘 했어?"]
        elif 11 <= h < 14:
            pool += ["점심 먹었어?", "밥 먹고 해!", "오늘 점심 뭐야?", "배꼽시계 울린다",
                     "점심 먹고 산책 어때?", "든든하게 먹어야 오후에 달리지"]
        elif 14 <= h < 18:
            pool += ["커피 한 잔 어때?", "오후엔 졸리지...", "간식 타임!", "눈 한번 감았다 떠봐",
                     "오후도 힘내자!", "잠깐 일어나서 걸어봐"]
        elif 18 <= h < 22:
            pool += ["저녁은 먹었어?", "오늘 하루 어땠어?", "오늘도 수고했어", "저녁 뭐 먹었어?",
                     "오늘 공부 많이 했네", "슬슬 마무리할 시간~"]
        elif h >= 22 or h < 2:
            pool += ["슬슬 잘 시간 아니야?", "내일도 할 거 많잖아", "오늘 할 일 다 했어?",
                     "야식은 참아...", "내일 알람 맞췄어?", "화면 밝기 좀 낮춰"]
        else:
            pool += ["이 시간까지 안 자고 뭐해...", "제발 자...", "새벽 감성이다", "벌써 새벽이야!",
                     "우리도 졸려...", "내일의 너한테 미안하지 않아?"]
        if recent_keys >= 6 and self.focus_on():
            pool += ["타자 소리 엄청나다 ㅋㅋ", "집중 모드 들어갔네!", "손가락 불나겠다"]
        if self.race.idle > 120 and self.focus_on():
            pool += ["어디 갔어...?", "심심해~", "돌아와~"]
        if session_min > 120:
            pool += ["2시간 넘었어! 눈 좀 쉬자", "진짜 좀 쉬어"]
        elif session_min > 60:
            pool += ["벌써 1시간째야. 스트레칭 한 번!"]
        return random.choice(pool)

    # --- 애정도 / 기분 / 관계 ---
    def did(self, idx):
        return self.drivers[idx]["id"]

    def aff(self, idx):
        return self.bond["aff"].setdefault(self.did(idx), 40 if idx == self.race.player_idx else 20)

    def add_aff(self, idx, dv):
        before = aff_tier(self.aff(idx))
        v = max(0.0, min(100.0, self.aff(idx) + dv))
        self.bond["aff"][self.did(idx)] = round(v, 2)
        after = aff_tier(v)
        if after > before and not self.racing_on:
            self.chat(idx, f"우리 이제 {AFF_TIERS[after][1]}야!", 2.4)
            self.hearts(idx, quiet=True)

    def hunger(self, idx):
        return self.bond["hunger"].setdefault(self.did(idx), 20.0)

    def md(self, idx):
        return self.mood.setdefault(idx, {"sulk": 0.0, "happy": 0.0, "heart_cd": 0.0, "hover": 0.0,
                                          "tickle_cd": 0.0})

    def mood_of(self, idx):
        m = self.md(idx)
        if m["sulk"] > 0:
            return "sulk"
        if self.hunger(idx) >= 70:
            return "hungry"
        if m["happy"] > 0:
            return "happy"
        if self.night and self.free.get(idx, {}).get("mode") not in ("go", "jog"):
            return "sleepy"
        return "normal"

    MOOD_MARK = {"sulk": " 흥", "hungry": " 꼬르륵", "happy": " ♪", "sleepy": " z", "normal": ""}
    MOOD_NAME = {"sulk": "삐짐", "hungry": "배고픔", "happy": "신남", "sleepy": "졸림", "normal": "보통"}

    def sulk(self, idx, sec, aff_loss):
        m = self.md(idx)
        resist = 0.5 if self.aff(idx) >= 80 else 1.0     # 베프는 덜 삐짐
        m["sulk"] = min(120.0, m["sulk"] + sec * resist)
        m["happy"] = 0.0
        self.add_aff(idx, -aff_loss * resist)

    def rel(self, a, b):
        return self.bond["rel"].setdefault(rel_key(self.did(a), self.did(b)), {"f": 0.0, "r": 0.0})

    def rel_add(self, a, b, f=0.0, r=0.0):
        if a == b:
            return
        x = self.rel(a, b)
        x["f"] = round(min(50.0, x["f"] + f), 2)
        x["r"] = round(min(50.0, x["r"] + r), 2)

    def relation(self, a, b):
        x = self.rel(a, b)
        if x["f"] >= 5 and x["r"] >= 3:
            return "both"
        if x["f"] >= 5:
            return "bestie"
        if x["r"] >= 3:
            return "rival"
        return None

    def play(self, name):
        if not self.bond.get("sound", True) or not self.sfx or name not in self.sfx:
            return
        now = time.perf_counter()
        if now - getattr(self, "_sfx_t", 0) < 0.07:
            return
        self._sfx_t = now
        try:
            import winsound
            winsound.PlaySound(self.sfx[name], winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
        except Exception:
            pass

    def talk_step(self, dt):
        self.owner_t -= dt
        self.solo_t -= dt
        calm = [r for r in self.race.runners
                if self.free[r.idx]["mode"] in ("idle", "look", "sit", "stretch", "walk")
                and not self.free[r.idx]["held"] and self.free[r.idx]["chat_t"] <= 0
                and self.md(r.idx)["sulk"] <= 0]
        if self.owner_t <= 0:
            rng = TALK_RANGES.get(self.settings["talk"])
            self.owner_t = random.uniform(*rng) if rng else 30.0
            pool = calm if rng else []
            if pool:
                r = random.choices(pool, weights=[1 + self.aff(x.idx) / 20 for x in pool])[0]
                f = self.free[r.idx]
                f["mode"], f["t"] = "wave", 4.0
                tier = aff_tier(self.aff(r.idx))
                if self.events and random.random() < 0.5:
                    key = random.choice(self.events)[0]
                    line = random.choice(EVENT_LINES.get(key, ["오늘 기분 좋다!"]))
                elif tier >= 3 and random.random() < 0.35:
                    line = random.choice(["보고 싶었어!", "오늘도 와줘서 고마워", "너랑 있으면 좋아",
                                          "우리 베프 맞지?", "나 너 좋아하는 거 알지?"])
                elif tier == 0 and random.random() < 0.4:
                    line = random.choice(["저기... 안녕", "...(쭈뼛쭈뼛)", "아직 좀 어색하다"])
                elif self.winter() and random.random() < 0.3:
                    line = random.choice(WINTER_OWNER)
                elif random.random() < 0.2:
                    line = random.choice(PHASE_LINES[self.phase[0]])
                else:
                    line = self.owner_line()
                self.chat(r.idx, line, 4.5, owner=True)
        if self.solo_t <= 0:
            rng = SOLO_RANGES.get(self.settings["solo"])
            self.solo_t = random.uniform(*rng) if rng else 30.0
            pool = [x for x in calm if self.free[x.idx]["chat_t"] <= 0] if rng else []
            if pool:
                r = random.choice(pool)
                f = self.free[r.idx]
                mood = self.mood_of(r.idx)
                if f["y"] < self.ground_y - 30 * self.ui:
                    line = random.choice(self.HIGH_LINES)
                elif mood == "hungry" and random.random() < 0.6:
                    line = random.choice(["배고파...", "꼬르륵", "간식 없나?", "밥 줘~"])
                elif mood == "happy" and random.random() < 0.5:
                    line = random.choice(["기분 최고!", "룰루~", "오늘 컨디션 좋다!"])
                elif mood == "sleepy" and random.random() < 0.4:
                    line = random.choice(["졸려...", "하암~", "개러지 가서 자고 싶다"])
                elif self.f1_st is not None and (f1l := self.f1_line()):
                    line = f1l                                  # 실제 F1 일정 기준 (방학엔 거의 이 얘기만)
                elif self.winter() and random.random() < 0.35:
                    line = random.choice(WINTER_SOLO)
                elif self.f1_st is None and random.random() < 0.25:
                    line = random.choice(PHASE_LINES[self.phase[0]])
                else:
                    line = random.choice(self.SOLO_LINES)
                self.chat(r.idx, line, 2.6)
        for r in self.race.runners:
            f = self.free[r.idx]
            if f["chat_t"] <= 0 and self.md(r.idx)["sulk"] > 0 and random.random() < dt * 0.08:
                self.chat(r.idx, random.choice(["흥!", "말 걸지 마", "나 삐졌어", "...(등 돌림)"]), 1.8)
                continue
            if f["chat_t"] <= 0 and random.random() < dt * 0.15:
                if f["mode"] == "climb":
                    self.chat(r.idx, random.choice(self.CLIMB_LINES), 1.8)
                elif f["mode"] == "sleep":
                    self.chat(r.idx, random.choice(self.SLEEP_LINES), 2.0)

    # --- 둘이서 하는 상호작용 ---
    DUO_KINDS = ["highfive", "catch", "bench", "rps", "piggy", "selfie"]
    GROUP_KINDS = [("tag", 40), ("race", 35), ("exercise", 25)]
    RPS = ["가위", "바위", "보"]
    BENCH_TALK = [
        ("오늘 레이스 어땠어?", "타이어가 다 녹았어"),
        ("너 헬멧 새로 했어?", "응 어때? ㅎㅎ"),
        ("다음 시즌 이적할 거야?", "오퍼 오면 생각해볼게"),
        ("저 사람 맨날 우리 던져", "그래도 재밌잖아 ㅋㅋ"),
        ("피트스톱 몇 초 나왔어?", "2.4초!"),
        ("비 오는 날 레이스 싫어", "나는 인터 타이어 좋던데"),
        ("배고프다", "피트 크루한테 간식 달라 하자"),
    ]

    def start_duo(self):
        race = self.race
        u = self.ui
        idle_modes = ("idle", "walk", "look", "sit", "stretch")
        cands = [r for r in race.runners
                 if (self.free[r.idx]["mode"] in idle_modes
                     or (r.idx == race.player_idx and self.free[r.idx]["mode"] == "go"))
                 and not self.free[r.idx]["held"] and self.md(r.idx)["sulk"] <= 0]
        pairs = []
        for i, a in enumerate(cands):
            for b in cands[i + 1:]:
                fa, fb = self.free[a.idx], self.free[b.idx]
                if abs(fa["y"] - fb["y"]) > 3 or abs(fa["x"] - fb["x"]) > 320 * u:
                    continue
                rl = self.relation(a.idx, b.idx)
                w = 4.0 if rl in ("bestie", "both") else 2.0 if rl == "rival" else 1.0
                if race.player_idx in (a.idx, b.idx):
                    w *= 3.0                        # 내 드라이버는 더 자주 끼게
                pairs.append(((a, b), w, rl))
        if pairs:
            (a, b), _w, rl = random.choices(pairs, weights=[p[1] for p in pairs])[0]
            pairs = [((a, b), rl)]
        for (a, b), rl in pairs:
            for _once in (0,):
                fa, fb = self.free[a.idx], self.free[b.idx]
                if rl == "rival":
                    kind = random.choice(["rps", "rps", "catch", "highfive"])
                elif rl in ("bestie", "both"):
                    kind = random.choice(["bench", "piggy", "highfive", "bench", "rps", "selfie"])
                else:
                    kind = random.choice(self.DUO_KINDS)
                if self.winter() and random.random() < 0.35 and abs(fa["y"] - self.ground_y) < 3:
                    kind = "snowman"
                sup = self.support(fa["x"], fa["y"], 14 * u)
                if sup is None:
                    return
                width = sup[1] - sup[0]
                if kind in ("chase", "sprint") and width < 260 * u:
                    kind = "highfive"
                if kind == "catch" and width < 110 * u:
                    kind = "bench"
                mid = (fa["x"] + fb["x"]) / 2
                mid = min(max(mid, sup[0] + 60 * u), sup[1] - 60 * u)
                d = {"kind": kind, "a": a.idx, "b": b.idx, "phase": "approach", "t": 0.0,
                     "mid": mid, "plat": sup, "n": 0}
                for f in (fa, fb):
                    f["mode"], f["t"], f["dpose"] = "duo", 99, ("stand", 0)
                d["rel"] = rl
                self.duos.append(d)
                if rl == "rival" and random.random() < 0.6:
                    self.chat(a.idx, random.choice(["이번엔 안 져", "라이벌 등장이네", "덤벼!"]), 1.8)
                elif rl in ("bestie", "both") and random.random() < 0.6:
                    self.chat(a.idx, random.choice(["역시 너밖에 없어", "단짝 왔다!", "우리 또 놀자~"]), 1.8)
                return

    def build_snowman(self, x, gy):
        c, u = self.c, self.ui
        items = []
        for rad, cy in ((9, 9), (6.5, 23), (4.5, 33)):
            items.append(c.create_oval(x - rad * u, gy - (cy + rad) * u, x + rad * u, gy - (cy - rad) * u,
                                       fill="#ffffff", outline="#c8d4e6"))
        for ex in (-1.6, 1.6):
            items.append(c.create_oval(x + (ex - 0.7) * u, gy - 35 * u, x + (ex + 0.7) * u, gy - 33.6 * u,
                                       fill="#15171d", outline=""))
        items.append(c.create_polygon(x, gy - 33 * u, x + 5 * u, gy - 32 * u, x, gy - 31 * u,
                                      fill="#ff7a00", outline=""))
        for b in (25, 21):
            items.append(c.create_oval(x - 0.8 * u, gy - (b + 0.8) * u, x + 0.8 * u, gy - (b - 0.8) * u,
                                       fill="#15171d", outline=""))
        sm = {"x": x, "gy": gy, "items": items}
        for it in items:                                   # 클릭하면 와장창
            c.tag_bind(it, "<ButtonPress-1>", lambda e, sm=sm: self.smash_snowman(sm))
        self.snowmen.append(sm)
        while len(self.snowmen) > 4:
            old = self.snowmen.pop(0)
            for it in old["items"]:
                c.delete(it)

    SMASH_SAD = ["내 눈사람!!", "으아앙 부서졌어", "누가 그랬어?!", "열심히 만들었는데...", "눈사람 살려내!"]
    SMASH_FUN = ["ㅋㅋㅋㅋ 와장창", "산산조각 났다 ㅋㅋ", "당근 날아갔어!", "다시 만들자!", "펀치 세다..."]

    def smash_snowman(self, sm):
        """눈사람 클릭 → 눈덩이가 사방으로 튀고 부서짐"""
        if sm not in self.snowmen:
            return
        c, u = self.c, self.ui
        x, gy = sm["x"], sm["gy"]
        for rad, cy in ((9, 9), (6.5, 23), (4.5, 33)):
            for _ in range(int(rad * 2.2)):
                self.spawn(x + random.uniform(-rad, rad) * u, gy - cy * u,
                           random.uniform(-140, 140) * u, random.uniform(-260, -60) * u,
                           random.uniform(0.5, 0.9), random.choice(["#ffffff", "#eef4ff", "#c8d4e6"]), 900)
        for col in ("#ff7a00", "#15171d", "#15171d"):     # 당근 코, 단추
            self.spawn(x, gy - 30 * u, random.uniform(-120, 120) * u, random.uniform(-280, -160) * u,
                       0.9, col, 900)
        for it in sm["items"]:
            c.delete(it)
        self.snowmen.remove(sm)
        self.play("thud")
        # 근처 애들 반응: 한 명은 속상, 나머지는 웃음
        near = sorted((abs(self.free[r.idx]["x"] - x), r.idx) for r in self.race.runners
                      if not self.free[r.idx]["held"] and abs(self.free[r.idx]["y"] - gy) < 40 * u
                      and abs(self.free[r.idx]["x"] - x) < 220 * u)
        for k, (_d, idx) in enumerate(near[:3]):
            if self.free[idx]["chat_t"] <= 0 or k == 0:
                self.chat(idx, random.choice(self.SMASH_SAD if k == 0 else self.SMASH_FUN), 2.2)

    def _walk_to(self, f, tx, speed, dt):
        if abs(tx - f["x"]) <= speed * dt:
            f["x"] = tx
            return True
        f["dir"] = 1 if tx > f["x"] else -1
        f["x"] += f["dir"] * speed * dt
        f["anim"] += dt * (3 + speed / (12 * self.ui))
        f["dpose"] = ("run", int(f["anim"]) % 4)
        return False

    def end_duo(self, d, extra=None):
        if not d.get("done"):
            self.rel_add(d["a"], d["b"], f=1.0)
            if d.get("wl"):
                self.rel_add(d["a"], d["b"], r=1.0)
                self.md(d[d["wl"][0]])["happy"] = 30.0
        for k in ("a", "b"):
            f = self.free[d[k]]
            if f["mode"] == "duo":
                f["mode"], f["t"] = (extra or {}).get(k, ("idle", 1.5))
            if f.get("riding"):
                f["riding"] = False
                if not f["held"]:
                    f.update({"mode": "fall", "vy": -260 * self.ui, "vx": f["dir"] * 50 * self.ui})
        if d.get("tire") is not None:
            self.c.delete(d["tire"])
            d["tire"] = None
        if d.get("ball") is not None:
            self.c.delete(d["ball"])
            d["ball"] = None
        d["done"] = True

    def duo_step(self, dt):
        u = self.ui
        t = self.race.t
        for d in self.duos:
            fa, fb = self.free[d["a"]], self.free[d["b"]]
            if fa["mode"] != "duo" or fb["mode"] != "duo" or fa["held"] or fb["held"]:
                self.end_duo(d)
                continue
            d["t"] += dt
            k, mid = d["kind"], d["mid"]
            gap = {"highfive": 9, "bench": 9, "catch": 45, "chase": 0, "sprint": 6, "snowman": 16,
                   "rps": 10, "exercise": 11, "piggy": 0, "selfie": 11}[k] * u

            if d["phase"] == "approach":
                if k == "chase":
                    d["phase"], d["t"] = "run", 0.0
                    self.chat(d["a"], random.choice(["잡아봐라~", "술래잡기 하자!", "너 술래!"]), 2.0)
                    continue
                if k in ("sprint", "piggy"):
                    ra = self._walk_to(fa, mid, 40 * u, dt)
                    rb = self._walk_to(fb, mid, 40 * u, dt)
                else:
                    left, right = (fa, fb) if fa["x"] <= fb["x"] else (fb, fa)
                    ra = self._walk_to(left, mid - gap, 40 * u, dt)
                    rb = self._walk_to(right, mid + gap, 40 * u, dt)
                if (ra and rb) or d["t"] > 12:
                    d["phase"], d["t"] = "act", 0.0
                    if k == "sprint":
                        d["sdir"] = 1 if d["plat"][1] - mid >= mid - d["plat"][0] else -1
                        d["goal"] = min(max(mid + d["sdir"] * 170 * u, d["plat"][0] + 10 * u),
                                        d["plat"][1] - 10 * u)
                        d["spd"] = {"a": random.uniform(70, 95) * u, "b": random.uniform(70, 95) * u}
                        fa["dir"] = fb["dir"] = d["sdir"]
                    elif k == "exercise":
                        fa["dir"] = fb["dir"] = random.choice([-1, 1])
                    elif k == "piggy":
                        a_, z_ = d["plat"][0] + 15 * u, d["plat"][1] - 15 * u
                        dirn = 1 if z_ - mid > mid - a_ else -1
                        d["goal"] = min(max(mid + dirn * random.uniform(80, 160) * u, a_), z_)
                        fa["dir"] = fb["dir"] = dirn
                        fb["riding"] = True
                        self.chat(d["b"], random.choice(["목마 태워줘!", "업어줘~"]), 1.8)
                    else:
                        left, right = (fa, fb) if fa["x"] <= fb["x"] else (fb, fa)
                        left["dir"], right["dir"] = 1, -1
                continue

            if k == "highfive":
                fa["dpose"] = fb["dpose"] = ("wave", 0) if d["t"] < 0.5 else ("stand", 0)
                if d["n"] == 0 and d["t"] >= 0.5:
                    d["n"] = 1
                    sx = (fa["x"] + fb["x"]) / 2
                    sy = fa["y"] - self.sh * 0.8
                    for _ in range(10):
                        self.spawn(sx, sy, random.uniform(-80, 80) * u, random.uniform(-120, -20) * u, 0.6,
                                   random.choice(["#ffe27a", "#ffffff", "#7fe0ff"]), 250)
                    self.chat(d["a"], random.choice(["하이파이브!", "나이스!", "Yeah!"]), 1.8)
                    self.chat(d["b"], random.choice(["짝!", "오예!", "굿굿"]), 1.8)
                if d["t"] > 2.0:
                    self.end_duo(d)

            elif k == "selfie":
                # 둘이 나란히 정면 보고 셀카
                tt = d["t"]
                fa["dpose"] = ("front_selfie", 0)
                fb["dpose"] = ("front", 0) if tt < 2.2 else ("front_cheer", 0) if tt < 3.4 else ("front", 0)
                if d["n"] == 0:
                    d["n"] = 1
                    self.chat(d["a"], random.choice(["셀카 찍자!", "우리 사진 한 장!", "여기 봐봐~"]), 1.6)
                elif d["n"] == 1 and tt > 1.6:
                    d["n"] = 2
                    self.chat(d["b"], random.choice(["브이!", "김치~", "잠깐 머리 좀..."]), 1.2)
                elif d["n"] == 2 and tt > 2.3:
                    d["n"] = 3
                    sx = (fa["x"] + fb["x"]) / 2
                    sy = fa["y"] - self.sh * 0.7
                    for _ in range(14):
                        self.spawn(sx, sy, random.uniform(-110, 110) * u, random.uniform(-110, 60) * u, 0.35,
                                   "#ffffff", 0)
                    self.spawn_text(sx, sy - 14 * u, "찰칵!", 0, -25 * u, 1.0)
                    self.play("pop")
                elif d["n"] == 3 and tt > 3.6:
                    d["n"] = 4
                    self.chat(d["a"], random.choice(["잘 나왔다!", "나 눈 감았어 ㅋㅋ", "프사 해야지"]), 1.8)
                    self.rel_add(d["a"], d["b"], f=1.0)
                if tt > 5.4:
                    self.end_duo(d)

            elif k == "bench":
                fa["dpose"] = fb["dpose"] = ("sit", 0)
                if d["n"] == 0:
                    d["talk"] = random.choice(self.BENCH_TALK)
                    d["n"] = 1
                    self.chat(d["a"], d["talk"][0], 2.6)
                elif d["n"] == 1 and d["t"] > 2.8:
                    d["n"] = 2
                    self.chat(d["b"], d["talk"][1], 2.6)
                elif d["n"] == 2 and d["t"] > 6.0:
                    d["n"] = 3
                    if random.random() < 0.5:
                        self.end_duo(d, {"a": ("sleep", random.uniform(8, 15)),
                                         "b": ("sleep", random.uniform(8, 15))})
                    else:
                        self.chat(d["a"], random.choice(["ㅋㅋㅋ", "그치", "가자!"]), 1.5)
                        self.end_duo(d)

            elif k == "catch":
                if d.get("tire") is None and d["n"] < 6:
                    comp = random.choice("SMHI")
                    d["tire"] = self.c.create_image(0, 0, image=self.tire_imgs[comp], anchor="s")
                    d["t"] = 0.0
                if d["n"] >= 6:
                    self.end_duo(d)
                    continue
                thrower, catcher = (fa, fb) if d["n"] % 2 == 0 else (fb, fa)
                p = min(1.0, d["t"] / 0.9)
                x = thrower["x"] + (catcher["x"] - thrower["x"]) * p
                y = thrower["y"] - self.sh * 0.6 - math.sin(p * math.pi) * 45 * u
                self.c.coords(d["tire"], x, y)
                self.c.tag_raise(d["tire"])
                thrower["dpose"] = ("wave", 0) if p < 0.3 else ("stand", 0)
                catcher["dpose"] = ("stretch", 0) if p > 0.6 else ("stand", 0)
                if p >= 1.0:
                    d["n"] += 1
                    d["t"] = 0.0
                    if random.random() < 0.15 and d["n"] < 6:
                        self.chat(d["b"] if catcher is fb else d["a"], random.choice(["놓쳤다!", "앗!"]), 1.4)
                        d["n"] = 6
                    elif d["n"] == 1:
                        self.chat(d["a"], random.choice(["받아!", "타이어 패스~"]), 1.5)
                if d["n"] >= 6 and d.get("tire") is not None:
                    self.c.delete(d["tire"])
                    d["tire"] = None

            elif k == "rps":
                if d["n"] == 0:
                    d["n"] = 1
                    self.chat(d["a"], "가위바위보!", 1.2)
                if d["n"] == 1:
                    fa["dpose"] = fb["dpose"] = ("wave", int(d["t"] * 6) % 2)
                    if d["t"] >= 1.2:
                        d["ca"], d["cb"] = random.choice(self.RPS), random.choice(self.RPS)
                        self.chat(d["a"], d["ca"], 1.4)
                        self.chat(d["b"], d["cb"], 1.4)
                        d["n"] = 2
                elif d["n"] == 2:
                    fa["dpose"] = fb["dpose"] = ("stand", 0)
                    if d["t"] >= 2.6:
                        ca, cb = d["ca"], d["cb"]
                        if ca == cb:
                            if not d.get("redo"):
                                d["redo"] = True
                                d["n"], d["t"] = 0, 0.0
                                self.chat(d["b"], "비겼다! 한 번 더", 1.2)
                                continue
                            self.chat(d["a"], "또 비겼어 ㅋㅋ", 1.8)
                            self.end_duo(d)
                            continue
                        beats = {"가위": "보", "바위": "가위", "보": "바위"}
                        w, l = ("a", "b") if beats[ca] == cb else ("b", "a")
                        d["wl"], d["n"] = (w, l), 3
                        self.chat(d[w], random.choice(["이겼다!", "아싸!", "나 천재?"]), 1.8)
                        self.chat(d[l], random.choice(["으악 졌다", "삼세판 해!", "억울해"]), 1.8)
                elif d["n"] == 3:
                    w, l = d["wl"]
                    self.free[d[w]]["dpose"] = ("celebrate", int(t * 3) % 2)
                    self.free[d[l]]["dpose"] = ("sit", 0)
                    if d["t"] > 4.8:
                        self.end_duo(d)

            elif k == "exercise":
                if d["n"] == 0:
                    d["n"] = 1
                    self.chat(d["a"], random.choice(["같이 체조하자!", "몸풀기 시작~"]), 1.6)
                tt = d["t"]
                if tt < 2.2:
                    pose = ("stretch", int(tt * 2) % 2)
                    if d["n"] == 1 and tt > 0.8:
                        d["n"] = 2
                        self.chat(d["b"], "하나 둘!", 1.0)
                elif tt < 5.0:
                    pose = ("jump", int(tt * 2.5) % 2)
                    if d["n"] == 2:
                        d["n"] = 3
                        self.chat(d["a"], "점프! 점프!", 1.2)
                elif tt < 6.0:
                    pose = ("crouch", 0)
                else:
                    pose = ("stand", 0)
                    if d["n"] == 3:
                        d["n"] = 4
                        self.chat(d["a"], "개운하다!", 1.6)
                        self.chat(d["b"], random.choice(["땀난다", "좋았어!"]), 1.6)
                    if tt > 7.2:
                        self.end_duo(d)
                        continue
                fa["dpose"] = fb["dpose"] = pose

            elif k == "snowman":
                fa["dpose"] = fb["dpose"] = ("crouch", 0) if int(d["t"] * 3) % 2 else ("stand", 0)
                cx, gy = (fa["x"] + fb["x"]) / 2, fa["y"]
                if d.get("ball") is None and d["n"] == 0:
                    d["ball"] = self.c.create_oval(0, 0, 0, 0, fill="#ffffff", outline="#c8d4e6")
                    self.chat(d["a"], random.choice(["눈사람 만들자!", "영차 영차"]), 1.6)
                if d["n"] == 0:
                    rad = (2 + 7 * min(1.0, d["t"] / 4.0)) * u
                    self.c.coords(d["ball"], cx - rad, gy - 2 * rad, cx + rad, gy)
                    self.c.tag_raise(d["ball"])
                    if d["t"] > 4.0:
                        self.c.delete(d["ball"])
                        d["ball"] = None
                        self.build_snowman(cx, gy)
                        self.chat(d["a"], "완성!", 1.6)
                        self.chat(d["b"], random.choice(["눈사람이다!", "귀엽다 ㅋㅋ", "이름 지어주자"]), 1.6)
                        d["n"], d["t"] = 1, 0.0
                elif d["t"] > 2.0:
                    self.end_duo(d)

            elif k == "piggy":
                carrier, rider = fa, fb
                arrived = self._walk_to(carrier, d["goal"], 22 * u, dt)
                if arrived:
                    carrier["dpose"] = ("stand", 0)
                rider["dir"] = carrier["dir"]
                rider["x"] = carrier["x"]
                rider["y"] = carrier["y"] - self.sh * 0.55 + (2 * u if int(carrier["anim"]) % 2 else 0)
                rider["dpose"] = ("sit", 0)
                if d["n"] == 0 and d["t"] > 1.2:
                    d["n"] = 1
                    self.chat(d["b"], random.choice(["신난다~", "높다 높아!", "출발!"]), 1.8)
                elif d["n"] == 1 and d["t"] > 3.2:
                    d["n"] = 2
                    self.chat(d["a"], random.choice(["무거워...", "허리야...", "다음엔 네가 태워줘"]), 1.8)
                if (arrived and d["t"] > 4.0) or d["t"] > 9:
                    self.end_duo(d)

            elif k == "chase":
                chaser, runner = (fa, fb) if d["n"] % 2 == 0 else (fb, fa)
                a_, z_ = d["plat"][0] + 15 * u, d["plat"][1] - 15 * u
                away = 1 if runner["x"] >= chaser["x"] else -1
                if runner["x"] <= a_ + 5 * u:
                    away = 1
                elif runner["x"] >= z_ - 5 * u:
                    away = -1
                runner["dir"] = away
                runner["x"] = min(max(runner["x"] + away * 64 * u * dt, a_), z_)
                runner["anim"] += dt * 8
                runner["dpose"] = ("run", int(runner["anim"]) % 4)
                self._walk_to(chaser, runner["x"], 74 * u, dt)
                if abs(chaser["x"] - runner["x"]) < 12 * u and d["t"] > 0.8:
                    d["n"] += 1
                    d["t"] = 0.0
                    self.chat(d["a"] if chaser is fa else d["b"], random.choice(["잡았다!", "터치!", "너 술래~"]), 1.5)
                    runner["x"] = min(max(runner["x"] + away * 30 * u, a_), z_)
                if d["n"] >= 3 or (d["t"] > 8 and d["n"] >= 1) or d["t"] > 14:
                    self.end_duo(d, {"a": ("idle", 2.0), "b": ("idle", 2.0)})
                    self.chat(d["b"], random.choice(["헥헥...", "숨차...", "다음에 또 하자"]), 2.0)

            elif k == "sprint":
                if d["n"] == 0:
                    fa["dpose"] = fb["dpose"] = ("crouch", 0)
                    count = ["3", "2", "1", "GO!"]
                    step = int(d["t"] / 0.7)
                    if step < 4 and d.get("said") != step:
                        d["said"] = step
                        self.chat(d["a"], count[step], 0.7)
                    if d["t"] > 2.8:
                        d["n"], d["t"] = 1, 0.0
                    continue
                if d["n"] == 1:
                    done = []
                    for key, f in (("a", fa), ("b", fb)):
                        if abs(d["goal"] - f["x"]) > 1:
                            arrived = self._walk_to(f, d["goal"], d["spd"][key], dt)
                            if arrived:
                                done.append(key)
                        else:
                            f["dpose"] = ("stand", 0)
                    for key in done:
                        if "winner" not in d:
                            d["winner"] = key
                    if "winner" in d and all(abs(d["goal"] - f["x"]) <= 1 for f in (fa, fb)):
                        d["n"], d["t"] = 2, 0.0
                        w = d["winner"]
                        l = "b" if w == "a" else "a"
                        self.chat(d[w], random.choice(["이겼다!", "P1!", "내가 더 빠르지?"]), 2.4)
                        self.chat(d[l], random.choice(["졌다...", "다시 해!", "타이어 탓이야"]), 2.4)
                        d["wl"] = (w, l)
                    if d["t"] > 10:
                        self.end_duo(d)
                    continue
                w, l = d["wl"]
                self.free[d[w]]["dpose"] = ("celebrate", int(t * 3) % 2)
                self.free[d[l]]["dpose"] = ("sit", 0)
                if d["t"] > 2.5:
                    self.end_duo(d)
        self.duos = [d for d in self.duos if not d.get("done")]

    # --- 여럿이 하는 놀이 (2명 ~ 전원) ---
    def start_group(self):
        race, u = self.race, self.ui
        calm = ("idle", "walk", "look", "sit", "stretch", "jog", "wave", "sleep")
        elig = [r.idx for r in race.runners
                if (self.free[r.idx]["mode"] in calm
                    or (r.idx == race.player_idx and self.free[r.idx]["mode"] == "go"))
                and not self.free[r.idx]["held"]]
        # 같은 발판에 있는 애들끼리 묶기
        groups = {}
        for i in elig:
            f = self.free[i]
            sup = self.support(f["x"], f["y"], 14 * u)
            if sup is not None:
                groups.setdefault(sup, []).append(i)
        groups = [(p, m) for p, m in groups.items() if len(m) >= 2]
        if not groups:
            return
        plat, pool = random.choice(groups)
        width = plat[1] - plat[0]
        gk = list(self.GROUP_KINDS) + ([("snowfight", 45)] if self.winter() else [])
        kinds = [(k, w) for k, w in gk
                 if (k != "race" or width >= 280 * u) and (k != "tag" or width >= 260 * u)
                 and (k != "snowfight" or width >= 200 * u)]
        if not kinds:
            return
        tot = sum(w for _, w in kinds)
        roll = random.uniform(0, tot)
        for kind, w in kinds:
            roll -= w
            if roll <= 0:
                break
        n = random.randint(2, len(pool))
        if kind == "exercise":
            n = min(n, max(2, int(width // (24 * u))))
        members = random.sample(pool, n)
        P = self.race.player_idx
        if P in pool and P not in members and random.random() < 0.7:
            members[-1] = P                     # 내 드라이버도 자주 초대
        g = {"kind": kind, "m": members, "plat": plat, "t": 0.0, "n": 0}
        for i in members:
            if self.free[i]["mode"] == "sleep":
                self.chat(i, random.choice(["어? 나도 할래!", "음냐... 뭐야 뭐야", "깼어!"]), 1.6)
        for i in members:
            f = self.free[i]
            f["mode"], f["t"], f["dpose"] = "duo", 99, ("stand", 0)
        a_, z_ = plat[0] + 15 * u, plat[1] - 15 * u
        if kind == "tag":
            g["it"] = random.choice(members)
            g["freeze"] = 2.0
            # 놀이 구역: 모인 자리 근처 (화면 끝까지 도망가지 않게)
            mid = sum(self.free[i]["x"] for i in members) / n
            half = max(210 * u, (z_ - a_) * 0.36)    # 바닥이면 화면의 70%쯤
            lo_, hi_ = max(a_, mid - half), min(z_, mid + half)
            if hi_ - lo_ < 2 * half:                 # 벽 쪽이면 반대쪽으로 넓힘
                lo_, hi_ = max(a_, hi_ - 2 * half), min(z_, lo_ + 2 * half)
            g["area"] = (lo_, hi_)
            g["esc"] = {}
            self.chat(g["it"], random.choice(["내가 술래! 셋 세고 간다~", "술래잡기 할 사람 여기 붙어라!"]), 2.2)
        elif kind == "race":
            mid = sum(self.free[i]["x"] for i in members) / n
            dirn = 1 if z_ - mid > mid - a_ else -1
            start = min(max(mid, a_ + 10 * u), z_ - 10 * u)
            g["dir"] = dirn
            g["start"] = start
            g["goal"] = min(max(start + dirn * random.uniform(200, 320) * u, a_), z_)
            g["spd"] = {i: random.uniform(65, 98) * u for i in members}
            g["order"] = []
            self.chat(members[0], random.choice(["달리기 시합하자!", f"{n}명 레이스 간다!"]), 2.0)
        elif kind == "snowfight":
            mid = sum(self.free[i]["x"] for i in members) / n
            span = min(z_ - a_, max(120 * u, (n - 1) * 45 * u))
            left = min(max(mid - span / 2, a_), z_ - span)
            order = sorted(members, key=lambda i: self.free[i]["x"])
            g["spots"] = {i: left + k * span / max(1, n - 1) for k, i in enumerate(order)}
            g["cool"] = {i: random.uniform(1.0, 2.5) for i in members}
            g["balls"] = []
            g["hits"] = 0
            self.chat(members[0], random.choice(["눈싸움이다!", "받아라 눈덩이~"]), 2.0)
        else:
            mid = sum(self.free[i]["x"] for i in members) / n
            span = (n - 1) * 24 * u
            left = min(max(mid - span / 2, a_), z_ - span)
            g["spots"] = {i: left + k * 24 * u for k, i in enumerate(sorted(members, key=lambda i: self.free[i]["x"]))}
            g["dir"] = random.choice([-1, 1])
            self.chat(members[0], random.choice(["다 같이 체조하자!", "몸풀기 시간~"]), 2.0)
        self.groups.append(g)

    def end_group(self, g, mode=("idle", 1.5)):
        for b in g.get("balls", []):
            try:
                self.c.delete(b["item"])
            except Exception:
                pass
        g["balls"] = []
        if not g.get("done"):
            m = g["m"]
            for i in range(len(m)):
                for j in range(i + 1, len(m)):
                    self.rel_add(m[i], m[j], f=0.4)
            order = g.get("order") or []
            if len(order) >= 2:
                self.rel_add(order[0], order[1], r=1.0)
                self.md(order[0])["happy"] = 40.0
        for i in g["m"]:
            f = self.free[i]
            if f["mode"] == "duo":
                f["mode"], f["t"] = mode[0], mode[1] + random.uniform(0, 1)
        g["done"] = True

    def group_step(self, dt):
        u, t = self.ui, self.race.t
        for g in self.groups:
            # 누가 집혀 가거나 떨어지면 빠짐
            g["m"] = [i for i in g["m"] if self.free[i]["mode"] == "duo" and not self.free[i]["held"]]
            if len(g["m"]) < 2:
                self.end_group(g)
                continue
            g["t"] += dt
            m = g["m"]
            F = {i: self.free[i] for i in m}
            a_, z_ = g["plat"][0] + 15 * u, g["plat"][1] - 15 * u

            if g["kind"] == "tag":
                it = g["it"] if g["it"] in F else random.choice(m)
                g["it"] = it
                fi = F[it]
                g["freeze"] = max(0.0, g["freeze"] - dt)
                g["tb"] = max(0.0, g.get("tb", 0.0) - dt)
                lo_, hi_ = g.get("area", (a_, z_))
                center = (lo_ + hi_) / 2
                esc = g.setdefault("esc", {})
                for i in m:
                    if i == it:
                        esc.pop(i, None)
                        continue
                    f = F[i]
                    dist = f["x"] - fi["x"]
                    if i in esc:
                        # 술래 옆을 빠져나가는 중 (술래보다 빠름)
                        goal, _safe = esc[i]
                        if self._walk_to(f, goal, 92 * u, dt):
                            esc.pop(i, None)
                            g.setdefault("cornered", set()).discard(i)
                        continue
                    if abs(dist) < 160 * u or g["freeze"] > 0:
                        away = 1 if dist >= 0 else -1
                        cornered = (away < 0 and f["x"] <= lo_ + 2 * u) or (away > 0 and f["x"] >= hi_ - 2 * u)
                        if cornered:
                            f["dir"] = -away
                            f["dpose"] = ("crouch", 0)
                            if i not in g.setdefault("cornered", set()):
                                g["cornered"].add(i)
                                self.chat(i, random.choice(["막다른 길!", "으악 막혔다", "오지 마~"]), 1.4)
                            # 술래가 다가오면 옆으로 빠져나가기 시도
                            if g["freeze"] <= 0 and abs(dist) < 70 * u:
                                goal = min(max(fi["x"] - away * random.uniform(110, 170) * u, lo_), hi_)
                                safe = random.random() < 0.6
                                esc[i] = (goal, safe)
                                self.chat(i, random.choice(["빈틈이다!", "메롱~", "옆으로 슝!"]), 1.2)
                        else:
                            g.setdefault("cornered", set()).discard(i)
                            f["dir"] = away
                            f["x"] = min(max(f["x"] + away * 60 * u * dt, lo_), hi_)
                            f["anim"] += dt * 8
                            f["dpose"] = ("run", int(f["anim"]) % 4)
                    elif abs(f["x"] - center) > 70 * u:
                        # 안 쫓길 땐 슬금슬금 가운데로 (벽에만 붙어 있지 않게)
                        self._walk_to(f, center + (i % 3 - 1) * 30 * u, 28 * u, dt)
                    else:
                        f["dpose"] = ("stand_look", 0) if int(t + i) % 2 else ("stand", 0)
                if g["freeze"] > 0:
                    fi["dpose"] = ("crouch", 0)
                    continue
                cands = [i for i in m if i != it and not (g["tb"] > 0 and i == g.get("last_it"))
                         and not (i in g.get("esc", {}) and g["esc"][i][1])]
                if not cands:
                    cands = [i for i in m if i != it]
                # 목표를 너무 자주 바꾸지 않게 (지금 쫓는 애가 많이 멀어지지 않으면 유지)
                cur = g.get("target")
                best = min(cands, key=lambda i: abs(F[i]["x"] - fi["x"]))
                if cur in cands and abs(F[cur]["x"] - fi["x"]) < abs(F[best]["x"] - fi["x"]) + 40 * u:
                    best = cur
                g["target"] = target = best
                self._walk_to(fi, F[target]["x"], 72 * u, dt)
                if abs(F[target]["x"] - fi["x"]) < 12 * u:
                    self.chat(it, random.choice(["잡았다!", "터치!", "너 술래~"]), 1.4)
                    self.chat(target, random.choice(["으악!", "아 억울해", "다음엔 안 잡혀"]), 1.4)
                    g["last_it"], g["tb"] = it, 3.0
                    g["it"], g["freeze"], g["target"] = target, 1.0, None
                    g.get("cornered", set()).discard(target)
                    g["n"] += 1
                    g.get("esc", {}).pop(target, None)
                    lo_, hi_ = g.get("area", (a_, z_))
                    fi["x"] = min(max(fi["x"] + (1 if fi["x"] >= F[target]["x"] else -1) * 25 * u, lo_), hi_)
                if g["t"] > 16 + 3 * len(m) or g["n"] >= 2 + len(m):
                    for i in m:
                        if random.random() < 0.5:
                            self.chat(i, random.choice(["헥헥...", "숨차...", "재밌었다!", "또 하자"]), 2.0)
                    self.end_group(g, ("idle", 2.0))

            elif g["kind"] == "race":
                if g["n"] == 0:      # 출발선으로
                    done = True
                    for k, i in enumerate(m):
                        ok = self._walk_to(F[i], g["start"] + k * 3 * u * -g["dir"], 45 * u, dt)
                        if ok:
                            F[i]["dir"] = g["dir"]
                            F[i]["dpose"] = ("stand", 0)
                        done = done and ok
                    if done or g["t"] > 12:
                        g["n"], g["t"] = 1, 0.0
                elif g["n"] == 1:    # 3, 2, 1, GO
                    for i in m:
                        F[i]["dir"], F[i]["dpose"] = g["dir"], ("crouch", 0)
                    step = int(g["t"] / 0.7)
                    if step < 4 and g.get("said") != step:
                        g["said"] = step
                        self.chat(m[0], ["3", "2", "1", "GO!"][step], 0.7)
                    if g["t"] > 2.8:
                        g["n"], g["t"] = 2, 0.0
                elif g["n"] == 2:    # 달리기
                    for i in m:
                        f = F[i]
                        if i in g["order"]:
                            f["dpose"] = ("stand", 0)
                            continue
                        if self._walk_to(f, g["goal"], g["spd"][i] * random.uniform(0.9, 1.1), dt):
                            g["order"].append(i)
                            f["dir"] = g["dir"]
                            place = len(g["order"])
                            self.chat(i, {1: random.choice(["1등!", "P1!", "내가 제일 빨라!"]),
                                          2: "2등!", 3: "3등!"}.get(place, random.choice(["졌다...", "타이어 탓이야", "아깝다"])), 2.2)
                    if len(g["order"]) == len(m) or g["t"] > 12:
                        g["n"], g["t"] = 3, 0.0
                else:                # 결과
                    for p, i in enumerate(g["order"]):
                        if i not in F:                  # 도중에 집혀 나간 애는 건너뜀
                            continue
                        F[i]["dpose"] = ("celebrate", int(t * 3) % 2) if p == 0 else \
                                        ("wave", int(t * 3) % 2) if p < 3 else ("sit", 0)
                    if g["t"] > 3.0:
                        self.end_group(g)

            elif g["kind"] == "snowfight":
                if g["n"] == 0:
                    done = True
                    for i in m:
                        done = self._walk_to(F[i], g["spots"][i], 50 * u, dt) and done
                    if done or g["t"] > 10:
                        g["n"], g["t"] = 1, 0.0
                    continue
                for i in m:
                    f = F[i]
                    if f.get("dpose", ("",))[0] not in ("wave", "crouch") or random.random() < dt * 2:
                        f["dpose"] = ("stand", 0)
                    g["cool"][i] = g["cool"].get(i, 1.5) - dt
                    if g["cool"][i] <= 0:
                        g["cool"][i] = random.uniform(0.9, 2.2)
                        tgt = random.choice([j for j in m if j != i])
                        f["dir"] = 1 if F[tgt]["x"] > f["x"] else -1
                        f["dpose"] = ("wave", 0)
                        item = self.c.create_oval(0, 0, 0, 0, fill="#ffffff", outline="#c8d4e6")
                        g["balls"].append({"item": item, "from": i, "to": tgt, "t": 0.0,
                                           "x0": f["x"], "y0": f["y"] - self.sh * 0.6})
                for b in g["balls"]:
                    b["t"] += dt
                    p = min(1.0, b["t"] / 0.7)
                    tf = F.get(b["to"])
                    x1 = tf["x"] if tf else b["x0"]
                    y1 = (tf["y"] - self.sh * 0.5) if tf else b["y0"]
                    bx = b["x0"] + (x1 - b["x0"]) * p
                    by = b["y0"] + (y1 - b["y0"]) * p - math.sin(p * math.pi) * 40 * u
                    rr = 2.5 * u
                    self.c.coords(b["item"], bx - rr, by - rr, bx + rr, by + rr)
                    self.c.tag_raise(b["item"])
                    if p >= 1.0:
                        b["done"] = True
                        self.c.delete(b["item"])
                        if tf and random.random() < 0.75:
                            g["hits"] += 1
                            tf["dpose"] = ("crouch", 0)
                            for _ in range(5):
                                self.spawn(bx, by, random.uniform(-60, 60) * u, random.uniform(-80, -10) * u,
                                           0.5, "#ffffff", 300)
                            if random.random() < 0.5:
                                self.chat(b["to"], random.choice(["차가워!", "으악!", "복수한다!", "맞았다 ㅠ"]), 1.2)
                g["balls"] = [b for b in g["balls"] if not b.get("done")]
                if g["t"] > 14:
                    for b in g["balls"]:
                        self.c.delete(b["item"])
                    g["balls"] = []
                    self.chat(m[0], random.choice(["재밌었다!", "손 꽁꽁 얼었어", "개러지 가서 몸 녹이자"]), 2.0)
                    self.end_group(g)
                    continue

            else:                    # 다 같이 체조
                if g["n"] == 0:
                    done = True
                    for i in m:
                        ok = self._walk_to(F[i], g["spots"][i], 40 * u, dt)
                        if ok:
                            F[i]["dir"], F[i]["dpose"] = g["dir"], ("stand", 0)
                        done = done and ok
                    if done or g["t"] > 12:
                        g["n"], g["t"] = 1, 0.0
                        self.chat(m[0], "하나 둘!", 1.0)
                    continue
                tt = g["t"]
                if tt < 2.4:
                    pose = ("stretch", int(tt * 2) % 2)
                elif tt < 5.2:
                    pose = ("jump", int(tt * 2.5) % 2)
                    if g["n"] == 1:
                        g["n"] = 2
                        self.chat(m[-1], "점프! 점프!", 1.2)
                elif tt < 6.2:
                    pose = ("crouch", 0)
                else:
                    pose = ("stand", 0)
                    if g["n"] == 2:
                        g["n"] = 3
                        for i in random.sample(m, min(3, len(m))):
                            self.chat(i, random.choice(["개운하다!", "땀난다", "좋았어!", "내일도 하자"]), 1.8)
                    if tt > 7.4:
                        self.end_group(g)
                        continue
                for i in m:
                    F[i]["dir"], F[i]["dpose"] = g["dir"], pose
        self.groups = [g for g in self.groups if not g.get("done")]

    # --- 기분 / 배고픔 / 애정도 시간 흐름 ---
    def garage_guard(self):
        if self.settings["garage"]:
            return
        for r in self.race.runners:
            f = self.free[r.idx]
            if f["mode"] == "home":
                f["stay"] = False
                self.leave_garage(r.idx, call=True)
            elif f["mode"] == "go_home":
                f["mode"], f["t"] = "idle", 1.0

    def clean_step(self, dt):
        self.garage_guard()
        if not getattr(self, "clean_mode", False):
            return
        self.clean_t -= dt
        if self.clean_t <= 0:
            for r in self.race.runners:
                f = self.free[r.idx]
                if f.get("stay") and f["mode"] != "home" and not f["held"]:
                    self.enter_garage(r.idx)
                    f["x"], f["y"] = self.garage_x, float(self.ground_y)
            self.clean_t = 9999

    def bond_step(self, dt):
        for r in self.race.runners:
            m = self.md(r.idx)
            for k in ("sulk", "happy", "heart_cd", "tickle_cd"):
                m[k] = max(0.0, m[k] - dt)
            hid = self.did(r.idx)
            self.bond["hunger"][hid] = min(100.0, self.hunger(r.idx) + dt / 40.0)
        self.aff_tick = getattr(self, "aff_tick", 0.0) + dt
        if self.aff_tick >= 600:            # 같이 있는 시간만큼 조금씩 친해짐
            self.aff_tick = 0.0
            for r in self.race.runners:
                self.add_aff(r.idx, 1.0)
        # 기념일 / 시즌 확인 (1분마다)
        self.event_check_t = getattr(self, "event_check_t", 0.0) - dt
        if self.event_check_t <= 0:
            self.event_check_t = 60.0
            today = datetime.date.today()
            self.events = events_today(today, self.bond)
            self.phase = season_phase(today)
            stamp = today.isoformat() + "|" + ",".join(k for k, _ in self.events)
            if self.events and self.bond.get("celebrated") != stamp:
                self.bond["celebrated"] = stamp
                self.party_t = 3.0          # 잠깐 뒤에 다 같이 축하
                self.persist()              # 바로 저장: 껐다 켜도 같은 날 파티가 또 터지지 않게
            # 1분마다 자동 저장 (창을 그냥 닫거나 꺼져도 애정도·배고픔·기념일 기록이 남게)
            self.persist()
        if getattr(self, "party_t", 0) > 0:
            self.party_t -= dt
            if self.party_t <= 0:
                self.start_party()
        if self.events:
            self.confetti_t = getattr(self, "confetti_t", 20.0) - dt
            if self.confetti_t <= 0:
                self.confetti_t = random.uniform(120, 240)     # 기념일 꽃가루는 2~4분에 한 번만
                self.confetti(18)

    def start_party(self):
        if not self.events:
            return
        key, name = self.events[0]
        self.notify(f"★ 오늘은 {name}! 다 같이 축하하는 날")   # 무슨 날인지 화면에 알려줌
        for r in self.race.runners:
            f = self.free[r.idx]
            if f["held"] or f.get("stay") or f["mode"] in ("fall", "jump", "climb", "home", "duo"):
                continue
            f["mode"], f["t"] = "party", 4.5
            if random.random() < 0.6:
                self.chat(r.idx, random.choice(EVENT_LINES.get(key, ["축하해!"])), 3.0)
        self.confetti(40)
        self.play("fanfare")

    def confetti(self, n):
        u = self.ui
        xs = [self.free[r.idx]["x"] for r in self.race.runners if self.free[r.idx]["mode"] != "home"] or [self.W / 2]
        for _ in range(n):
            x = random.choice(xs) + random.uniform(-80, 80) * u
            self.spawn(x, self.ground_y - random.uniform(140, 260) * u, random.uniform(-40, 40) * u,
                       random.uniform(-30, 30) * u, random.uniform(1.6, 2.6),
                       random.choice(["#ff4f8b", "#ffd400", "#38b6ff", "#9be000", "#ffffff", "#b9a3ff"]), 120)

    def night_hours(self):
        h = time.localtime().tm_hour
        return h >= 22 or h < 7

    # --- 커서 ---
    def read_cursor(self):
        if IS_WIN:
            try:
                cx, cy = cursor_pos()
                self.cur = (cx - self.left, cy - self.top)
            except Exception:
                self.cur = None
        else:
            m = getattr(self, "_mx", None)
            self.cur = (m[0] - self.left, m[1] - self.top) if m else None

    # --- 특수 행동: 커서 반응 / 따라가기 / 간식 / 개러지 / 파티 ---
    def snack_in_reach(self, f):
        u = self.ui
        for sn in self.snacks:
            if sn["landed"] and not sn.get("gone") and abs(sn["y"] - f["y"]) < 4 and abs(sn["x"] - f["x"]) < 600 * u:
                return True
        return False

    def special_modes(self, r, f, dt):
        u = self.ui
        idx = r.idx
        m = f["mode"]
        if m == "go" and self.snack_in_reach(f):
            f["mode"] = m = "idle"
        mood = self.mood_of(idx)
        if m == "party":
            f["t"] -= dt
            if f["t"] <= 0:
                f["mode"], f["t"] = "idle", 1.5
            return True
        if m in ("watch", "carry"):
            f["t"] -= dt
            if m == "carry":
                tx = self.cake["x"] if self.cake else f["x"]
                if self._walk_to(f, tx, 55 * u, dt) and self.cake:
                    self.cake["phase"], self.cake["t"] = "party", 0.0
                    f["mode"], f["t"] = "idle", 1.0
                if f["t"] <= 0:
                    f["mode"], f["t"] = "idle", 1.0
                return True
            if abs(f["x"] - f["wx"]) > 2 * u:
                self._walk_to(f, f["wx"], 70 * u, dt)
            else:
                f["dir"] = 1 if f["wface"] > f["x"] else -1
                if f.get("wlines") and f["chat_t"] <= 0 and random.random() < dt * 0.04:
                    self.chat(idx, random.choice(f["wlines"]), 2.2)
            ended = f.get("wlive") and not (self.f1_st and self.f1_st["kind"] == "live")
            if f["t"] <= 0 or ended:
                f["mode"], f["t"] = "idle", 1.5
            return True
        if m == "react":
            f["t"] -= dt
            if f.get("rx") is not None:
                f["dir"] = 1 if f["rx"] > f["x"] else -1
            if f["t"] <= 0:
                f["mode"], f["t"] = "idle", 1.5
            return True
        if m == "slip":
            f["t"] -= dt
            if f["t"] > 0.9:
                f["x"] = min(max(f["x"] + f["dir"] * 70 * u * dt, 10 * u), self.W - 10 * u)
            if f["t"] <= 0:
                f["mode"], f["t"] = "idle", 1.0
            return True
        if m in ("walk", "jog") and self.winter() and random.random() < dt * 0.008:
            f["mode"], f["t"] = "slip", 1.6
            self.chat(idx, random.choice(["으악 미끄러워!", "꽈당!", "빙판 조심..."]), 1.6)
            return True
        if m == "eat":
            f["t"] -= dt
            if random.random() < dt * 8:
                self.spawn(f["x"] + f["dir"] * 6 * u, f["y"] - self.sh * 0.35, random.uniform(-30, 30) * u,
                           random.uniform(-60, -20) * u, 0.4, "#d9a35b", 300)
            if f["t"] <= 0:
                f["mode"], f["t"] = "idle", 2.0
                self.chat(idx, random.choice(["맛있다!", "배부르다~", "고마워 ♥", "또 줘!"]), 2.0)
            return True
        if m == "to_snack":
            sn = f.get("snack")
            if sn is None or sn.get("gone"):
                f["mode"], f["t"] = "idle", 1.0
                if sn is not None and sn.get("eater") != idx:
                    self.chat(idx, random.choice(["아 늦었다!", "내 거였는데...", "다음엔 내가 먹을 거야"]), 1.8)
                return True
            spd = (78 if mood == "hungry" else 64) * u
            if self._walk_to(f, sn["x"], spd, dt):
                self.eat(idx, sn)
            return True
        if m == "go_home":
            gx = self.garage_x
            if abs(f["y"] - self.ground_y) > 3:
                f["mode"], f["t"] = "idle", 1.0
                return True
            if self._walk_to(f, gx, (130 if f.get("stay") else 40) * u, dt):
                self.enter_garage(idx)
            return True
        if f.get("stay") and m not in ("home", "go_home"):
            if abs(f["y"] - self.ground_y) < 3:
                f["mode"], f["t"] = "go_home", 30
            else:
                f.update({"mode": "fall", "vy": -150 * u,
                          "vx": (1 if self.garage_x > f["x"] else -1) * 100 * u})
            return True
        if m == "follow":
            f["t"] -= dt
            cur = self.cur if self.settings.get("cursor", True) else None
            if cur is None or f["t"] <= 0 or not (f["y"] - 320 * u < cur[1] < f["y"] + 60 * u):
                f["mode"], f["t"] = "idle", 1.5
                return True
            tx = min(max(cur[0], 10 * u), self.W - 10 * u)
            if abs(tx - f["x"]) > 24 * u:
                f["dir"] = 1 if tx > f["x"] else -1
                f["x"] += f["dir"] * 55 * u * dt
                f["anim"] += dt * 7
                f["fpose"] = "run"
            else:
                f["dir"] = 1 if cur[0] > f["x"] else -1
                f["fpose"] = "stand"
            return True

        if m not in ("idle", "look", "walk", "sit", "stretch", "jog", "wave"):
            return False
        # 간식이 있으면 달려감
        for sn in self.snacks:
            if sn["landed"] and not sn.get("gone") and abs(sn["y"] - f["y"]) < 4:
                reach = (900 if mood == "hungry" else 500) * u
                if abs(sn["x"] - f["x"]) < reach and (mood != "sulk" or self.hunger(idx) >= 70):
                    f["mode"], f["snack"], f["t"] = "to_snack", sn, 20
                    if random.random() < 0.5:
                        self.chat(idx, random.choice(["간식이다!", "내 거야!", "냠냠 각"]), 1.4)
                    return True
        # 위쪽 창 위에 간식이 있으면 기어 올라감 (배고프거나 가까울 때)
        for sn in self.snacks:
            if not sn["landed"] or sn.get("gone") or sn.get("climber") is not None:
                continue
            dy = f["y"] - sn["y"]
            if dy > 30 * u and abs(sn["x"] - f["x"]) < (700 if mood == "hungry" else 350) * u:
                plat = self.support(sn["x"], sn["y"], 6 * u)
                if plat and plat[1] - plat[0] > 40 * u and (mood != "sulk" or self.hunger(idx) >= 70):
                    a, z, py = plat
                    ex = a + 4 * u if abs(f["x"] - a) < abs(f["x"] - z) else z - 4 * u
                    sn["climber"] = idx
                    f.update({"mode": "to_climb", "climb": (ex, py), "t": 30.0})
                    f["dir"] = 1 if ex >= f["x"] else -1
                    self.chat(idx, random.choice(["저 위에 간식이!", "올라간다!", "기다려 간식아"]), 1.6)
                    return True
        # 개러지로 (밤엔 자러, 낮엔 가끔 정비하러)
        on_ground = abs(f["y"] - self.ground_y) < 3 and self.settings["garage"]
        if on_ground:
            p = dt * (0.03 if self.night_hours() else 0.0025)
            if mood == "sleepy":
                p *= 1.5
            if random.random() < p:
                f["mode"], f["t"] = "go_home", 30
                f["night_stay"] = self.night_hours()
                if random.random() < 0.5:
                    self.chat(idx, "자러 간다~" if f["night_stay"] else "정비 좀 하고 올게", 1.6)
                return True
        # 커서 반응 (설정에서 끌 수 있음)
        cur = self.cur
        if cur is None or not self.settings.get("cursor", True):
            return False
        dx = cur[0] - f["x"]
        head_y = f["y"] - self.sh * 0.5
        near = abs(dx) < 150 * u and abs(cur[1] - head_y) < 170 * u
        md = self.md(idx)
        tier = aff_tier(self.aff(idx))
        # 머리 위에 커서 올려두면 간지러워함
        if abs(dx) < self.sw * 0.3 and abs(cur[1] - head_y) < self.sh * 0.45:
            md["hover"] += dt
            if md["hover"] > 1.2 and md["tickle_cd"] <= 0:
                md["tickle_cd"], md["hover"] = 8.0, 0.0
                f["mode"], f["vy"], f["vx"] = "jump", -260 * u, 0.0
                self.chat(idx, random.choice(["간지러워!", "히히 하지 마~", "꺄"]), 1.4)
                self.add_aff(idx, 0.5)
                return True
        else:
            md["hover"] = 0.0
        if not near:
            return False
        if mood == "sulk":
            f["dir"] = -1 if dx > 0 else 1         # 삐지면 등 돌림
            if m in ("walk", "jog"):
                f["mode"], f["t"] = "idle", 2.0
            return m not in ("walk", "jog")
        if tier == 0 and abs(dx) < 70 * u and m in ("idle", "look", "walk"):
            f["dir"] = -1 if dx > 0 else 1         # 낯가림: 슬금슬금 피함
            f["x"] += f["dir"] * 18 * u * dt
            f["anim"] += dt * 2
            f["fpose"] = "run"
            if random.random() < dt * 0.2 and f["chat_t"] <= 0:
                self.chat(idx, "...", 1.0)
            return True
        if m in ("idle", "look", "sit"):
            f["dir"] = 1 if dx > 0 else -1          # 쳐다봄
        if tier >= 2 and m in ("idle", "look", "walk") and random.random() < dt * (0.06 if tier == 3 else 0.02):
            f["mode"], f["t"] = "follow", random.uniform(6, 11)
            self.chat(idx, random.choice(["어디 가~", "같이 가!", "졸졸~"]), 1.5)
            return True
        return False

    # --- 간식 ---
    FOCUS_TYPE = ["타닥타닥", "코딩 중...", "이 버그 뭐지?", "보고서 쓰는 중", "집중 집중!", "오타 났다 ㅋㅋ",
                  "손가락 불난다", "저장했지? Ctrl+S!"]
    FOCUS_MOUSE = ["클릭 클릭", "뭐 찾는 중~", "스크롤 내리는 중", "어디 있더라...", "드래그 드래그"]
    FOCUS_IDLE = ["주인님 어디 갔지?", "잠깐 쉬는 중", "모니터 멍...", "커피 마시고 싶다", "기지개 한 번 켤까"]

    @property
    def desk_x(self):
        return 34 * self.ui

    def focus_on(self):
        return bool(self.settings.get("focus")) and not self.racing_on

    def toggle_focus(self):
        self.settings["focus"] = not self.settings.get("focus")
        p = self.race.player_idx
        f = self.free.get(p) if isinstance(self.free, dict) else None
        if self.settings["focus"]:
            for d in [d for d in self.duos if p in (d["a"], d["b"])]:
                self.end_duo(d)
            for g in [g for g in self.groups if p in g.get("m", [])]:
                self.end_group(g)
            if f is not None and f["mode"] == "home":
                self.leave_garage(p, call=True)
        elif f is not None and f["mode"] in ("desk", "to_desk"):
            f["mode"], f["t"] = "idle", 1.0
            self.chat(p, random.choice(["집중 끝! 놀자~", "휴 다 했다", "자유다!"]), 1.6)
        self.persist()

    def focus_step(self, r, f, dt):
        """책상에서: 내가 치는 대로 타닥타닥, 마우스 움직이면 마우스질, 오래 비우면 꾸벅꾸벅"""
        u = self.ui
        race = self.race
        typing = race.t - self.last_key_t < 0.6
        self.type_streak = self.type_streak + dt if typing else max(0.0, self.type_streak - dt * 3)
        self.sip_wait -= dt
        if f.get("sip_t", 0) > 0:
            f["sip_t"] -= dt
        elif (self.type_streak > 25 and not typing) or (self.sip_wait <= 0 and race.idle < 40):
            f["sip_t"] = 2.2                                   # 오래 쳤으면 커피 한 모금
            self.type_streak = 0.0
            self.sip_wait = random.uniform(70, 140)
            if f["chat_t"] <= 0 and random.random() < 0.6:
                self.chat(r.idx, random.choice(["후루룩", "커피 수혈", "카페인 충전!", "아 뜨거"]), 1.6)
        if race.idle > 40 and random.random() < dt * 0.8:
            self.spawn_text(f["x"] + 4 * u, f["y"] - self.sh * 0.8, "z", random.uniform(5, 15) * u, -25 * u, 2.0)
        self.focus_talk_t -= dt
        if self.focus_talk_t <= 0 and f["chat_t"] <= 0 and self.settings.get("solo") != "끄기":
            self.focus_talk_t = random.uniform(45, 90)
            if race.t - self.last_key_t < 3:
                pool = self.FOCUS_TYPE
            elif race.t - self.last_mouse_t < 3:
                pool = self.FOCUS_MOUSE
            else:
                pool = self.FOCUS_IDLE
            self.chat(r.idx, random.choice(pool), 2.2)

    # --- 실제 F1 일정 ---
    def f1_fetch(self):
        import threading

        def work():
            try:
                import urllib.request

                def get(which):
                    req = urllib.request.Request(F1_URL.format(which), headers={"User-Agent": f"PixelGP/{VERSION}"})
                    with urllib.request.urlopen(req, timeout=10) as resp:
                        return parse_f1(json.loads(resp.read().decode("utf-8")))
                ev = get("current")
                now = time.time()
                if not any(e[0] > now for e in ev):               # 시즌 끝났으면 다음 해 일정도
                    try:
                        ev = ev + get(str(time.gmtime(now).tm_year + 1))
                    except Exception:
                        pass
                if ev:
                    self.f1_new = ev
                    with open(F1_CACHE, "w", encoding="utf-8") as fp:
                        json.dump({"fetched": now, "events": ev}, fp)
            except Exception:
                pass                                              # 인터넷 안 되면 저장된 일정으로
        threading.Thread(target=work, daemon=True).start()

    def f1_step(self, dt):
        u = self.ui
        if not self.settings.get("f1", True):
            self.f1_st = None
            self.show(self.tv_item, False)
            return
        self.f1_fetch_t -= dt
        if self.f1_fetch_t <= 0:
            self.f1_fetch_t = 6 * 3600
            self.f1_fetch()
        if self.f1_new is not None:
            self.f1_events, self.f1_new = self.f1_new, None
        st = f1_state(self.f1_events, time.time())
        self.f1_st = st
        live = st is not None and st["kind"] == "live"
        if self.racing_on or not live:
            self.show(self.tv_item, False)
        if self.racing_on or st is None:
            return
        ev = st.get("ev")
        key = (st["kind"], ev[0]) if ev else None
        speaker = [r.idx for r in self.race.runners if self.free[r.idx]["mode"] in ("idle", "walk", "look", "sit")]
        if key and key not in self.f1_said and speaker:
            hhmm = time.strftime("%H:%M", time.localtime(ev[0]))
            line = None
            if st["kind"] == "soon":
                line = f"곧 {ev[2]} {ev[3]} 시작해! ({hhmm})"
            elif st["kind"] == "live":
                line = f"{ev[2]} {ev[3]} 시작했다! 같이 보자!"
                self.play("flag")
            elif st["kind"] == "after":
                line = f"{ev[2]} 끝났다! 재밌었다~"
            if line:
                self.f1_said.add(key)
                self.chat(random.choice(speaker), line, 4.5, owner=True)
        if live:
            tvx = self.W * 0.5
            c = self.c
            c.coords(self.tv_item, tvx, self.ground_y)
            c.itemconfigure(self.tv_item, image=self.tv_imgs[int(self.race.t * 3) % 2])
            self.show(self.tv_item)
            self.f1_gather_t -= dt
            if self.f1_gather_t <= 0:
                self.f1_gather_t = 25.0
                for r in self.race.runners:
                    f = self.free[r.idx]
                    if r.idx == self.race.player_idx and self.focus_on():
                        continue
                    if f["mode"] in ("idle", "walk", "look", "sit", "stretch") and not f["held"] and \
                            abs(f["y"] - self.ground_y) < 3 and random.random() < 0.6:
                        off = random.choice([-1, 1]) * random.uniform(30, 110) * u
                        f.update({"mode": "watch", "wx": tvx + off, "wface": tvx, "wpose": "back",
                                  "t": random.uniform(60, 180), "wlive": True,
                                  "wlines": F1_LIVE_LINES.get(ev[4], [])})

    def f1_line(self):
        """혼잣말용 F1 대사 (상황에 맞게) / 없으면 None"""
        st = self.f1_st
        if not st:
            return None
        nr = st.get("next_race")
        dd = None if st.get("days") is None else int(st["days"]) + 1
        k = st["kind"]
        if k == "break" and random.random() < 0.85:
            pool = list(F1_BREAK_LINES)
            if nr and dd:
                pool += [f"다음 레이스 {nr[2]}까지 D-{dd}...", f"D-{dd}... 너무 멀다"]
            return random.choice(pool)
        if k == "weekend" and random.random() < 0.5:
            return random.choice([f"이번 주말 {st['ev'][2]}!", "레이스 주말이다~", "타이어 뭐 가져왔을까",
                                  "퀄리 언제더라?", "이번 주는 누가 이길까"])
        if k == "after" and random.random() < 0.5:
            return random.choice(["레이스 재밌었다!", "오늘 레이스 봤어?"] +
                                 ([f"다음은 {nr[2]}! D-{dd}"] if nr and dd else []))
        if k == "normal" and nr and dd and random.random() < 0.25:
            return random.choice([f"다음은 {nr[2]}! D-{dd}", "다음 레이스 기다려진다"])
        return None

    def f1_break(self):
        return bool(self.f1_st) and self.f1_st["kind"] == "break"

    # --- 생일 케이크 ---
    def cake_step(self, dt):
        u = self.ui
        if self.cake is None:
            self.cake_check_t -= dt
            if self.cake_check_t > 0:
                return
            self.cake_check_t = 30.0
            today = datetime.date.today()
            if self.racing_on or getattr(self, "clean_mode", False) or \
                    self.settings.get("cake_day") == today.isoformat():
                return
            if not any(k == "birthday" for k, _n in events_today(today, self.bond)):
                return
            ground = [r.idx for r in self.race.runners if self.free[r.idx]["mode"] in ("idle", "walk", "look", "sit")
                      and abs(self.free[r.idx]["y"] - self.ground_y) < 3 and not self.free[r.idx]["held"]
                      and not (r.idx == self.race.player_idx and self.focus_on())]
            if not ground:
                return
            bringer = max(ground, key=lambda i: self.aff(i) + random.uniform(0, 10))
            cx = min(max(self.W * 0.5 + random.uniform(-200, 200) * u, 120 * u), self.W - 160 * u)
            self.cake = {"by": bringer, "x": cx, "phase": "bring", "t": 0.0, "n": 0}
            self.free[bringer].update({"mode": "carry", "t": 40.0})
            self.chat(bringer, random.choice(["잠깐만! 가져올 게 있어", "다들 모여봐!", "오늘 무슨 날인지 알지?"]), 2.2)
            self.settings["cake_day"] = today.isoformat()
            self.persist()
            return
        ck = self.cake
        c = self.c
        if self.racing_on:
            self.show(self.cake_item, False)
            return
        ck["t"] += dt
        fb = self.free[ck["by"]]
        if ck["phase"] == "bring":
            if fb["mode"] != "carry" or ck["t"] > 40:
                ck["phase"], ck["t"] = "party", 0.0           # 집혀 가면 그냥 그 자리에서 시작
            else:
                x = fb["x"] + fb["dir"] * 9 * self.scale
                c.coords(self.cake_item, x, fb["y"] - self.sh * 0.42)
                c.itemconfigure(self.cake_item, image=self.cake_imgs[int(ck["t"] * 6) % 2])
                self.show(self.cake_item)
                c.tag_raise(self.cake_item)
                return
        if ck["phase"] == "party":
            c.coords(self.cake_item, ck["x"], self.ground_y)
            lit = ck["t"] < 7.5
            c.itemconfigure(self.cake_item, image=self.cake_imgs[int(ck["t"] * 6) % 2] if lit else self.cake_imgs[2])
            self.show(self.cake_item)
            c.tag_raise(self.cake_item)
            if ck["n"] == 0:
                ck["n"] = 1
                if fb["mode"] == "carry":
                    fb.update({"mode": "idle", "t": 1.0})
                self.chat(ck["by"], "생일 축하해!!", 2.0, owner=True)
                for r in self.race.runners:
                    f = self.free[r.idx]
                    if r.idx == self.race.player_idx and self.focus_on():
                        continue
                    if f["mode"] in ("idle", "walk", "look", "sit", "stretch", "watch") and not f["held"] and \
                            abs(f["y"] - self.ground_y) < 3:
                        off = random.choice([-1, 1]) * random.uniform(22, 90) * u
                        f.update({"mode": "watch", "wx": ck["x"] + off, "wface": ck["x"], "wpose": "front_cheer",
                                  "t": 24.0, "wlive": False, "wlines": []})
            sing = [(1.5, "생일 축하합니다~♪"), (3.5, "생일 축하합니다~♪"), (5.5, "사랑하는 주인님의~♪"),
                    (7.0, "생일 축하합니다~!!")]
            if ck["n"] <= len(sing) and ck["t"] >= sing[ck["n"] - 1][0]:
                singers = [r.idx for r in self.race.runners if self.free[r.idx]["mode"] == "watch"] or [ck["by"]]
                self.chat(random.choice(singers), sing[ck["n"] - 1][1], 1.8)
                ck["n"] += 1
            if ck["t"] >= 7.5 and not ck.get("blown"):
                ck["blown"] = True
                self.chat(ck["by"], "후~!", 1.2)
                self.play("pop")
                for _ in range(40):
                    self.spawn(ck["x"] + random.uniform(-20, 20) * u, self.ground_y - 30 * u,
                               random.uniform(-160, 160) * u, random.uniform(-320, -120) * u, random.uniform(0.8, 1.4),
                               random.choice(["#ff3b3b", "#ffd400", "#38b6ff", "#3fcf55", "#ff8fc7", "#ffffff"]), 500)
            if ck["t"] >= 24:
                eaters = [r.idx for r in self.race.runners if self.free[r.idx]["mode"] == "watch"] or [ck["by"]]
                self.chat(random.choice(eaters), random.choice(["냠냠 케이크 맛있다!", "케이크 다 먹었다~", "한 조각 더!"]),
                          2.2)
                self.show(self.cake_item, False)
                self.cake = None

    def toggle_feed(self):
        self.feed_mode = not self.feed_mode
        self.feed_idle = 0.0
        self.feed_prev_btn = True                      # 메뉴 누른 클릭은 간식으로 안 침
        if self.feed_mode:
            self.chat(self.race.player_idx, random.choice(["간식 타임?!", "어디 떨어지나 보자!", "배고파~ 주세요!"]),
                      2.0, owner=True)

    def feed_step(self, dt):
        """간식 주기 모드: 화면 아무 데나 클릭하면 그 자리에 간식이 떨어짐 (물고기 밥 주듯이)"""
        c, u = self.c, self.ui
        on = self.feed_mode and not self.racing_on and IS_WIN
        if not on:
            if self.feed_mode and self.racing_on:
                self.feed_mode = False
            self.show(self.feed_icon, False)
            self.show(self.feed_txt, False)
            return
        cx, cy = cursor_pos()
        x, y = cx - self.left, cy - self.top
        # 커서 옆에 간식 아이콘 (커서 끝을 가리지 않게 살짝 옆으로)
        c.coords(self.feed_icon, x + 16 * u, y + 30 * u)
        c.coords(self.feed_txt, x + 16 * u, y + 34 * u)
        self.show(self.feed_icon)
        self.show(self.feed_txt)
        c.tag_raise(self.feed_icon)
        c.tag_raise(self.feed_txt)
        if key_down(0x1B):                             # Esc로 끄기
            self.feed_mode = False
            return
        swapped = ctypes.windll.user32.GetSystemMetrics(23)
        btn = key_down(0x02 if swapped else 0x01)
        clicked = btn and not self.feed_prev_btn
        self.feed_prev_btn = btn
        self.feed_cd = max(0.0, self.feed_cd - dt)
        self.feed_idle += dt
        if self.feed_idle > 180:                       # 3분 동안 안 주면 자동으로 끔
            self.feed_mode = False
            return
        if not clicked or self.drag or self.feed_cd > 0:
            return
        if not (0 <= x < self.W and 0 <= y < self.ground_y):
            return
        # 드라이버를 클릭한 거면 (하트/집기) 간식은 안 떨어뜨림
        hit = set(c.find_overlapping(x - 2, y - 2, x + 2, y + 2) or ())
        if any(self.R[r.idx]["img"] in hit for r in self.race.runners):
            return
        if any(it in hit for sm in self.snowmen for it in sm["items"]):
            return                                     # 눈사람 부수는 클릭
        live = [sn for sn in self.snacks if not sn.get("gone") and sn["kind"] != "crate"]
        if len(live) >= 25:
            live[0]["gone"] = True                     # 너무 많으면 제일 오래된 것부터 치움
        self.drop_snack(None, x, y, jitter=False)
        self.feed_cd = 0.12
        self.feed_idle = 0.0

    def drop_snack(self, kind=None, x=None, y=None, jitter=True):
        u = self.ui
        kind = kind or random.choice(list(SNACKS))
        if x is None:
            x = self.cur[0] if self.cur and 0 < self.cur[0] < self.W else random.uniform(0.2, 0.8) * self.W
        if y is None:
            y = self.cur[1] if self.cur and 0 < self.cur[1] < self.ground_y else self.ground_y - 300 * u
        x = min(max(x + (random.uniform(-30, 30) * u if jitter else 0), 20 * u), self.W - 20 * u)
        item = self.c.create_image(x, y, image=self.snack_imgs[kind], anchor="s")
        self.snacks.append({"kind": kind, "x": x, "y": y, "vy": 0.0, "landed": False, "item": item, "t": 0.0})
        self.play("pop")

    def snack_step(self, dt):
        u = self.ui
        for sn in self.snacks:
            if sn.get("gone"):
                continue
            sn["t"] += dt
            if not sn["landed"]:
                sn["vy"] += 1400 * u * dt
                if sn["kind"] == "crate":                 # 낙하산: 천천히 흔들리며
                    sn["vy"] = min(sn["vy"], 70 * u)
                    sn["x"] = min(max(sn["x"] + math.sin(sn["t"] * 2) * 18 * u * dt, 30 * u), self.W - 30 * u)
                ny = sn["y"] + sn["vy"] * dt
                land = None
                for a, z, py in self.platforms:
                    if a <= sn["x"] <= z and sn["y"] - 1 <= py <= ny + 0.5:
                        land = py if land is None else min(land, py)
                if land is None and ny >= self.ground_y:
                    land = self.ground_y
                if land is not None:
                    sn["y"], sn["landed"] = land, True
                    if sn["kind"] == "crate":
                        for it in sn.get("chute", []):
                            self.c.delete(it)
                        sn["chute"] = []
                        self.play("thud")
                else:
                    sn["y"] = ny
            elif self.support(sn["x"], sn["y"], 6 * u) is None:
                sn["landed"], sn["vy"] = False, 0.0       # 창이 사라지면 떨어짐
            c_ = sn.get("climber")
            if c_ is not None and self.free[c_]["mode"] not in ("to_climb", "climb", "stretch", "idle", "to_snack", "eat"):
                sn["climber"] = None
            if sn["t"] > (300 if sn["kind"] == "crate" else 120):
                sn["gone"] = True
            self.c.coords(sn["item"], sn["x"], sn["y"])
            self.c.tag_raise(sn["item"])
            if sn.get("chute"):
                cx, cy = sn["x"], sn["y"] - self.crate_h
                dome, l1, l2 = sn["chute"]
                pts = []
                for k in range(9):
                    a = math.pi * k / 8
                    pts += [cx - math.cos(a) * 24 * u, cy - 36 * u - math.sin(a) * 18 * u]
                self.c.coords(dome, *pts)
                self.c.coords(l1, cx - 24 * u, cy - 36 * u, cx - 8 * u, cy)
                self.c.coords(l2, cx + 24 * u, cy - 36 * u, cx + 8 * u, cy)
                for it in sn["chute"]:
                    self.c.tag_raise(it)
        for sn in self.snacks:
            if sn.get("gone") and sn.get("item") is not None:
                self.c.delete(sn["item"])
                sn["item"] = None
                for it in sn.get("chute", []):
                    self.c.delete(it)
                sn["chute"] = []
        self.snacks = [sn for sn in self.snacks if not sn.get("gone")]

    def eat(self, idx, sn):
        if sn.get("gone"):
            return
        if sn["kind"] == "crate":
            self.open_crate(idx, sn)
            return
        sn["gone"], sn["eater"] = True, idx
        f = self.free[idx]
        f["mode"], f["t"] = "eat", 1.8
        self.bond["hunger"][self.did(idx)] = 0.0
        md = self.md(idx)
        md["happy"] = 60.0
        md["sulk"] = max(0.0, md["sulk"] - 40)
        self.add_aff(idx, 5.0)
        self.chat(idx, random.choice(["냠냠", "맛있다!", "와 " + SNACKS[sn["kind"]][0] + "!"]), 1.6)
        self.play("crunch")

    # ================= 랜덤 이벤트 =================
    def join_event_race(self):
        if self.race.t > self.invite_until:
            self.notify("초대 시간이 지났어 ㅠ 다음 기회에!")
            return
        self.invite_until = -1.0
        self.dex_add("invite_join")
        self.event_race = True
        self.toggle_racing(True)
        self.race.xp_mult = 2.0
        self.race.say("Event race! Double XP!")

    def show_dex(self):
        self.hud_visible = True
        self.dex_view_t = 15.0
        self.league_view_t = self.bond_view_t = self.career_view_t = 0.0

    def dex_lines(self):
        dex = self.bond.get("dex", {})
        L = [(f"이벤트 도감 {len(dex)}/{len(DEX)}", "#ffd84a", True)]
        for key, name in DEX:
            if key in dex:
                L.append((f"✓ {name}  ({dex[key]})", "#7fe08a", False))
            else:
                L.append(("? ??? (아직 못 봄)", "#6b7280", False))
        un = self.bond.get("unlocks", [])
        if un:
            names = [x.split(":", 1)[1] if x.startswith("color:") else RARE_PATTERNS.get(x.split(":", 1)[1], "?")
                     for x in un]
            L.append(("희귀 꾸미기: " + ", ".join(names), "#ff9ad5", False))
        return L

    def dex_add(self, key):
        dex = self.bond.setdefault("dex", {})
        if key in dex:
            return
        dex[key] = datetime.date.today().isoformat()
        name = dict(DEX).get(key, key)
        self.notify(f"이벤트 도감 등록! {name} ({len(dex)}/{len(DEX)})")
        self.persist()

    def unlock_random(self):
        un = self.bond.setdefault("unlocks", [])
        pool = ["color:" + n for n, _c in RARE_COLORS if n != "황금빛"] + ["pattern:" + k for k in RARE_PATTERNS]
        pool = [p for p in pool if p not in un]
        if not pool:
            return None
        got = random.choice(pool)
        un.append(got)
        self.persist()
        kind, key = got.split(":", 1)
        return ("헬멧 색 '" + key + "'") if kind == "color" else ("헬멧 무늬 '" + RARE_PATTERNS[key] + "'")

    def event_step(self, dt):
        rng = EVENT_RANGES.get(self.settings["events"])
        if not hasattr(self, "ev_t"):
            self.ev_t = random.uniform(8 * 60, 18 * 60)    # 처음 켜고 첫 이벤트는 조금 빨리
        if rng is None:
            return
        self.ev_t -= dt
        if self.ev_t <= 0:
            self.ev_t = random.uniform(*rng)
            self.start_random_event()

    def start_random_event(self):
        h = time.localtime().tm_hour
        night = h >= 20 or h < 5
        opts = [("crate", 18), ("invite", 10)]
        if not getattr(self, "clean_mode", False):
            if self.visitor is None:
                opts += [("cat", 16), ("reporter", 14), ("fans", 12), ("golden", 4)]
            if not night and 7 <= h < 19 and not self.rainbow:
                opts.append(("rainbow", 10))
        if night and not self.meteors_t > 0:
            opts.append(("meteor", 16))
        kind = random.choices([k for k, _ in opts], weights=[w for _, w in opts])[0]
        self.start_event(kind)

    def start_event(self, kind):
        if self.racing_on:
            return False
        u = self.ui
        if kind == "crate":
            x = random.uniform(0.15, 0.85) * self.W
            item = self.c.create_image(x, -40, image=self.crate_img, anchor="s")
            chute = [self.c.create_polygon(*([0, 0] * 9), fill="#f2f2f2", outline="#c8ccd4"),
                     self.c.create_line(0, 0, 0, 0, fill="#c8ccd4"), self.c.create_line(0, 0, 0, 0, fill="#c8ccd4")]
            self.snacks.append({"kind": "crate", "x": x, "y": -40.0, "vy": 0.0, "landed": False, "item": item,
                                "t": 0.0, "chute": chute})
            calm = [r.idx for r in self.race.runners if self.free[r.idx]["mode"] in ("idle", "walk", "look", "sit")]
            if calm:
                self.chat(random.choice(calm), random.choice(["하늘에서 뭐가 와!", "보급품이다!", "낙하산?!"]), 2.0)
            self.dex_add("crate")
            return True
        if kind == "invite":
            self.invite_until = self.race.t + 30.0
            self.notify("깜짝 이벤트 레이스! 30초 안에 메뉴에서 참가하면 XP 2배")
            self.play("flag")
            self.dex_add("invite")
            return True
        if kind == "meteor":
            self.meteors_t = 14.0
            for r in self.race.runners:
                f = self.free[r.idx]
                if f["mode"] in ("idle", "walk", "look", "sit") and random.random() < 0.7:
                    f.update({"mode": "react", "t": random.uniform(4, 7),
                              "rpose": random.choice(["back_point", "back"]), "rx": None})
                    if random.random() < 0.5:
                        self.chat(r.idx, random.choice(["별똥별이다!", "소원 빌어!", "포디움 오르게 해주세요",
                                                        "간식 많이 주세요", "주인이 행복하게 해주세요",
                                                        "우리 팀 우승하게 해주세요"]), 3.0)
            self.dex_add("meteor")
            return True
        if kind == "rainbow":
            cx = random.uniform(0.3, 0.7) * self.W
            cols = ["#ff3b3b", "#ff9a1f", "#ffd400", "#3fcf55", "#38b6ff", "#7a3cff"]
            items = []
            for k, col in enumerate(cols):
                R = (300 - k * 10) * u
                items.append(self.c.create_arc(cx - R, self.ground_y - R, cx + R, self.ground_y + R, start=0,
                                               extent=180, style="arc", outline=col, width=max(3, int(10 * u))))
            self.rainbow = {"items": items, "t": 30.0}
            self.everyone_react("back_point", ["무지개다!", "와 예쁘다", "소원 빌자!"], cx)
            self.dex_add("rainbow")
            return True
        if self.visitor is not None:
            return False
        ground = [r.idx for r in self.race.runners
                  if self.free[r.idx]["mode"] in ("idle", "walk", "look", "sit", "stretch")
                  and abs(self.free[r.idx]["y"] - self.ground_y) < 3 and not self.free[r.idx]["held"]]
        side = random.choice([-1, 1])
        sx = -30 * u if side == 1 else self.W + 30 * u
        if kind == "cat":
            item = self.c.create_image(sx, self.ground_y, image=self.cat_imgs["walk"][0], anchor="s")
            self.c.tag_bind(item, "<ButtonPress-1>", lambda e: self.click_visitor())
            self.visitor = {"kind": "cat", "x": sx, "dir": side, "state": "walk", "t": 0.0, "item": item,
                            "sit": 0.0, "anim": 0.0, "react_t": 1.0}
            self.dex_add("cat")
            return True
        if kind == "golden":
            item = self.c.create_image(sx, self.ground_y, image=self.golden_imgs["run"][0], anchor="s")
            self.c.tag_bind(item, "<ButtonPress-1>", lambda e: self.click_visitor())
            self.visitor = {"kind": "golden", "x": sx, "dir": side, "t": 0.0, "item": item, "anim": 0.0}
            self.dex_add("golden")
            return True
        if kind == "reporter":
            if not ground:
                return False
            P = self.race.player_idx
            tgt = P if P in ground and random.random() < 0.3 else random.choice(ground)
            tx = self.free[tgt]["x"]
            side = 1 if tx > self.W / 2 else -1                 # 가까운 쪽 끝에서 등장
            sx = self.W + 30 * u if side == 1 else -30 * u
            item = self.c.create_image(sx, self.ground_y, image=self.reporter_imgs["run"][0], anchor="s")
            mic = self.c.create_rectangle(0, 0, 0, 0, fill="#2a2c33", outline="")
            bg = self.c.create_rectangle(0, 0, 0, 0, fill="#e8f4ff", outline="#1f2f5c", state="hidden")
            txt = self.c.create_text(0, 0, text="", font=self.f_chat, fill="#15171d", anchor="s", state="hidden")
            self.visitor = {"kind": "reporter", "x": sx, "dir": -side, "t": 0.0, "item": item, "mic": mic,
                            "bg": bg, "txt": txt, "say": "", "say_t": 0.0, "target": tgt, "phase": "in",
                            "n": 0, "anim": 0.0, "qa": self.interview_script(tgt)}
            # 인터뷰 대상은 기자를 보고 그 자리에서 기다림
            self.free[tgt].update({"mode": "react", "t": 60.0, "rpose": "stand", "rx": sx})
            self.chat(tgt, random.choice(["어? 기자다!", "저요? 인터뷰요?", "머리 정리 좀 하고..."]), 2.0)
            self.dex_add("reporter")
            return True
        if kind == "fans":
            if not ground:
                return False
            tgt = max(ground, key=lambda i: self.aff(i) + random.uniform(0, 15))
            tx = self.free[tgt]["x"]
            side = 1 if tx < self.W / 2 else -1                 # 팬들은 넓은 쪽에서 줄 섬
            n = random.randint(3, 5)
            fans = []
            for k in range(n):
                col = random.choice(FAN_COLORS)
                start = self.W + (40 + k * 20) * u if side == 1 else -(40 + k * 20) * u
                fans.append({"x": start, "img": col, "spot": tx + side * (26 + k * 16) * u, "state": "in",
                             "item": self.c.create_image(start, self.ground_y, image=self.fan_imgs[col][0], anchor="s"),
                             "anim": random.random() * 2, "t": 0.0})
            self.visitor = {"kind": "fans", "fans": fans, "target": tgt, "side": side, "t": 0.0, "served": 0}
            f = self.free[tgt]
            f.update({"mode": "react", "t": 60.0, "rpose": "stand", "rx": tx + side * 50 * u})
            self.chat(tgt, random.choice(["어? 팬들이다!", "사인회?!", "나 인기 많아?"]), 2.0)
            self.dex_add("fans")
            return True
        return False

    def everyone_react(self, pose, lines, x, radius=None):
        u = self.ui
        for r in self.race.runners:
            f = self.free[r.idx]
            if f["mode"] in ("idle", "walk", "look", "sit", "stretch") and not f["held"] and \
                    (radius is None or abs(f["x"] - x) < radius):
                f.update({"mode": "react", "t": random.uniform(2.5, 4.5), "rpose": pose, "rx": x})
                if random.random() < 0.4:
                    self.chat(r.idx, random.choice(lines), 2.0)

    def interview_script(self, idx):
        d = self.drivers[idx]
        mood = self.mood_of(idx)
        qa = []
        if mood == "sulk":
            qa.append(("오늘 기분 어때요?", "...노코멘트."))
        elif mood == "hungry":
            qa.append(("오늘 기분 어때요?", "배고파서 인터뷰 못 하겠어요 ㅠ"))
        elif mood == "happy":
            qa.append(("오늘 기분 어때요?", "최고예요! 날아갈 것 같아요"))
        else:
            qa.append(("오늘 기분 어때요?", random.choice(["평소랑 비슷해요", "나쁘지 않아요!", "컨디션 좋아요"])))
        rivals = [j for j in range(len(self.drivers)) if j != idx and self.relation(idx, j) in ("rival", "both")]
        friends = [j for j in range(len(self.drivers)) if j != idx and self.relation(idx, j) in ("bestie", "both")]
        if rivals:
            qa.append(("라이벌에 대해 한마디?", f"{self.drivers[rivals[0]]['code']}? 다음엔 제가 이깁니다."))
        elif friends:
            qa.append(("제일 친한 동료는요?", f"당연히 {self.drivers[friends[0]]['code']}죠!"))
        else:
            qa.append(("다음 레이스 각오는요?", random.choice(["무조건 포디움!", "타이어 관리 잘 할게요", "실수 없이 달리겠습니다"])))
        if idx == self.race.player_idx and self.race.last_result:
            pos = self.race.last_result.get("pos", 0)
            qa.append((f"지난 레이스 P{pos}였는데요?", "다음엔 더 잘할게요!" if pos > 1 else "역시 저죠! 하하"))
        else:
            tier = aff_tier(self.aff(idx))
            qa.append(("주인에 대해 한마디?", ["아직 좀 어색해요...", "잘 챙겨줘서 좋아요", "간식 잘 주는 좋은 사람!",
                                              "우리 주인 최고예요!"][tier]))
        if self.phase[0] in ("winter", "summer"):
            qa.append(("휴식기 계획은요?", "푹 쉬고 간식 많이 먹을 거예요"))
        return qa[:3]

    def click_visitor(self):
        v = self.visitor
        if v is None:
            return
        u = self.ui
        if v["kind"] == "cat" and not v.get("petted"):
            v["petted"] = True
            v["state"], v["sit"] = "sit", 8.0
            self.spawn_image(v["x"], self.ground_y - 30 * u, self.heart_img, 0, -50 * u, 1.2)
            self.play("pop")
            self.everyone_react("crouch", ["냥이 멈췄다!", "쓰다듬어도 돼?", "귀여워~"], v["x"], 260 * u)
            self.dex_add("cat_pet")
        elif v["kind"] == "golden" and not v.get("caught"):
            v["caught"] = True
            for _ in range(24):
                self.spawn(v["x"], self.ground_y - 20 * u, random.uniform(-140, 140) * u, random.uniform(-200, -40) * u,
                           0.9, random.choice(["#ffc83d", "#fff3b0", "#ffffff"]), 260)
            un = self.bond.setdefault("unlocks", [])
            if "color:황금빛" not in un:
                un.append("color:황금빛")
            self.play("fanfare")
            self.dex_add("golden_click")
            self.notify("황금 헬멧을 붙잡았다! 희귀 색 '황금빛' 획득 (꾸미기에서 사용)")
            self.end_visitor()

    def open_crate(self, idx, sn):
        u = self.ui
        sn["gone"], sn["eater"] = True, idx
        f = self.free[idx]
        f["mode"], f["t"] = "eat", 1.6
        self.md(idx)["happy"] = 60.0
        self.add_aff(idx, 2.0)
        for _ in range(14):
            self.spawn(sn["x"], sn["y"] - 10 * u, random.uniform(-90, 90) * u, random.uniform(-160, -40) * u,
                       0.8, random.choice(["#c08a4a", "#ffd400", "#ffffff"]), 300)
        got = self.unlock_random() if random.random() < 0.45 else None
        if got:
            self.chat(idx, "희귀템이다!!", 2.0)
            self.notify(f"보급 상자에서 {got} 획득! (꾸미기에서 사용)")
            self.dex_add("crate_rare")
            self.play("fanfare")
        else:
            self.chat(idx, random.choice(["간식이 잔뜩!", "나눠 먹자~", "보급품 개봉!"]), 2.0)
            for k in range(3):
                self.drop_snack(x=sn["x"] + (k - 1) * 30 * u, y=sn["y"] - 60 * u)

    def end_visitor(self):
        v = self.visitor
        if v is None:
            return
        for key in ("item", "mic", "bg", "txt"):
            if v.get(key) is not None:
                self.c.delete(v[key])
        for fan in v.get("fans", []):
            self.c.delete(fan["item"])
        tgt = v.get("target")
        if tgt is not None and self.free[tgt]["mode"] == "react":
            self.free[tgt].update({"mode": "idle", "t": 2.0})
        self.visitor = None

    def end_all_events(self):
        self.end_visitor()
        for it in (self.rainbow or {}).get("items", []):
            self.c.delete(it)
        self.rainbow = None
        for m in self.meteors:
            self.c.delete(m["item"])
        self.meteors = []
        self.meteors_t = 0.0

    def event_draw(self, dt):
        """이벤트 진행 + 그리기 (자유 모드)"""
        u, c = self.ui, self.c
        # 유성우
        if self.meteors_t > 0:
            self.meteors_t -= dt
            if random.random() < dt * 2.5:
                x = random.uniform(0.1, 1.0) * self.W
                y = random.uniform(30, 260) * u
                self.meteors.append({"item": c.create_line(x, y, x, y, fill="#fff6c8", width=max(2, int(2 * u))),
                                     "x": x, "y": y, "life": 0.8})
        for m in self.meteors:
            m["life"] -= dt
            m["x"] -= 420 * u * dt
            m["y"] += 210 * u * dt
            c.coords(m["item"], m["x"], m["y"], m["x"] + 60 * u, m["y"] - 30 * u)
            c.tag_raise(m["item"])
            if m["life"] <= 0:
                c.delete(m["item"])
        self.meteors = [m for m in self.meteors if m["life"] > 0]
        # 무지개
        if self.rainbow:
            self.rainbow["t"] -= dt
            for it in self.rainbow["items"]:
                c.tag_lower(it) if hasattr(c, "tag_lower") else None
            if self.rainbow["t"] <= 0:
                for it in self.rainbow["items"]:
                    c.delete(it)
                self.rainbow = None
        v = self.visitor
        if v is None:
            return
        v["t"] += dt
        k = v["kind"]
        if k == "cat":
            if v["state"] == "sit":
                v["sit"] -= dt
                img = self.cat_imgs["sit" + ("" if v["dir"] > 0 else "_L")][0]
                if v["sit"] <= 0:
                    v["state"] = "walk"
            else:
                v["x"] += v["dir"] * 38 * u * dt
                v["anim"] += dt * 5
                img = self.cat_imgs["walk" + ("" if v["dir"] > 0 else "_L")][int(v["anim"]) % 2]
                if random.random() < dt * 0.12 and 0.1 * self.W < v["x"] < 0.9 * self.W:
                    v["state"], v["sit"] = "sit", 3.0
            v["react_t"] -= dt
            if v["react_t"] <= 0:
                v["react_t"] = 1.0
                for r in self.race.runners:
                    f = self.free[r.idx]
                    if f["mode"] in ("idle", "walk", "look", "sit") and abs(f["x"] - v["x"]) < 160 * u and \
                            abs(f["y"] - self.ground_y) < 3 and random.random() < 0.3:
                        f.update({"mode": "react", "t": 2.5, "rpose": random.choice(["crouch", "wave"]), "rx": v["x"]})
                        if random.random() < 0.5:
                            self.chat(r.idx, random.choice(["냥이다!", "귀여워~", "이리 와 냥냥", "털 복슬복슬"]), 1.8)
            c.itemconfigure(v["item"], image=img)
            c.coords(v["item"], v["x"], self.ground_y)
            c.tag_raise(v["item"])
            if v["x"] < -60 * u or v["x"] > self.W + 60 * u:
                self.end_visitor()
            return
        if k == "golden":
            v["x"] += v["dir"] * 150 * u * dt
            v["anim"] += dt * 14
            img = self.golden_imgs["run" + ("" if v["dir"] > 0 else "_L")][int(v["anim"]) % 4]
            c.itemconfigure(v["item"], image=img)
            c.coords(v["item"], v["x"], self.ground_y)
            c.tag_raise(v["item"])
            if random.random() < 0.6:
                self.spawn(v["x"] - v["dir"] * 8 * u, self.ground_y - random.uniform(5, 35) * u,
                           -v["dir"] * random.uniform(20, 60) * u, random.uniform(-40, 10) * u, 0.5,
                           random.choice(["#ffc83d", "#fff3b0"]), 60)
            if v["t"] > 1.0 and not v.get("seen"):
                v["seen"] = True
                self.everyone_react("stand", ["방금 뭐였어?!", "황금 헬멧?!", "빛났어!"], v["x"], 400 * u)
            if v["x"] < -60 * u or v["x"] > self.W + 60 * u:
                self.end_visitor()
            return
        if k == "reporter":
            tgt = v["target"]
            ft = self.free[tgt]
            if v["phase"] == "in":
                goal = ft["x"] + (-v["dir"]) * 26 * u
                if ft["mode"] == "react":
                    ft["rx"] = v["x"]
                if abs(goal - v["x"]) <= 95 * u * dt:
                    v["x"] = goal
                    v["phase"], v["t"] = "talk", 0.0
                    if ft["mode"] in ("idle", "walk", "look", "sit", "stretch", "react") and not ft["held"]:
                        ft.update({"mode": "react", "t": 30.0, "rpose": "stand", "rx": v["x"]})
                    else:
                        v["say"], v["say_t"] = "어 바쁘신가 보네요...", 2.0
                        v["phase"] = "out"
                else:
                    v["dir"] = 1 if goal > v["x"] else -1
                    v["x"] += v["dir"] * 95 * u * dt
                    v["anim"] += dt * 8
                if v["t"] > 45:
                    v["phase"] = "out"
            elif v["phase"] == "talk":
                if ft["mode"] != "react" or ft["held"]:
                    v["say"], v["say_t"] = "어? 어디 가요?", 1.8
                    v["phase"] = "out"
                else:
                    v["dir"] = 1 if ft["x"] > v["x"] else -1
                    step = int(v["t"] / 2.8)
                    if step < len(v["qa"]) * 2 and v.get("step") != step:
                        v["step"] = step
                        q, a = v["qa"][step // 2]
                        if step % 2 == 0:
                            v["say"], v["say_t"] = q, 2.6
                            ft["rpose"] = "stand"                 # 질문 들을 땐 기자 쪽
                        else:
                            self.chat(tgt, a, 2.6)
                            ft["rpose"] = "front"                 # 대답은 카메라(화면) 보고
                    if v["t"] > len(v["qa"]) * 2 * 2.8 + 0.5:
                        v["say"], v["say_t"] = random.choice(["인터뷰 감사합니다!", "좋은 하루 되세요~"]), 2.0
                        ft.update({"mode": "idle", "t": 2.0})
                        v["phase"] = "out"
            else:
                v["dir"] = 1 if v["x"] > self.W / 2 else -1
                v["x"] += v["dir"] * 70 * u * dt
                v["anim"] += dt * 7
                if v["x"] < -60 * u or v["x"] > self.W + 60 * u:
                    self.end_visitor()
                    return
            moving = v["phase"] in ("in", "out") and not (v["phase"] == "talk")
            base = "run" if moving else "stand"
            frames = self.reporter_imgs[base + ("" if v["dir"] > 0 else "_L")]
            c.itemconfigure(v["item"], image=frames[int(v["anim"]) % len(frames)])
            c.coords(v["item"], v["x"], self.ground_y)
            mx = v["x"] + v["dir"] * 7 * u
            my = self.ground_y - self.sh * 0.42
            c.coords(v["mic"], mx - 1.5 * u, my - 3 * u, mx + 1.5 * u, my + 2 * u)
            c.tag_raise(v["item"])
            c.tag_raise(v["mic"])
            v["say_t"] -= dt
            if v["say_t"] > 0 and v["say"]:
                c.itemconfigure(v["txt"], text=v["say"], state="normal")
                c.coords(v["txt"], v["x"], self.ground_y - self.sh - 4 * u)
                bb = c.bbox(v["txt"])
                if bb:
                    c.coords(v["bg"], bb[0] - 3 * u, bb[1] - 1.5 * u, bb[2] + 3 * u, bb[3] + 1.5 * u)
                c.itemconfigure(v["bg"], state="normal")
                c.tag_raise(v["bg"])
                c.tag_raise(v["txt"])
            else:
                c.itemconfigure(v["txt"], state="hidden")
                c.itemconfigure(v["bg"], state="hidden")
            return
        if k == "fans":
            tgt = v["target"]
            ft = self.free[tgt]
            if ft["mode"] != "react" or ft["held"]:
                for fan in v["fans"]:
                    if fan["state"] != "out":
                        fan["state"] = "out"
            front = next((fan for fan in v["fans"] if fan["state"] in ("in", "wait", "sign")), None)
            for fan in v["fans"]:
                if fan["state"] == "in":
                    goal = fan["spot"]
                    if abs(goal - fan["x"]) <= 60 * u * dt:
                        fan["x"], fan["state"] = goal, "wait"
                    else:
                        fan["dir"] = 1 if goal > fan["x"] else -1
                        fan["x"] += fan["dir"] * 60 * u * dt
                        fan["anim"] += dt * 6
                elif fan["state"] == "out":
                    fan["dir"] = v["side"]
                    fan["x"] += fan["dir"] * 70 * u * dt
                    fan["anim"] += dt * 6
            if front is not None and front["state"] == "wait":
                # 줄 맨 앞 팬이 사인 받으러 가까이
                goal = ft["x"] + v["side"] * 18 * u
                if abs(front["x"] - goal) > 2 * u:
                    front["dir"] = 1 if goal > front["x"] else -1
                    front["x"] += front["dir"] * 50 * u * dt
                    front["anim"] += dt * 6
                else:
                    front["state"], front["t"] = "sign", 0.0
                    ft["rpose"] = "wave"
            if front is not None and front["state"] == "sign":
                front["t"] += dt
                if front["t"] > 1.6:
                    self.spawn_image(front["x"], self.ground_y - 30 * u, self.heart_img, 0, -45 * u, 1.0)
                    self.chat(tgt, random.choice(["응원 고마워요!", "사인 여기요~", "또 와요!", "고마워!"]), 1.6)
                    front["state"] = "out"
                    v["served"] += 1
                    ft["rpose"] = "stand"
                    for fan in v["fans"]:
                        if fan["state"] == "wait":
                            fan["spot"] -= v["side"] * 16 * u
                            fan["state"] = "in"
            for fan in v["fans"]:
                d_ = fan.get("dir", -v["side"])
                moving = fan["state"] in ("in", "out") or (fan["state"] == "wait" and fan is front)
                frames = self.fan_imgs[fan["img"] + ("" if d_ > 0 else "_L")]
                c.itemconfigure(fan["item"], image=frames[int(fan["anim"]) % 2 if moving else 0])
                c.coords(fan["item"], fan["x"], self.ground_y)
                c.tag_raise(fan["item"])
            gone = all(fan["state"] == "out" and (fan["x"] < -60 * u or fan["x"] > self.W + 60 * u) for fan in v["fans"])
            if gone or v["t"] > 70:
                if v["served"]:
                    self.md(tgt)["happy"] = 60.0
                    self.chat(tgt, random.choice(["팬 사인회 끝!", "인기 실감 중~", "나 스타야?"]), 2.0)
                self.end_visitor()

    # --- 개러지 ---
    def enter_garage(self, idx):
        f = self.free[idx]
        f["mode"] = "home"
        f["t"] = random.uniform(10, 25)
        f["say"], f["chat_t"] = None, 0.0
        self.door_t = 0.8
        self.play("door")

    def leave_garage(self, idx, call=False):
        f = self.free[idx]
        if f["mode"] != "home":
            return
        if f.get("stay") and not call:
            return
        f.update({"mode": "idle", "t": 2.0, "x": self.garage_x + random.uniform(-6, 6) * self.ui,
                  "y": float(self.ground_y), "night_stay": False})
        f["dir"] = random.choice([-1, 1])
        self.door_t = 0.8
        if call:
            self.chat(idx, random.choice(["나왔다!", "불렀어?", "기상!"]), 1.6)
        else:
            self.chat(idx, random.choice(["잘 잤다!", "정비 끝!", "좋은 아침~"]) if not self.night_hours()
                      else random.choice(["정비 끝!", "다시 놀자"]), 1.6)

    def set_garage(self, on):
        if on == self.settings["garage"]:
            return
        if not on:
            self.call_everyone_out()             # 안에 있던 애들은 다 밖으로
            self.clean_mode = False
            for r in self.race.runners:
                f = self.free[r.idx]
                if f["mode"] == "go_home":
                    f["mode"], f["t"] = "idle", 1.0
        self.settings["garage"] = on
        self.refresh_platforms()
        self.door_t = 0.8
        self.play("door")
        if on and not self.racing_on:
            calm = [r.idx for r in self.race.runners if self.free[r.idx]["mode"] in ("idle", "walk", "look", "sit")]
            if calm:
                self.chat(random.choice(calm), random.choice(["개러지 돌아왔다!", "우리 집이다~"]), 1.8)
        self.persist()

    def send_everyone_home(self):
        if self.racing_on:
            return
        if not self.settings["garage"]:
            self.set_garage(True)
        self.clean_mode = True
        self.clean_t = 12.0
        for d in list(self.duos):
            self.end_duo(d)
        for gr in list(self.groups):
            self.end_group(gr)
        first = True
        for r in self.race.runners:
            f = self.free[r.idx]
            if f["held"]:
                continue
            f["stay"] = True                      # 이미 안에서 자는 애도 계속 머물게
            if f["mode"] == "home":
                continue
            if abs(f["y"] - self.ground_y) < 3 and f["mode"] not in ("fall", "jump", "climb"):
                f["mode"], f["t"] = "go_home", 30
            else:
                # 창 위에 있으면 뛰어내려서 합류
                f.update({"mode": "fall", "vy": -200 * self.ui,
                          "vx": (1 if self.garage_x > f["x"] else -1) * 120 * self.ui})
            if first:
                self.chat(r.idx, random.choice(["집합!", "다들 들어가자~", "정리 시간!"]), 1.6)
                first = False

    def call_everyone_out(self):
        self.clean_mode = False
        for r in self.race.runners:
            self.free[r.idx]["stay"] = False
            self.leave_garage(r.idx, call=True)

    def free_pose(self, r):
        f = self.free[r.idx]
        t = self.race.t
        m = f["mode"]
        if m == "duo" and not f["held"]:
            name, fr = f.get("dpose", ("stand", 0))
            if f["dir"] < 0:
                name += "_L"
            return name, fr
        if not f["held"] and m in ("party", "eat", "to_snack", "go_home", "follow") or \
                (not f["held"] and f.get("fpose") == "run" and m in ("idle", "look", "walk")):
            if m == "party":
                name, fr = "celebrate", int(t * 3 + r.idx) % 2
            elif m == "eat":
                name, fr = "front_eat", int(t * 3 + r.idx) % 2
            elif m == "go_home" and abs(f["x"] - self.garage_x) < 24 * self.ui:
                name, fr = "back", 0                     # 개러지 문으로 들어가는 뒷모습
            elif m in ("to_snack", "go_home") or f.get("fpose") == "run":
                name, fr = "run", int(f["anim"]) % 4
            else:
                name, fr = "stand", 0
            f["fpose"] = None
            if f["dir"] < 0:
                name += "_L"
            return name, fr
        if m == "react" and not f["held"]:
            name = f.get("rpose", "stand")
            fr = int(t * 3) % 2 if name in ("wave", "stretch", "front_wave", "back_point", "front_cheer") else 0
            if f["dir"] < 0:
                name += "_L"
            return name, fr
        if m == "slip" and not f["held"]:
            el = 1.6 - f["t"]
            name, fr = ("tumble", int(el * 10) % 4) if el < 0.7 else ("sit", 0)
            if f["dir"] < 0:
                name += "_L"
            return name, fr
        if m == "dizzy" and not f["held"]:
            k = int(t * 2.5) % 3
            name, fr = (("stand", 0), ("stand_look", 0), ("bent", 0))[k]
            if f["dir"] < 0:
                name += "_L"
            return name, fr
        if f["held"] or m == "fall":
            name, fr = "dangle", int(t * 8) % 2
        elif m == "jump":
            name, fr = "jump", 1
        elif m == "land":
            name, fr = "crouch", 0
        elif m in ("walk", "jog", "go", "to_climb"):
            name, fr = "run", int(f["anim"]) % 4
        elif m in ("watch", "carry") and not f["held"]:
            if m == "watch" and abs(f["x"] - f.get("wx", f["x"])) <= 2 * self.ui:
                name = f.get("wpose", "back")
                fr = int(t * 2.5 + r.idx) % 2 if name == "front_cheer" else 0
            else:
                name, fr = "run", int(f["anim"]) % 4
        elif m == "desk":
            race = self.race
            if f.get("sip_t", 0) > 0:
                name, fr = "desk_sip", 0                       # 머그컵 한 모금
            elif race.t - self.last_key_t < 0.35:
                name, fr = "desk_type", int(t * 10) % 2         # 내가 키보드 치면 같이 타닥타닥
            elif race.t - self.last_mouse_t < 0.35:
                name, fr = "desk_mouse", int(t * 6) % 2         # 마우스 움직이면 마우스질
            else:
                name, fr = "desk_idle", 0
        elif m == "to_desk":
            name, fr = "run", int(f["anim"]) % 4
        elif m == "climb":
            name, fr = "back_climb", int(f["anim"]) % 2
        elif self.wave_t.get(r.idx, 0) > 0:
            name, fr = "front_wave", int(t * 4) % 2      # 클릭하면 나를 보고 손 흔듦
        elif f.get("chat_t", 0) > 0 and f.get("owner") and m in ("idle", "look", "sit", "walk", "jog"):
            name, fr = "front", 0                        # 나한테 말 걸 땐 정면
        elif m == "wave":
            name, fr = "wave", int(t * 3) % 2
        elif m == "look":
            name, fr = ("stand_look" if int(t * 1.2 + r.idx) % 2 else "stand"), 0
        elif m == "sleep":
            name, fr = ("lie", 0) if (r.idx + int(f.get("x", 0))) % 3 else ("sit", 0)
        elif m == "sit":
            name, fr = "sit", 0
        elif m == "stretch":
            name, fr = "stretch", int(t * 2) % 2
        elif m == "idle" and f.get("act"):
            a, at = f["act"], f.get("act_t", 0.0)
            if a == "dance":
                name, fr = [("wave", 0), ("front_cheer", 0), ("wave", 1), ("celebrate", 0),
                            ("front_wave", 1), ("stand", 0)][int(at * 3) % 6]
            elif a == "pushup":
                name, fr = "pushup", int(at / 0.4) % 2
            elif a == "phone":
                name, fr = "front_phone", int(at * 1.5) % 2
            elif a == "yawn":
                name, fr = ("front_cheer", 0) if at < 1.1 else ("front", 0)
            elif a == "sneeze":
                name, fr = ("crouch", 0) if at < 0.8 else ("jump", 1) if at < 1.1 else ("stand", 0)
            else:
                name, fr = ("back_point", int(at * 2) % 2) if int(at) % 3 == 0 else ("back", 0)
        elif m == "idle" and int(t * 0.35 + r.idx * 1.7) % 7 == 0:
            name, fr = "front", 0                        # 가끔 화면 쪽을 쳐다봄
        else:
            name, fr = "stand", 0
        if f["dir"] < 0:
            name += "_L"
        return name, fr

    # ---------------- 입력 ----------------
    def _motion_fallback(self, e):
        if self._mx is not None:
            self.race.add_input(mouse_dist=math.hypot(e.x_root - self._mx[0], e.y_root - self._mx[1]))
        self._mx = (e.x_root, e.y_root)

    def poll_input(self):
        if not IS_WIN:
            return
        tick = last_input_tick()
        cur = cursor_pos()
        if tick != self.last_tick:
            dist = math.hypot(cur[0] - self.last_cursor[0], cur[1] - self.last_cursor[1])
            if dist > 0.5:
                self.race.add_input(mouse_dist=dist / self.ui)
                self.last_mouse_t = self.race.t
            else:
                self.race.add_input(keys=1)
                self.last_key_t = self.race.t
            self.last_tick = tick
        self.last_cursor = cur

    # ---------------- 위치 / 포즈 ----------------
    def race_s(self, pos):
        L = self.race.lap_len
        return ((pos % L) / L) * self.trackp.L

    def pit_lateral(self, r):
        """레이스 레인 -> 피트 레인(달리는 줄) -> 자기 박스 -> 다시 레인 / 아니면 None"""
        race = self.race
        L = race.lap_len
        racing = self.lane_px(r.lane_y)
        merge = race.pit_merge * L
        box_in = race.pit_gap * L * 0.8
        if r.pit_t > 0:
            return self.pit_lat
        if r.pit_go:
            to_box = (race.box_frac(r) * L - (r.pos % L)) % L
            entry_to_box = ((race.box_frac(r) - race.lane_entry_frac()) % 1.0) * L
            if to_box >= entry_to_box:
                return None
            prog = entry_to_box - to_box
            f_in = min(1.0, prog / merge)
            g = min(1.0, max(0.0, 1.0 - to_box / box_in))
            lane = racing + (self.fast_lat - racing) * f_in
            return lane + (self.pit_lat - lane) * g
        if r.pit_exit_left > 0:
            total = ((race.lane_exit_frac() - race.box_frac(r)) % 1.0) * L
            gone = total - r.pit_exit_left
            g = max(0.0, 1.0 - gone / box_in)
            h = min(1.0, r.pit_exit_left / merge)
            lane = self.fast_lat + (self.pit_lat - self.fast_lat) * g
            return racing + (lane - racing) * h
        return None

    def pit_factor(self, r):
        lat = self.pit_lateral(r)
        return 0.0 if lat is None else 1.0

    def car_xy(self, r):
        lat = self.pit_lateral(r)
        if lat is None:
            lat = self.lane_px(r.lane_y)
        return self.trackp.point(self.race_s(r.pos), lat)

    def place_pit(self, s_override=None):
        c, u, tp = self.c, self.ui, self.trackp
        race = self.race
        sp = s_override if s_override is not None else race.pit_frac * tp.L
        n = Race.N_BOXES
        half = ((n - 1) / 2 + 0.6) * self.box_len
        mid = (self.fast_lat + self.pit_lat) / 2
        pts = []
        k = -half
        while k <= half:
            x, y, _d = tp.point(sp + k, mid)
            pts += [x, y]
            k += 8
        c.coords(self.pit_lane, *pts)
        # 팀 순서대로 박스
        by_team = {}
        for d in self.drivers:
            by_team.setdefault(d.get("team_idx", 0) % n, d)
        for slot in range(n):
            off = (slot - (n - 1) / 2) * self.box_len
            bx, by, dr = tp.point(sp + off, self.pit_lat)
            hl, hw = self.box_len * 0.46, self.car_w * 0.7
            if dr in ("up", "down"):
                hl, hw = hw, hl
            c.coords(self.pit_boxes[slot], bx - hl, by - hw, bx + hl, by + hw)
            d = by_team.get(slot)
            c.itemconfigure(self.pit_boxes[slot], outline=self.bubble_color(self.drivers.index(d)) if d else "#5b6472")
            c.coords(self.pit_box_txt[slot], bx, by)          # 팀 코드는 박스 바닥에 (차가 오면 가려짐)
            c.itemconfigure(self.pit_box_txt[slot], text=d["code"] if d else "")
        tx, ty, _d = tp.point(sp, self.pit_lat + self.car_w * 2.4 + 8 * u)
        c.coords(self.pit_txt, tx, ty)
        c.coords(self.pit_bg, tx - 12 * u, ty - 7 * u, tx + 12 * u, ty + 7 * u)

    def start_pit_drag(self, e):
        self.pit_drag = {"x": e.x, "y": e.y, "s": self.race.pit_frac * self.trackp.L}

    def move_pit_drag(self, e):
        if not self.pit_drag:
            return
        self.pit_drag["s"] = self.trackp.nearest_s(e.x, e.y)
        self.place_pit(self.pit_drag["s"])

    def end_pit_drag(self, e):
        if not self.pit_drag:
            return
        sp = self.trackp.nearest_s(e.x, e.y)
        self.pit_drag = None
        frac = (sp / self.trackp.L) % 1.0
        self.race.pit_frac = frac
        self.settings["pit_spot"] = round(frac, 4)
        self.place_pit()
        self.play("pop")
        self.persist()

    def track_xy(self, r):
        x, y, _d = self.car_xy(r)
        return x, y

    def podium_floor(self):
        """포디움 바닥: 레이스 땐 아래쪽 직선 안쪽"""
        if getattr(self, "trackp", None) is not None and self.racing_on:
            return self.trackp.bounds[3] - self.pit_lat - self.car_w * 2.2
        return self.ground_y

    def podium_spots(self):
        u = self.ui
        cx = self.W * 0.5
        bw = int(46 * u)
        return {0: (cx, int(34 * u)), 1: (cx - bw, int(24 * u)), 2: (cx + bw, int(16 * u))}, bw

    def pose_for(self, r):
        race = self.race
        t = race.t
        is_p = r.idx == race.player_idx
        if r.held:
            return "dangle", int(t * 8) % 2
        if r.idx in self.fx:
            return "dangle", 0
        if race.state == Race.GRID:
            if race.lights() > 0:
                return "crouch", 0
            ph = (t * 0.6 + r.warm) % 4
            if ph < 1:
                return "jump", int(t * 4) % 2
            if ph < 2:
                return "stretch", int(t * 2) % 2
            if ph < 3:
                return ("stand_look" if int(t * 1.5) % 2 else "stand"), 0
            return "stand", 0
        if race.state == Race.RESULTS:
            res = race.last_result or {}
            pod = res.get("podium", [])
            if r.idx in pod:
                p = pod.index(r.idx)
                if p == 0:
                    return "front_trophy", int(t * 3) % 2       # 1위는 트로피 번쩍
                if p == 1:
                    return "front_cheer", int(t * 2.5 + 1) % 2
                return "front_wave", int(t * 3) % 2
            if self.wave_t.get(r.idx, 0) > 0:
                return "run_wave", int(r.anim) % 4
            return "run", int(r.anim) % 4
        # 레이스 중
        if race.red_t > 0:
            return ("stand_look" if int(t * 0.8 + r.idx) % 3 == 0 else "stand"), 0
        if race.relight_t > 0:
            return ("crouch", 0) if race.lights() > 0 else ("stand", 0)
        if r.spin_t > 0:
            el = SPIN_TIME - r.spin_t
            if el < 1.0:
                return "tumble", int(el * 10) % 4
            if el < 2.1:
                return "sit", 0
            return "crouch", 0
        if r.pit_t > 0:
            return "stand", 0
        if r.finished_at is not None:
            if race.finish_order and race.finish_order[0] == r.idx and race.clock - r.finished_at < 6:
                return "celebrate", int(t * 3) % 2
            return "run_wave", int(r.anim) % 4
        wv = self.wave_t.get(r.idx, 0) > 0
        if r.speed < 3:
            if is_p and race.idle > 8:
                return "sit", 0
            if is_p and race.idle > 1.5:
                return "bent", int(t * 2) % 2
            return ("wave", int(t * 3) % 2) if wv else ("stand", 0)
        if wv:
            return "run_wave", int(r.anim) % 4
        if r.look_t > 0:
            return "run_look", int(r.anim) % 4
        return "run", int(r.anim) % 4

    # ---------------- 그리기 ----------------
    def show(self, item, on=True):
        self.c.itemconfigure(item, state="normal" if on else "hidden")

    def draw(self, dt):
        if self.racing_on:
            for it in self.R:
                self.show(it["chat"], False)
                self.show(it["chat_bg"], False)
                for st in it["stars"]:
                    self.show(st, False)
                self.show(it["hat"], False)
                self.show(it["pom"], False)
                self.show(it["scarf"], False)
                self.show(it["tail"], False)
                self.show(it["ptr"], False)
                self.show(it["img"])
            self.show(self.desk_item, False)
            self.show(self.chair_item, False)
            self.show(self.mug_item, False)
            self.show(self.tv_item, False)
            self.show(self.cake_item, False)
            for gi in (self.garage_item, self.garage_sign, self.moon):
                self.show(gi, False)
            self.draw_winter(dt)
            self.draw_race(dt)
        else:
            self.draw_free(dt)

    def winter(self):
        return winter_on(self.settings["winter"])

    def draw_winter(self, dt, band=False):
        c, u = self.c, self.ui
        on = self.winter()
        top = self.ground_y - RACE_BAND * u if band else 0
        for k, it in enumerate(self.snow_items):
            if True:                                   # 내리는 눈은 끔 (눈사람·눈싸움은 그대로)
                self.show(it, False)
                continue
            p = self.snow_pos[k]
            p[3] += dt * 1.5
            p[1] += p[2] * u * dt
            p[0] += math.sin(p[3]) * 12 * u * dt
            if p[1] > self.ground_y or p[1] < top - 10:
                p[0], p[1] = random.uniform(0, self.W), top + random.uniform(-10, 0)
            sz = (1.5 if p[2] < 40 else 2.5) * u
            c.coords(it, p[0], p[1], p[0] + sz, p[1] + sz)
            self.show(it)
            c.tag_raise(it)
        caps = []                                      # 창 위에 쌓이는 눈도 끔
        for k, it in enumerate(self.snow_caps):
            if k < len(caps):
                a, z, py = caps[k]
                c.coords(it, a + 2 * u, py - 1 * u, z - 2 * u, py - 1 * u)
                self.show(it)
                c.tag_raise(it)
            else:
                self.show(it, False)
        for sm in self.snowmen:
            for it in sm["items"]:
                self.show(it, on and not band)

    SCARF_ROW = {"run": (0, -1, 0, -1), "jump": (0, -3), "crouch": (2,), "bent": (2, 3), "sit": (4,),
                 "celebrate": (0, -3), "stretch": (0, -1), "stand": (0,), "stand_look": (0,), "wave": (0, 0),
                 "run_look": (0, -1, 0, -1), "run_wave": (0, -1, 0, -1),
                 "front": (0,), "front_wave": (0, 0), "front_cheer": (0, -3), "front_eat": (0, 0),
                 "front_selfie": (0,), "front_trophy": (0, -1), "front_phone": (0, 0),
                 "back": (0,), "back_point": (0, -1), "back_climb": (0, -1)}

    def draw_scarf(self, r, it, x, y, pose, fr, dirn):
        c, u = self.c, self.ui
        base = pose[:-2] if pose.endswith("_L") else pose
        rows = self.SCARF_ROW.get(base)
        if not self.winter() or rows is None:
            self.show(it["scarf"], False)
            self.show(it["tail"], False)
            return
        s_ = self.scale
        ny = y - self.sh + (OY + 8 + rows[fr % len(rows)]) * s_
        x0 = x - self.sw / 2 + (OX + 3) * s_
        x1 = x - self.sw / 2 + (OX + 9) * s_
        col = r.d.get("suit2", "#e0242f")
        if col.lower() in ("#ffffff", "#f4f4f4", "#efe6cf", "#f2f2f2"):
            col = r.d.get("helmet", "#e0242f")
        c.coords(it["scarf"], x0, ny, x1, ny + 2 * s_)
        flap = math.sin(self.race.t * 9 + r.idx) * 1.5 * u
        # 꼬리는 등 쪽 끝에 딱 붙어서 펄럭 (왼쪽을 볼 땐 오른쪽 끝에)
        if base.startswith(("front", "back")):
            # 정면/뒷모습: 꼬리가 앞으로 늘어짐
            c.coords(it["tail"], x0 + 1 * s_, ny + 1 * s_, x0 + 3 * s_, ny + 5 * s_ + abs(flap) * 0.5)
        else:
            tx0, tx1 = (x0 - 3 * s_, x0 + 1 * s_) if dirn >= 0 else (x1 - 1 * s_, x1 + 3 * s_)
            c.coords(it["tail"], tx0, ny + 1 * s_ + flap, tx1, ny + 3 * s_ + flap)
        for k in ("scarf", "tail"):
            c.itemconfigure(it[k], fill=col)
            self.show(it[k])

    def bubble_color(self, idx):
        """말풍선 테두리 = 그 드라이버 팀 색 (너무 밝으면 진하게)"""
        col = self.drivers[idx].get("suit", "#15171d")
        try:
            rr, gg, bb = int(col[1:3], 16), int(col[3:5], 16), int(col[5:7], 16)
            if rr * 0.3 + gg * 0.59 + bb * 0.11 > 200:
                return "#15171d"
        except ValueError:
            return "#15171d"
        return col

    @staticmethod
    def _hit(a, b, gap):
        return not (a[2] + gap <= b[0] or b[2] + gap <= a[0] or a[3] + gap <= b[1] or b[3] + gap <= a[1])

    def place_box(self, box, placed, prefer_up=True):
        """다른 상자와 안 겹치는 위/아래 위치를 찾아서 dy를 돌려줌"""
        gap = 2 * self.ui
        best = None
        for up in ((True, False) if prefer_up else (False, True)):
            dy = 0.0
            for _ in range(40):
                b = (box[0], box[1] + dy, box[2], box[3] + dy)
                hits = [p for p in placed if self._hit(b, p, gap)]
                if not hits:
                    break
                if up:
                    dy = min(p[1] for p in hits) - gap - box[3]
                else:
                    dy = max(p[3] for p in hits) + gap - box[1]
            b = (box[0], box[1] + dy, box[2], box[3] + dy)
            if b[1] >= 0 and b[3] <= self.H and not any(self._hit(b, p, gap) for p in placed):
                return dy
            if best is None:
                best = dy
        return best or 0.0

    def draw_ptr(self, it, box, anchor, color):
        """밀려난 말풍선/이름표에서 주인까지 꼬리선"""
        ax, ay = anchor
        cx = min(max(ax, box[0] + 3), box[2] - 3)
        cy = box[3] if ay > box[3] else box[1] if ay < box[1] else None
        if cy is None or abs(ay - cy) < 4 * self.ui:
            self.show(it["ptr"], False)
            return
        self.c.coords(it["ptr"], cx, cy, ax, ay)
        self.c.itemconfigure(it["ptr"], fill=color)
        self.show(it["ptr"])
        self.c.tag_raise(it["ptr"])

    def layout_bubbles(self, bubbles, placed=None, keep=()):
        """말풍선이 겹치면 위로 쌓고, 꼬리선으로 누가 말했는지 이어줌"""
        c, u = self.c, self.ui
        placed = list(placed or [])
        used = set()
        p = 3 * u
        # 중요한 말(나한테 하는 말)부터, 그다음 주인 머리 높이 순서
        for idx, x, y, anchor, _pri in sorted(bubbles, key=lambda b: (-b[4], -b[2])):
            it = self.R[idx]
            used.add(idx)
            c.coords(it["chat"], x, y)
            self.show(it["chat"])                # 숨긴 글자는 bbox가 안 나와서 먼저 보이게
            bb = c.bbox(it["chat"])
            if not bb:
                continue
            box = [bb[0] - p, bb[1] - p / 2, bb[2] + p, bb[3] + p / 2]
            dx = 0.0
            if box[0] < 2:
                dx = 2 - box[0]
            elif box[2] > self.W - 2:
                dx = self.W - 2 - box[2]
            box = [box[0] + dx, box[1], box[2] + dx, box[3]]
            dy = self.place_box(box, placed)
            box = (box[0], box[1] + dy, box[2], box[3] + dy)
            placed.append(box)
            c.coords(it["chat"], x + dx, y + dy)
            c.coords(it["chat_bg"], *box)
            self.show(it["chat_bg"])
            self.show(it["chat"])
            c.tag_raise(it["chat_bg"])
            c.tag_raise(it["chat"])
            self.draw_ptr(it, box, anchor, self.bubble_color(idx))
        for k in used:                       # 꼬리선은 말풍선 뒤로
            c.tag_raise(self.R[k]["chat_bg"])
            c.tag_raise(self.R[k]["chat"])
        for k, it in enumerate(self.R):
            if k not in used and k not in keep:
                self.show(it["ptr"], False)
        return placed

    def draw_free(self, dt):
        c, race, u = self.c, self.race, self.ui
        self.draw_winter(dt)
        for it in self.rain_items:
            self.show(it, False)
        self.show(self.sc_item, False)
        self.show(self.sc_label, False)
        for it in self.gantry + self.lights_items + [self.big_flag_item]:
            self.show(it, False)
        for it in self.R:
            self.show(it["car"], False)
        bubbles = []
        # 집중 모드 책상
        if self.focus_on():
            s_ = self.scale
            dx = self.desk_x
            c.coords(self.desk_item, dx - self.sw / 2 + 15 * s_, self.ground_y)
            typing = race.t - self.last_key_t < 0.35
            c.itemconfigure(self.desk_item, image=self.desk_imgs[int(race.t * 4) % 2 if typing else 0])
            c.coords(self.chair_item, dx - 0.5 * s_, self.ground_y)
            c.coords(self.mug_item, dx - self.sw / 2 + (15 + 13) * s_, self.ground_y - 8 * s_)
            pf = self.free.get(race.player_idx, {})
            self.show(self.mug_item, not (pf.get("mode") == "desk" and pf.get("sip_t", 0) > 0))
            c.tag_raise(self.mug_item)
            self.show(self.desk_item)
            self.show(self.chair_item)
            c.tag_raise(self.chair_item)
            c.tag_raise(self.desk_item)
        else:
            self.show(self.desk_item, False)
            self.show(self.chair_item, False)
            self.show(self.mug_item, False)
        # 개러지
        self.door_t = max(0.0, self.door_t - dt)
        c.itemconfigure(self.garage_item, image=self.garage_imgs[1 if self.door_t > 0 else 0])
        for gi in (self.garage_item, self.garage_sign):
            self.show(gi, self.settings["garage"])
        inside = sum(1 for f in self.free.values() if f["mode"] == "home") if self.settings["garage"] else 0
        if inside and self.night_hours() and random.random() < dt * 0.8:
            self.spawn_text(self.garage_x + random.uniform(-20, 20) * u, self.garage_roof[2] - 6 * u, "z",
                            random.uniform(5, 15) * u, -25 * u, 2.0)
        # 추석 보름달
        if any(k == "chuseok" for k, _ in self.events):
            mx, my, mr = self.W - 120 * u, 110 * u, 34 * u
            c.coords(self.moon, mx - mr, my - mr, mx + mr, my + mr)
            self.show(self.moon)
        else:
            self.show(self.moon, False)
        hat_key = next((k for k, _ in self.events if k in HAT_COLORS), None)
        order = sorted(race.runners, key=lambda r: (self.free[r.idx]["held"], r.idx == race.player_idx))
        for r in order:
            it, f = self.R[r.idx], self.free[r.idx]
            x, y = f["x"], f["y"]
            if f["mode"] == "home":
                for key in ("img", "label", "chat", "chat_bg", "hat", "pom", "tire", "flag", "scarf", "tail"):
                    self.show(it[key], False)
                for item in it["stars"] + it["wind"] + it["crew"] + it["beam"]:
                    self.show(item, False)
                if r.idx == race.player_idx:
                    c.coords(self.you_tag, self.garage_x, self.garage_roof[2] - 4 * u)
                continue
            self.show(it["img"])
            if f["held"] and self.drag and self.drag.get("idx") == r.idx:
                x, y = self.held_xy(self.drag["mx"], self.drag["my"])
            pose, fr = self.free_pose(r)
            if f["mode"] == "desk" and not f["held"]:
                y -= CHAIR_RAISE * self.scale                    # 의자 위에 앉음
            frames = self.sprites[r.idx][pose]
            c.itemconfigure(it["img"], image=frames[fr % len(frames)])
            c.coords(it["img"], x, y)
            top = y - self.sh + 2 * self.scale
            tagger = any(gr["kind"] == "tag" and gr.get("it") == r.idx for gr in self.groups)
            mark = self.MOOD_MARK[self.mood_of(r.idx)]
            c.itemconfigure(it["label"], text=("술래 " + r.d["code"]) if tagger else r.d["code"] + mark,
                            fill="#ff5a5a" if tagger else ("#ffd84a" if r.idx == race.player_idx else "#e9ecf2"))
            c.coords(it["label"], x, top)
            self.show(it["label"])
            for key in ("tire", "flag"):
                self.show(it[key], False)
            for item in it["wind"] + it["crew"]:
                self.show(item, False)
            moving = pose.startswith("run")
            self.draw_scarf(r, it, x, y, pose, fr, f["dir"])
            if self.winter() and random.random() < (0.05 if f["chat_t"] > 0 else 0.004):
                fx_ = x + (1 if f["dir"] >= 0 else -1) * 7 * self.scale
                self.spawn(fx_, y - self.sh + (OY + 5) * self.scale, (1 if f["dir"] >= 0 else -1) * 25 * u,
                           -10 * u, 0.6, "#eef4ff", -20)
            for k, b in enumerate(it["beam"]):
                if False:
                    by = y - self.sh + (OY + 4) * self.scale + k * 3 * u
                    side = 1 if f["dir"] >= 0 else -1
                    bx = x + side * (OX + 12 - CW / 2) * self.scale
                    c.coords(b, bx, by, bx + side * 16 * u, by + (k * 2 - 1) * 3 * u)
                    self.show(b)
                else:
                    self.show(b, False)
            c.tag_raise(it["img"])
            for item in it["beam"]:
                c.tag_raise(item)
            c.tag_raise(it["scarf"])         # 목도리는 몸 위에 (안 그러면 꼬리만 둥둥 떠 보임)
            c.tag_raise(it["tail"])
            c.tag_raise(it["label"])
            # 파티 모자
            anchor = self.head_anchor(r.d, pose, fr) if hat_key and not f["held"] else None
            if anchor is not None:
                main, tip = HAT_COLORS[hat_key]
                if main is None:
                    main = ["#ff4fa0", "#38b6ff", "#9be000", "#ffd400", "#b9a3ff"][r.idx % 5]
                # 실제 그림에서 헬멧 꼭대기를 찾아서 그 위에 씌움 (점프·앉기·걷기 흔들림 다 따라감)
                hx = x + anchor[0] * self.scale
                hy = y - self.sh + anchor[1] * self.scale
                c.coords(it["hat"], hx - 5 * u, hy + 1 * u, hx + 5 * u, hy + 1 * u, hx + 1 * u, hy - 11 * u)
                c.itemconfigure(it["hat"], fill=main)
                c.coords(it["pom"], hx - 2 * u, hy - 14 * u, hx + 3 * u, hy - 9 * u)
                c.itemconfigure(it["pom"], fill=tip)
                self.show(it["hat"])
                self.show(it["pom"])
                c.tag_raise(it["hat"])
                c.tag_raise(it["pom"])
                c.coords(it["label"], x, top - 13 * u)
            else:
                self.show(it["hat"], False)
                self.show(it["pom"], False)
            # 어지러움 별
            dz = f["mode"] == "dizzy" or (f["held"] and self.dizzy.get(r.idx, 0) >= 3)
            for k, st in enumerate(it["stars"]):
                if dz:
                    ang = race.t * 6 + k * 2.094
                    sx = x + math.cos(ang) * 10 * u
                    sy = top - 3 * u + math.sin(ang) * 3 * u
                    sz = 2 * u
                    c.coords(st, sx - sz, sy - sz, sx + sz, sy + sz)
                    self.show(st)
                    c.tag_raise(st)
                else:
                    self.show(st, False)
            # 말풍선
            if f["chat_t"] > 0 and f["say"]:
                owner = f.get("owner")
                c.itemconfigure(it["chat"], text=f["say"], fill="#15171d")
                c.itemconfigure(it["chat_bg"], fill="#ffe27a" if owner else "#ffffff",
                                outline=self.bubble_color(r.idx))
                bubbles.append((r.idx, x, top - 13 * u, (x, top - 2 * u), 2 if owner else 1))
            else:
                self.show(it["chat_bg"], False)
                self.show(it["chat"], False)
            if r.idx == race.player_idx:
                c.coords(self.you_tag, x, top - (24 if f["chat_t"] > 0 else 11) * u)
                c.tag_raise(self.you_tag)
                self.player_xy = (x, top - 11 * u)
        self.layout_bubbles(bubbles)
        self.show(self.radio_bg, False)
        self.show(self.radio_txt, False)
        self.event_draw(dt)
        self.draw_particles(dt)
        self.draw_hud()

    def draw_race(self, dt):
        c, race, u = self.c, self.race, self.ui
        # 비
        for k, it in enumerate(self.rain_items):
            if race.raining:
                p = self.rain_pos[k]
                p[0] -= 60 * u * dt
                p[1] += 260 * u * dt
                if p[1] > self.ground_y or p[1] < -30 * u:
                    p[0] = random.uniform(0, self.W + 40)
                    p[1] = random.uniform(-20 * u, 0) if random.random() < 0.6 else random.uniform(0, self.ground_y)
                c.coords(it, p[0], p[1], p[0] - 2 * u, p[1] + 7 * u)
                self.show(it)
            else:
                self.show(it, False)

        # 세이프티카
        if race.sc_pos is not None:
            x, y, dr = self.trackp.point(self.race_s(race.sc_pos), self.lane_px(6))
            c.itemconfigure(self.sc_item, image=self.sc_car[int(race.t * 4) % 2][dr])
            c.coords(self.sc_item, x, y)
            self.show(self.sc_item)
            c.tag_raise(self.sc_item)
            nx_, ny_, _a, _b = self.trackp.normal(self.race_s(race.sc_pos))
            c.coords(self.sc_label, x + nx_ * self.car_w * 1.5, y + ny_ * self.car_w * 1.5)
            self.show(self.sc_label)
            c.tag_raise(self.sc_label)
        else:
            self.show(self.sc_item, False)
            self.show(self.sc_label, False)

        # 출발 신호등
        vis = race.gantry_visible()
        lit = race.lights()
        for it in self.gantry:
            self.show(it, vis)
            c.tag_raise(it)
        for k, it in enumerate(self.lights_items):
            c.itemconfigure(it, fill="#ff2020" if k < lit else "#3a1416")
            self.show(it, vis)
            c.tag_raise(it)
        # 깃발
        flag = None
        if race.state == Race.RACE and (race.red_t > 0 or race.relight_t > 0):
            flag = "red"
        elif race.state == Race.RACE and (race.yellow_t > 0 or race.sc_t > 0):
            flag = "yellow"
        if flag:
            c.itemconfigure(self.big_flag_item, image=self.big_flags[flag][int(race.t * 4) % 2])
            self.show(self.big_flag_item)
            c.tag_raise(self.big_flag_item)
        else:
            self.show(self.big_flag_item, False)

        res = race.last_result or {}
        spots, _bw = self.podium_spots()
        pod = res.get("podium", []) if race.state == Race.RESULTS else []

        order = sorted(race.runners, key=lambda r: (r.idx == race.player_idx or r.held, -r.lane_y))
        floor = self.podium_floor()
        bubbles = []
        tags = []
        for r in order:
            it = self.R[r.idx]
            s_now = self.race_s(r.pos)
            x, y, dr = self.car_xy(r)
            nx, ny, tdx, tdy = self.trackp.normal(s_now)
            on_podium = r.idx in pod
            if on_podium:
                sx, h = spots[pod.index(r.idx)]
                x, y = sx, floor - h
            held_now = r.held and self.drag and "mx" in self.drag
            if held_now:
                x, y = self.drag["mx"], self.drag["my"]
            elif r.idx in self.fx and on_podium:
                del self.fx[r.idx]
            elif r.idx in self.fx:
                self.fx.pop(r.idx, None)
            if r.spin_t > 0 and not held_now:
                dr = CAR_DIRS[int(race.t * 12) % 4]          # 스핀!
            if held_now:
                dr = CAR_DIRS[int(race.t * 6) % 4] if self.dizzy.get(r.idx, 0) >= 3 else dr

            if on_podium:
                # 차에서 내려서 포디움 위로
                self.show(it["car"], False)
                pose, fr = self.pose_for(r)
                frames = self.sprites[r.idx][pose]
                c.itemconfigure(it["img"], image=frames[fr % len(frames)])
                c.coords(it["img"], x, y)
                self.show(it["img"])
                top = y - self.sh + 2 * self.scale
                lx, ly = x, top
                talk = getattr(self, "podium_talk", {}).get(r.idx)
                if talk and talk[0] <= race.t < talk[0] + 3.6:
                    c.itemconfigure(it["chat"], text=talk[1], fill="#15171d")
                    c.itemconfigure(it["chat_bg"], fill="#ffffff", outline=self.bubble_color(r.idx))
                    bubbles.append((r.idx, x, top - 26 * u, (x, top - 14 * u), 1))
                else:
                    self.show(it["chat_bg"], False)
                    self.show(it["chat"], False)
            else:
                self.show(it["img"], False)
                self.show(it["chat_bg"], False)
                self.show(it["chat"], False)
                c.itemconfigure(it["car"], image=self.car_sprites[r.idx][dr])
                c.coords(it["car"], x, y)
                self.show(it["car"])
                top = y - self.car_w * 1.1
                # 이름표는 트랙 안쪽으로 (위쪽 직선에선 차 아래, 왼쪽 직선에선 차 오른쪽)
                if held_now:
                    lx, ly = x, top
                else:
                    lx, ly = x + nx * self.car_w * 1.25, y + ny * self.car_w * 1.25

            # 타이어 아이콘 + 코드
            comp = r.compound
            if r.pit_t > 0 and r.next_compound and r.pit_t < r.pit_total * 0.5:
                comp = r.next_compound
            c.itemconfigure(it["tire"], image=self.tire_imgs[comp])
            label = r.d["code"]
            col = "#ffd84a" if r.idx == race.player_idx else "#e9ecf2"
            if on_podium:
                pass
            elif r.pit_t > 0:
                label = "PIT"
            elif r.drs_t > 0:
                label, col = r.d["code"] + " DRS", "#5dff7a"
            elif race.state == Race.RACE and r.finished_at is not None:
                label = r.d["code"] + " ✓"
            c.itemconfigure(it["label"], text=label, fill=col)
            c.coords(it["label"], lx + 5 * u, ly)
            c.coords(it["tire"], lx - 13 * u, ly - 1 * u)
            show_meta = race.state != Race.RESULTS or on_podium
            self.show(it["label"], show_meta)
            self.show(it["tire"], show_meta and race.state != Race.RESULTS)
            if show_meta and not held_now:
                tags.append((r, lx, ly, (x, y), on_podium or ny > 0.5))

            # 옐로 플래그
            if r.spin_t > 0:
                c.coords(it["flag"], lx + 18 * u, ly - 12 * u)
                self.show(it["flag"])
            else:
                self.show(it["flag"], False)

            # 바람선 (슬립스트림 / DRS / BOOST) - 차 뒤쪽으로
            boosting = r.idx == race.player_idx and race.boost_t > 0 and r.speed > 5
            windy = (r.slip or r.drs_t > 0 or boosting) and race.state == Race.RACE and r.speed > 5 \
                and not held_now and not on_podium
            back = self.car_w * 1.0
            for k, w in enumerate(it["wind"]):
                if windy:
                    off = ((race.t * 90 + k * 23) % 30) * u
                    side = (k - 1) * self.car_w * 0.35
                    bx = x - tdx * (back + off) + nx * side
                    by = y - tdy * (back + off) + ny * side
                    c.coords(w, bx, by, bx - tdx * 10 * u, by - tdy * 10 * u)
                    c.itemconfigure(w, fill="#5dff7a" if r.drs_t > 0 else "#dfe6f0")
                    self.show(w)
                else:
                    self.show(w, False)
            for b in it["beam"]:
                self.show(b, False)

            # 피트 크루 4명 (차 양옆으로 둘씩, 바퀴마다 한 명)
            for k, cw in enumerate(it["crew"]):
                if r.pit_t > 0 and r.pit_total > 0 and not held_now:
                    el = r.pit_total - r.pit_t
                    along = (-1 if k % 2 == 0 else 1) * self.car_w * 0.85     # 앞바퀴 / 뒷바퀴
                    side = (1 if k < 2 else -1) * self.car_w * 1.0           # 안쪽 둘 / 바깥쪽 둘
                    run_in = 0.0
                    if el < 0.45:
                        run_in = (0.45 - el) * 110 * u
                        img = self.crew_sprites[r.idx]["run"][int(el * 10 + k) % 2]
                    elif r.pit_t < 0.45:
                        run_in = (0.45 - r.pit_t) * 110 * u
                        img = self.crew_sprites[r.idx]["run"][int(r.pit_t * 10 + k) % 2]
                    else:
                        img = self.crew_sprites[r.idx]["work"][int(race.t * 8 + k) % 2]
                    off = side + (run_in if side > 0 else -run_in)            # 피트 박스 양쪽에서 뛰어옴
                    cx_ = x + tdx * along + nx * off
                    cy_ = y + tdy * along + ny * off
                    c.itemconfigure(cw, image=img)
                    c.coords(cw, cx_, cy_ + self.sh * 0.45)
                    self.show(cw)
                else:
                    self.show(cw, False)

            # 그리기 순서
            for item in it["crew"]:
                c.tag_raise(item)
            c.tag_raise(it["car"])
            c.tag_raise(it["img"])
            for item in it["wind"]:
                c.tag_raise(item)
            for key in ("tire", "label", "flag"):
                c.tag_raise(it[key])

            if r.idx == race.player_idx:
                if held_now or on_podium:
                    self.radio_anchor = None
                else:
                    self.radio_anchor = (x + nx * self.car_w * 4.2, y + ny * self.car_w * 4.2)
                yx, yy = lx + 2 * u, ly - 11 * u
                if ny > 0.5 and not held_now and not on_podium:       # 위쪽 직선: 이름표 아래로
                    yy = ly + 11 * u
                c.coords(self.you_tag, yx, yy)
                self._you_xy = (yx, yy)
                c.tag_raise(self.you_tag)
                self.player_xy = (x, min(yy, y))

            # 부스트 불꽃
            if boosting and random.random() < 0.8:
                fx_, fy_ = x - tdx * back, y - tdy * back
                self.spawn(fx_, fy_, (-tdx * random.uniform(30, 90) + random.uniform(-20, 20)) * u,
                           (-tdy * random.uniform(30, 90) + random.uniform(-20, 20)) * u,
                           0.35, random.choice(["#ff7a1a", "#ffd23f", "#ff3b3b"]), 0)

        for it in (self.pit_bg, self.pit_txt):
            c.tag_raise(it)
        self._race_tags, self._race_bubbles = tags, bubbles
        self.draw_radio(dt)
        self.declutter_race()
        self.draw_particles(dt)
        self.draw_hud()

    def spawn(self, x, y, vx, vy, life, color, gravity):
        s = max(2, int(2 * self.ui))
        item = self.c.create_rectangle(x, y, x + s, y + s, fill=color, outline="")
        self.particles.append([item, x, y, vx, vy, life, gravity, s])

    def spawn_image(self, x, y, img, vx, vy, life, gravity=0):
        item = self.c.create_image(x, y, image=img, anchor="center")
        self.particles.append([item, x, y, vx, vy, life, gravity, "img"])

    def hearts(self, idx, quiet=False):
        u = self.ui
        if not quiet:
            self.play("pop")
            m = self.md(idx)
            if m["heart_cd"] <= 0:
                m["heart_cd"] = 1.5
                self.add_aff(idx, 2.0)
            if m["sulk"] > 0:
                m["sulk"] = max(0.0, m["sulk"] - 25)
                if not self.racing_on:
                    self.chat(idx, "...용서해줄게" if m["sulk"] <= 0 else random.choice(["흥 그래도 안 풀려", "...조금 풀렸어"]), 1.8)
        if self.racing_on:
            x, y = self.track_xy(self.race.runners[idx])
        else:
            f = self.free[idx]
            x, y = f["x"], f["y"]
        top = y - self.sh * 0.75
        for k in range(random.randint(4, 6)):
            self.spawn_image(x + random.uniform(-10, 10) * u, top - k * 3 * u, self.heart_img,
                             random.uniform(-25, 25) * u, random.uniform(-70, -40) * u, random.uniform(1.0, 1.6))
        if quiet or self.racing_on:
            return
        if self.md(idx)["sulk"] > 0 or self.free[idx].get("say") in ("...용서해줄게",):
            return
        tier = aff_tier(self.aff(idx))
        if random.random() < 0.6:
            pool = [["...(움찔)", "어, 어 고마워", "부끄럽다"], ["헤헤", "고마워!", "쓰담쓰담~"],
                    ["나도 좋아!", "♥", "헤헤 기분 좋다"], ["사랑해!", "역시 너야!", "♥♥♥"]][tier]
            self.chat(idx, random.choice(pool), 1.6)

    def spawn_text(self, x, y, text, vx, vy, life):
        item = self.c.create_text(x, y, text=text, fill="#cfe3ff", font=self.f_code)
        self.particles.append([item, x, y, vx, vy, life, 0, None])

    def draw_particles(self, dt):
        alive = []
        for p in self.particles:
            item, x, y, vx, vy, life, g, s = p
            life -= dt
            if life <= 0:
                self.c.delete(item)
                continue
            vy += g * self.ui * dt
            x += vx * dt
            y += vy * dt
            if s is None or s == "img":
                self.c.coords(item, x, y)
            else:
                self.c.coords(item, x, y, x + s, y + s)
            self.c.tag_raise(item)
            alive.append([item, x, y, vx, vy, life, g, s])
        self.particles = alive

    def declutter_race(self):
        """레이스 중 이름표/말풍선이 겹치지 않게 펼침 (팀 라디오 자리는 비워둠)"""
        c, u = self.c, self.ui
        race = self.race
        placed = []
        if self.radio_cur is not None:
            bb = c.bbox(self.radio_bg)
            if bb:
                placed.append(tuple(bb))
        tags = getattr(self, "_race_tags", [])
        # 내 차 이름표 먼저, 그다음 순위 순서
        tags.sort(key=lambda t: (t[0].idx != race.player_idx, race.position_of(t[0].idx)))
        labelled = set()
        for r, lx, ly, anchor, down in tags:
            it = self.R[r.idx]
            bl = c.bbox(it["label"])
            if not bl:
                continue
            box = [lx - 13 * u - 4 * u, min(bl[1], ly - 9 * u), max(bl[2], lx + 5 * u), ly + 1 * u]
            if r.idx == race.player_idx:                  # ▼YOU 표시까지 한 덩어리로
                yb = c.bbox(self.you_tag)
                if yb:
                    box = [min(box[0], yb[0]), min(box[1], yb[1]), max(box[2], yb[2]), max(box[3], yb[3])]
            box = tuple(box)
            on_pod = r.idx in getattr(self, "podium_talk", {})
            dy = self.place_box(box, placed, prefer_up=not (down and not on_pod)) if race.state != Race.RESULTS \
                else 0.0
            nb = (box[0], box[1] + dy, box[2], box[3] + dy)
            placed.append(nb)
            if dy:
                c.coords(it["label"], lx + 5 * u, ly + dy)
                c.coords(it["tire"], lx - 13 * u, ly - 1 * u + dy)
                if r.idx == race.player_idx:
                    co = getattr(self, "_you_xy", None)
                    if co:
                        c.coords(self.you_tag, co[0], co[1] + dy)
                self.draw_ptr(it, nb, anchor, self.bubble_color(r.idx))
                labelled.add(r.idx)
        self.layout_bubbles(getattr(self, "_race_bubbles", []), placed, keep=labelled)
        if self.radio_cur is not None:
            c.tag_raise(self.radio_bg)
            c.tag_raise(self.radio_txt)

    def draw_radio(self, dt):
        race = self.race
        if self.radio_cur is None and race.radio:
            self.radio_cur = race.radio.pop(0)
            self.radio_t = 2.8
        if self.radio_cur is None:
            self.show(self.radio_bg, False)
            self.show(self.radio_txt, False)
            return
        self.radio_t -= dt
        if self.radio_t <= 0:
            self.radio_cur = None
            return
        x, y = getattr(self, "player_xy", (self.W / 2, self.H / 2))
        x = min(max(x, 120 * self.ui), self.W - 120 * self.ui)
        y = max(y - 10 * self.ui, 30 * self.ui)
        if self.racing_on and race.state == Race.RESULTS:
            y = max(y - 34 * self.ui, 30 * self.ui)      # 포디움 말풍선이랑 안 겹치게 위로
        elif self.racing_on and getattr(self, "radio_anchor", None):
            x, y = self.radio_anchor                     # 트랙 안쪽으로 떨어진 곳 (차들 위를 안 가리게)
        x = min(max(x, 180 * self.ui), self.W - 180 * self.ui)
        c = self.c
        c.itemconfigure(self.radio_txt, text="RADIO  " + self.radio_cur)
        c.coords(self.radio_txt, x, y)
        self.show(self.radio_txt)
        bb = c.bbox(self.radio_txt)
        if bb:
            p = 7 * self.ui
            c.coords(self.radio_bg, bb[0] - p, bb[1] - p / 2, bb[2] + p, bb[3] + p / 2)
        self.show(self.radio_bg)
        self.show(self.radio_txt)
        c.tag_raise(self.radio_bg)
        c.tag_raise(self.radio_txt)

    def build_podium(self):
        self.clear_podium()
        c, u = self.c, self.ui
        spots, bw = self.podium_spots()
        floor = self.podium_floor()
        for p, (cx, h) in spots.items():
            x0, x1 = cx - bw / 2 + 1, cx + bw / 2 - 1
            r1 = c.create_rectangle(x0, floor - h, x1, floor, fill="#2b2f38", outline="#c8ccd4")
            col = ["#ffd23f", "#d9dde3", "#d08a4a"][p]
            r2 = c.create_rectangle(x0, floor - h, x1, floor - h + 3 * u, fill=col, outline="")
            t = c.create_text(cx, floor - h / 2 + 2 * u, text=str(p + 1), fill=col,
                              font=self.f_hud_b)
            self.podium_items += [r1, r2, t]

    def clear_podium(self):
        for i in self.podium_items:
            self.c.delete(i)
        self.podium_items = []

    def champagne(self):
        spots, _ = self.podium_spots()
        cx, h = spots[0]
        y = self.podium_floor() - h - self.sh * 0.75
        for _ in range(4):
            side = random.choice([-1, 1])
            self.spawn(cx + side * 10 * self.ui, y, side * random.uniform(30, 110) * self.ui,
                       random.uniform(-160, -80) * self.ui, 1.2,
                       random.choice(["#fff6c8", "#ffe27a", "#ffffff"]), 260)

    def draw_hud(self):
        c, race, u = self.c, self.race, self.ui
        for t in self.hud_text:
            c.delete(t)
        self.hud_text = []
        if not self.hud_visible or (not self.racing_on and self.career_view_t <= 0 and self.bond_view_t <= 0
                                    and self.league_view_t <= 0 and self.dex_view_t <= 0):
            c.coords(self.hud_bg, -10, -10, -9, -9)
            return
        player = race.runners[race.player_idx]
        season = race.season
        rnd = season["round"] + 1
        cname = race.circuit[0]
        cr = self.career
        L = []  # (text, color, bold)
        lvl = f"Lv {cr['level']}  ({cr['xp']}/{need_xp(cr['level'])} XP)"
        if self.dex_view_t > 0:
            L = self.dex_lines()
        elif self.league_view_t > 0:
            L = self.league_lines()
        elif self.bond_view_t > 0 and not self.racing_on:
            L.append(("애정도 · 기분", "#ffd84a", True))
            for r in race.runners:
                v = self.aff(r.idx)
                hearts = "♥" * int(v // 20) + "♡" * (5 - int(v // 20))
                me = " (나)" if r.idx == race.player_idx else ""
                L.append((f"{r.d['code']}{me}  {hearts}  {AFF_TIERS[aff_tier(v)][1]} · {self.MOOD_NAME[self.mood_of(r.idx)]}",
                          "#ffd84a" if me else "#e9ecf2", False))
            rels = []
            for i in range(len(race.runners)):
                for j in range(i + 1, len(race.runners)):
                    rl = self.relation(i, j)
                    if rl:
                        x = self.rel(i, j)
                        rels.append((x["f"] + x["r"], rl, i, j))
            rels.sort(reverse=True)
            names = {"bestie": "단짝", "rival": "라이벌", "both": "라이벌 겸 단짝"}
            if rels:
                for _sc, rl, i, j in rels[:3]:
                    L.append((f"{names[rl]}: {self.drivers[i]['code']} & {self.drivers[j]['code']}",
                              "#ff9ad5" if rl != "rival" else "#ff7b6b", True))
            else:
                L.append(("아직 단짝 / 라이벌 없음 (같이 놀수록 생겨)", "#aab0bc", False))
            if self.events:
                L.append(("오늘: " + ", ".join(n for _k, n in self.events), "#ffd23f", True))
            L.append((f"시즌 달력: {self.phase[1]}", "#7fe08a", False))
        elif self.career_view_t > 0:
            rank = team_rank(cr)
            L.append((f"{cr['player']['name']} ({cr['player']['code']})  ·  {lvl}", "#ffd84a", True))
            L.append((f"팀: {TEAMS[cr['team']][0]}  (머신 {rank[cr['team']] + 1}위)", "#e9ecf2", False))
            L.append((f"월드 챔피언 {cr['titles']}회  ·  우승 {cr['wins']}  ·  포디움 {cr['podiums']}",
                      "#ffd23f", True))
            L.append((f"출전 {cr['races']}레이스  ·  최고 P{cr['best'] or '-'}", "#e9ecf2", False))
            st = cr["stats"]
            L.append((f"속도 {st['pace']} · 타이어 {st['tyre']} · 스타트 {st['start']}  (남은 포인트 {cr['sp']})",
                      "#7fe08a", False))
            for sn, rk, pt, tm in cr["history"][-3:][::-1]:
                L.append((f"시즌 {sn}: {rk}위 {pt}pt · {tm}", "#aab0bc", False))
            if cr["offers"]:
                L.append((f"이적 오퍼 {len(cr['offers'])}건 대기 중 (오른쪽 클릭)", "#ff9a3c", True))
        elif race.state == Race.GRID:
            tag = f"[{self.phase[1]}] " if self.phase[0] != "season" else ""
            L.append((f"{tag}R{rnd}/{len(CIRCUITS)}  {cname}  ·  {race.laps}랩", "#ffffff", True))
            lit = race.lights()
            if lit:
                L.append(("● " * lit + "○ " * (5 - lit), "#ff3b3b", True))
            else:
                L.append(("몸풀기 중...", "#aab0bc", False))
            L.append((f"나: {player.d['code']}  {lvl}  ·  월챔 {cr['titles']}회", "#ffd84a", False))
            if cr["sp"] or cr["offers"]:
                L.append(((f"능력치 포인트 {cr['sp']} " if cr["sp"] else "") +
                          (f"이적 오퍼 {len(cr['offers'])}건" if cr["offers"] else "") + "  → 오른쪽 클릭",
                          "#ff9a3c", True))
            fc = "비 예보 있음" if race.rain_start is not None else "맑음"
            L.append((f"날씨: {fc}" + ("  ·  야간" if self.night else ""), "#aab0bc", False))
            L.append((f"시즌 {season['season']} 챔피언십", "#ffffff", True))
            table = race.champ_table()
            for k, (pt, r) in enumerate(table[:3], 1):
                me = r.idx == race.player_idx
                L.append((f"{k}. {r.d['code']}  {pt}pt", "#ffd84a" if me else "#e9ecf2", me))
            mypos = [r.idx for _, r in table].index(race.player_idx) + 1
            if mypos > 3:
                L.append((f"{mypos}. {player.d['code']}  {season['points'].get(PLAYER_ID, 0)}pt (나)",
                          "#ffd84a", True))
        elif race.state == Race.RACE:
            leader = race.standings()[0]
            L.append((f"{cname}  ·  LAP {race.lap_of(leader)}/{race.laps}", "#ffffff", True))
            if race.red_t > 0:
                L.append(("RED FLAG  ·  경기 중단", "#ff4040", True))
            elif race.relight_t > 0:
                L.append(("재출발 준비  " + "● " * race.lights() + "○ " * (5 - race.lights()), "#ff4040", True))
            elif race.sc_t > 0:
                L.append(("SAFETY CAR  ·  추월 금지", "#ffb020", True))
            elif race.yellow_t > 0:
                L.append(("YELLOW FLAG", "#ffd400", True))
            if race.raining:
                L.append(("비 · 인터미디어 타이어", "#7db4ff", False))
            st = race.standings()
            pp = race.position_of(race.player_idx)
            for p, r in enumerate(st[:5], 1):
                me = r.idx == race.player_idx
                tag = " PIT" if r.pit_t > 0 else ""
                L.append((f"P{p:<2} {r.d['code']} [{r.compound}]{tag}", "#ffd84a" if me else "#e9ecf2", me))
            if pp > 5:
                L.append((f"P{pp:<2} {player.d['code']} [{player.compound}]  (나)", "#ffd84a", True))
            if race.fastest:
                ft, fi = race.fastest
                L.append((f"FASTEST  {self.drivers[fi]['code']}  {ft:.1f}s", "#c77dff", False))
            g = int(min(1.0, race.energy / PLAYER_MAX_SPEED) * 12)
            L.append(("입력 " + "▮" * g + "▯" * (12 - g) + ("  BOOST!" if race.boost_t > 0 else ""),
                      "#ff9a3c" if race.boost_t > 0 else "#7fe08a", race.boost_t > 0))
        else:
            res = race.last_result or {}
            L.append((f"체커기!  {cname}", "#ffffff", True))
            for p, i in enumerate(res.get("podium", []), 1):
                d = self.drivers[i]
                me = i == race.player_idx
                L.append((f"P{p}  {d['code']}  {d['name']}", "#ffd84a" if me else "#e9ecf2", me))
            pos = res.get("pos", 0)
            extra = f" (+{res['laps_down']}랩)" if res.get("laps_down") else ""
            L.append((f"나: P{pos}{extra}  +{res.get('gained', 0)}pt" + ("  우승!" if pos == 1 else ""),
                      "#ffd84a", True))
            if res.get("fastest"):
                ft, fi = res["fastest"]
                L.append((f"FASTEST  {self.drivers[fi]['code']}  {ft:.1f}s", "#c77dff", False))
            L.append((f"+{res.get('xp', 0)} XP  ·  {lvl}" +
                      (f"  레벨 업! (+{res['levelups']}P)" if res.get("levelups") else ""),
                      "#7fe08a", bool(res.get("levelups"))))
            if res.get("champion"):
                ch = res["champion"]
                if ch == PLAYER_ID:
                    L.append((f"월드 챔피언!! (통산 {cr['titles']}회)", "#ffd23f", True))
                else:
                    L.append((f"시즌 챔피언: {ch}", "#ffd23f", True))
                if res.get("offers"):
                    L.append((f"이적 오퍼 {len(res['offers'])}건 도착! → 오른쪽 클릭", "#ff9a3c", True))
            L.append((f"통산 우승 {cr['wins']}회  ·  {int(race.timer) + 1}초 후 다음", "#aab0bc", False))

        pad, lh = int(8 * u), int(14 * u)
        h = pad * 2 + lh * len(L)
        x0 = self.hud_x
        y0 = max(int(4 * u), self.podium_floor() - h)
        x0 = min(x0, self.trackp.bounds[2] - self.pit_lat - self.car_w * 2 - self.hud_w)
        if not self.racing_on:
            x0 = self.hud_x
            y0 = max(int(4 * u), self.ground_y - h - self.garage_size[1] - int(20 * u))
        c.coords(self.hud_bg, x0, y0, x0 + self.hud_w, y0 + h)
        c.tag_raise(self.hud_bg)
        for k, (text, col, bold) in enumerate(L):
            t = c.create_text(x0 + pad, y0 + pad + k * lh, text=text, anchor="nw", fill=col,
                              font=self.f_hud_b if bold else self.f_hud)
            c.tag_bind(t, "<Button-3>", lambda e: self.open_menu(e, None))
            self.hud_text.append(t)

    # ---------------- 루프 ----------------
    def show_error(self, where, ex=None):
        msg = repr(ex) if ex is not None else "?"
        if getattr(self, "_last_err", None) != msg:
            self._last_err = msg
            log_error(where)
        try:
            if getattr(self, "err_item", None) is None:
                self.err_item = self.c.create_text(10, 10, anchor="nw", fill="#ff5050",
                                                   font=("Consolas", 10, "bold"), text="")
            self.c.itemconfigure(self.err_item, state="normal",
                                 text=f"[PIXEL GP 오류] {where}: {msg[:160]}\n"
                                      f"→ {ERROR_LOG} 내용을 보내줘")
            self.c.tag_raise(self.err_item)
            self.err_hide_at = time.perf_counter() + 20
        except Exception:
            pass

    def race_sounds(self):
        race = self.race
        lit = race.lights()
        prev = getattr(self, "_snd_lit", 0)
        if lit > prev:
            self.play("light_rev")              # 신호등 + 부릉부릉
        if prev == 5 and lit == 0 and race.state == Race.RACE:
            self.play("launch")                 # 출발 굉음
        self._snd_lit = lit
        # 내 드라이버가 추월했을 때만, 4초에 한 번까지
        if getattr(race, "player_overtook", False):
            race.player_overtook = False
            now = time.perf_counter()
            if now - getattr(self, "_snd_zoom_t", -99.0) > 4.0:
                self._snd_zoom_t = now
                self.play("zoom")
        # 1위 체커기
        nfin = len(race.finish_order) if race.state == Race.RACE else 0
        if nfin >= 1 and getattr(self, "_snd_fin", 0) == 0:
            self.play("checker")
        self._snd_fin = nfin
        flag = "red" if race.red_t > 0 else "yellow" if (race.yellow_t > 0 or race.sc_t > 0) else None
        if flag and flag != getattr(self, "_snd_flag", None):
            self.play("flag")
        self._snd_flag = flag
        if race.boost_t > 0 and not getattr(self, "_snd_boost", False):
            self.play("engine")
        self._snd_boost = race.boost_t > 0
        p = race.runners[race.player_idx]
        if p.drs_t > 1.9:
            self.play("engine")
        if race.state == Race.RESULTS and getattr(self, "_snd_state", None) != Race.RESULTS:
            self.play("podium")                 # 시상식 팡파르 + 박수
        self._snd_state = race.state

    # ---------------- 자동 업데이트 ----------------
    def check_update(self, manual=False):
        url = self.settings.get("update_url", "")
        if not url or not url.lower().startswith("https://") or getattr(self, "_upd_busy", False):
            if manual and not url:
                self.notify("업데이트 주소가 설정에 없어")
            return
        import threading
        self._upd_busy = True
        self._upd_manual = manual

        def work():
            try:
                import urllib.request
                req = urllib.request.Request(url, headers={"User-Agent": f"PixelGP/{VERSION}"})
                with urllib.request.urlopen(req, timeout=8) as resp:
                    data = json.loads(resp.read(200_000).decode("utf-8"))
                self._upd_result = ("ok", data)
            except Exception as ex:
                self._upd_result = ("err", repr(ex))
        threading.Thread(target=work, daemon=True).start()

    def update_poll(self, dt):
        self._upd_timer = getattr(self, "_upd_timer", 10.0) - dt
        if self._upd_timer <= 0:
            self._upd_timer = 6 * 3600.0            # 켤 때 한 번 + 6시간마다
            self.check_update()
        res = getattr(self, "_upd_result", None)
        if res is not None:
            self._upd_result = None
            self._upd_busy = False
            kind, data = res
            if kind == "ok" and isinstance(data, dict) and version_tuple(data.get("version")) > version_tuple(VERSION):
                self.update_info = data
                self.notify(f"새 버전 v{data.get('version')} 나왔어! 메뉴 > 업데이트 받기")
            elif kind == "ok" and getattr(self, "_upd_manual", False):
                self.notify(f"지금이 최신 버전이야 (v{VERSION})")
            elif kind == "err" and getattr(self, "_upd_manual", False):
                self.notify("업데이트 확인 실패 (주소나 인터넷 확인)")
        done = getattr(self, "_dl_result", None)
        if done is not None:
            self._dl_result = None
            self.finish_update(done)

    def notify(self, text):
        """주인한테 알림: 자유 모드면 노란 말풍선, 레이스 중이면 무전"""
        if self.racing_on:
            self.race.say(text)
            return
        r = self.race.runners[self.race.player_idx]
        if self.free[r.idx]["mode"] == "home":
            cands = [x for x in self.race.runners if self.free[x.idx]["mode"] != "home"]
            if not cands:
                self.call_everyone_out()
                cands = self.race.runners
            r = cands[0]
        self.chat(r.idx, text, 6.0, owner=True)

    def do_update(self):
        info = getattr(self, "update_info", None)
        if not info:
            self.check_update(manual=True)
            return
        frozen = getattr(sys, "frozen", False)
        url = info.get("exe_url") if frozen else info.get("py_url")
        if not url or not str(url).lower().startswith("https://"):
            self.notify("이 버전용 다운로드 주소가 없어")
            return
        import tempfile
        import threading
        self.notify("업데이트 받는 중...")

        def work():
            try:
                import urllib.request
                req = urllib.request.Request(url, headers={"User-Agent": f"PixelGP/{VERSION}"})
                with urllib.request.urlopen(req, timeout=60) as resp:
                    blob = resp.read(80_000_000)
                if frozen:
                    if not blob.startswith(b"MZ") or len(blob) < 1_000_000:
                        raise ValueError("exe 파일이 아니야")
                    path = os.path.join(os.path.dirname(sys.executable), "PixelGP_new.exe")
                else:
                    text = blob.decode("utf-8")
                    compile(text, "pixel_gp.py", "exec")          # 문법 확인
                    if "VERSION" not in text or "class App" not in text:
                        raise ValueError("PIXEL GP 파일이 아니야")
                    path = os.path.join(tempfile.gettempdir(), "pixel_gp_new.py")
                with open(path, "wb") as f:
                    f.write(blob)
                self._dl_result = ("ok", path)
            except Exception as ex:
                self._dl_result = ("err", repr(ex))
        threading.Thread(target=work, daemon=True).start()

    def finish_update(self, done):
        kind, val = done
        if kind != "ok":
            self.notify("업데이트 실패: " + str(val)[:60])
            return
        import subprocess
        self.persist()
        try:
            if getattr(sys, "frozen", False):
                exe = sys.executable
                bat = os.path.join(os.path.dirname(exe), "pixelgp_update.bat")
                with open(bat, "w", encoding="utf-8") as f:
                    f.write(f"""@echo off
:wait
tasklist /FI "PID eq {os.getpid()}" | find "{os.getpid()}" >nul && (timeout /t 1 /nobreak >nul & goto wait)
move /y "{val}" "{exe}" >nul
start "" "{exe}"
del "%~f0"
""")
                subprocess.Popen(["cmd", "/c", bat], creationflags=0x08000000)
            else:
                me = os.path.abspath(__file__)
                try:
                    import shutil
                    shutil.copy2(me, me + ".bak")       # 혹시 몰라 예전 파일 백업
                except Exception:
                    pass
                os.replace(val, me)
                exe = sys.executable
                w = os.path.join(os.path.dirname(exe), "pythonw.exe")
                subprocess.Popen([w if os.path.exists(w) else exe, me])
            self.root.destroy()
        except Exception:
            log_error("update apply")
            self.notify("업데이트 적용 실패 - 로그 확인")

    # ---------------- 친구 리그 ----------------
    def league_season(self):
        return max(1, self.race.season["season"] - self.league["joined_season"] + 1)

    def league_record(self):
        lg = self.league
        if not lg["name"]:
            return
        race = self.race
        res = race.last_result or {}
        p = race.runners[race.player_idx]
        ls, rnd = self.league_season(), race.season["round"] + 1
        key = f"{ls}-{rnd}"
        entry = {"ft": round(p.finished_at, 3) if p.finished_at is not None else None,
                 "lp": round(min(race.laps, max(0.0, p.pos) / race.lap_len), 3),
                 "fl": round(p.best_lap, 3) if p.best_lap else None, "p": res.get("pos", 0),
                 "x": int(race.hand_moved), "t": p.d["team"], "ci": race.circuit[0]}
        first = key not in lg["mine"]
        if first:
            lg["mine"][key] = entry                 # 그 라운드의 첫 완주 기록만 인정
        mine = lg["mine"][key]
        me = self.career["player"]
        code = make_code(dict({"v": 1, "lg": lg["name"], "s": ls, "r": rnd, "n": me["name"], "c": me["code"],
                               "u": lg["uid"]}, **mine))
        lg["last_code"] = code
        if first:                                   # 새 기록일 때만 클립보드에 복사
            self.copy_to_clipboard(code)
            self.race.say("League result code copied! Send it to your friends.")
        else:
            self.race.say("Already raced this round - first result kept.")

    def copy_to_clipboard(self, text):
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
        except Exception:
            log_error("clipboard")

    def copy_last_code(self):
        if self.league["last_code"]:
            self.copy_to_clipboard(self.league["last_code"])
            self.league_msg = "내 마지막 결과 코드를 복사했어"
        else:
            self.league_msg = "아직 리그 레이스 기록이 없어 (레이스를 끝까지 해봐)"
        self.show_league()

    def paste_codes(self):
        try:
            text = self.root.clipboard_get()
        except Exception:
            text = ""
        ok, bad = parse_codes(text)
        lg = self.league
        added = skipped = other = 0
        for p in ok:
            if p["u"] == lg["uid"]:
                continue
            if p.get("lg") != lg["name"]:
                other += 1
                continue
            fr = lg["friends"].setdefault(p["u"], {"n": p.get("n", "?"), "c": p.get("c", "???"), "results": {}})
            fr["n"], fr["c"] = str(p.get("n", fr["n"]))[:16], str(p.get("c", fr["c"]))[:3]
            key = f"{p['s']}-{p['r']}"
            if key in fr["results"]:
                skipped += 1
                continue
            fr["results"][key] = {k: p.get(k) for k in ("ft", "lp", "fl", "p", "x", "t", "ci")}
            added += 1
        msg = f"결과 {added}개 추가"
        if skipped:
            msg += f", 이미 있던 {skipped}개 건너뜀"
        if other:
            msg += f", 다른 리그 코드 {other}개"
        if bad:
            msg += f", 깨진 코드 {bad}개"
        if not ok and not bad:
            msg = "클립보드에 결과 코드(PGP.로 시작)가 없어"
        self.league_msg = msg
        self.persist()
        self.show_league()

    def league_players(self):
        lg = self.league
        me = self.career["player"]
        players = {lg["uid"]: {"n": me["name"], "c": me["code"], "results": lg["mine"], "me": True}}
        for uid, fr in lg["friends"].items():
            players[uid] = dict(fr, me=False)
        return players

    def league_table(self, ls):
        players = self.league_players()
        pts = {uid: 0 for uid in players}
        wins = {uid: 0 for uid in players}
        total_t = {uid: 0.0 for uid in players}
        rounds_done = {uid: 0 for uid in players}
        last = None
        for rnd in range(1, 11):
            key = f"{ls}-{rnd}"
            entries = []
            for uid, pl in players.items():
                e = pl["results"].get(key)
                if e:
                    entries.append(dict(e, uid=uid))
                    rounds_done[uid] += 1
            if not entries:
                continue
            ranked = round_order(entries)
            for k, e in enumerate(ranked):
                pts[e["uid"]] += POINTS[k] if k < len(POINTS) else 0
                total_t[e["uid"]] += e["ft"] if e.get("ft") is not None else 9999.0
            if len(entries) >= 2:
                wins[ranked[0]["uid"]] += 1
            if len(entries) >= 2:
                last = (rnd, ranked)
        # 동점이면: 우승 횟수 많은 사람 -> 총 기록 빠른 사람
        table = sorted(players, key=lambda uid: (-pts[uid], -wins[uid], total_t[uid]))
        complete = len(players) >= 2 and all(rounds_done[uid] >= 10 for uid in players)
        return players, pts, rounds_done, table, last, complete

    def show_league(self):
        self.hud_visible = True
        self.league_view_t = 15.0
        self.bond_view_t = 0.0
        self.career_view_t = 0.0

    def league_lines(self):
        lg = self.league
        L = []
        if not lg["name"]:
            return [("친구 리그", "#ffd84a", True), ("아직 리그가 없어. 메뉴 > 친구 리그 > 리그 이름 정하기", "#e9ecf2", False),
                    ("친구랑 똑같은 이름을 쓰면 같은 리그가 돼", "#aab0bc", False)]
        ls = self.league_season()
        players, pts, done, table, last, complete = self.league_table(ls)
        L.append((f"친구 리그: {lg['name']} · 시즌 {ls}", "#ffd84a", True))
        for k, uid in enumerate(table[:7], 1):
            pl = players[uid]
            me = pl.get("me")
            L.append((f"{k}. {pl['c']} {pl['n'][:8]}  {pts[uid]}pt  ({done[uid]}/10R)" + ("  (나)" if me else ""),
                      "#ffd84a" if me else "#e9ecf2", bool(me)))
        if last:
            rnd, ranked = last
            names = []
            for e in ranked[:3]:
                pl = players[e["uid"]]
                tag = "⚠" if e.get("x") else ""
                names.append(f"{pl['c']}{tag}")
            L.append((f"최근 R{rnd}: " + " > ".join(names), "#7fe08a", False))
        if complete:
            champ = players[table[0]]
            L.append((f"리그 월드 챔피언: {champ['c']} {champ['n']}!", "#ffd23f", True))
            if (ls, table[0]) not in [tuple(x) for x in lg["titles"]]:
                lg["titles"].append([ls, table[0]])
        if len(players) < 2:
            L.append(("친구 결과 코드를 붙여넣으면 순위가 생겨", "#aab0bc", False))
        if self.league_msg:
            L.append((self.league_msg, "#ff9ad5", False))
        return L

    def open_league_name(self):
        try:
            if getattr(self, "league_win", None) is not None:
                self.league_win.destroy()
        except Exception:
            pass
        w = tk.Toplevel(self.root)
        self.league_win = w
        w.title("친구 리그")
        w.attributes("-topmost", True)
        w.resizable(False, False)
        bg = "#1b1d24"
        w.configure(bg=bg)
        font = ("Malgun Gothic", 10)
        tk.Label(w, text="리그 이름 (친구랑 똑같이 입력해야 같은 리그야)", fg="#ffd84a", bg=bg, font=font).pack(padx=12, pady=(10, 4))
        e = tk.Entry(w, width=24, font=font)
        e.insert(0, self.league["name"])
        e.pack(padx=12)
        msg = tk.Label(w, text="", fg="#7fe08a", bg=bg, font=font)
        msg.pack()

        def save():
            name = e.get().strip()[:24]
            if not name:
                msg.configure(text="이름을 입력해줘", fg="#ff7b6b")
                return
            if name != self.league["name"]:
                keep = {"uid": self.league["uid"], "titles": self.league["titles"]}
                self.league = dict(default_league(), **keep)
                self.league["name"] = name
                self.league["joined_season"] = self.race.season["season"]
            self.league_msg = f"'{name}' 리그 시작! 이번 시즌 레이스부터 기록돼"
            self.persist()
            w.destroy()
            self.show_league()

        bot = tk.Frame(w, bg=bg)
        bot.pack(pady=10)
        tk.Button(bot, text="저장", font=font, command=save).pack(side="left", padx=4)
        tk.Button(bot, text="닫기", font=font, command=w.destroy).pack(side="left", padx=4)
        e.bind("<Return>", lambda ev: save())
        try:
            w.update_idletasks()
            w.geometry(f"+{self.left + (self.W - w.winfo_reqwidth()) // 2}+{self.top + self.H // 3}")
        except Exception:
            pass

    def leave_league(self):
        keep = {"uid": self.league["uid"]}
        self.league = dict(default_league(), **keep)
        self.league_msg = "리그에서 나왔어"
        self.persist()
        self.show_league()

    def records_dir(self):
        docs = os.path.join(os.path.expanduser("~"), "Documents")
        base = docs if os.path.isdir(docs) else os.path.expanduser("~")
        return os.path.join(base, "PixelGP 기록")

    def open_records(self):
        path = self.records_dir()
        try:
            os.makedirs(path, exist_ok=True)
            if IS_WIN:
                os.startfile(path)
        except Exception:
            log_error("open records")

    def write_csv(self):
        if not self.settings.get("csv", True):
            return
        import csv
        race = self.race
        res = race.last_result or {}
        try:
            folder = self.records_dir()
            os.makedirs(folder, exist_ok=True)
            stamp = time.strftime("%Y-%m-%d %H:%M")
            season, rnd = race.season["season"], race.season["round"] + 1
            circuit = race.circuit[0]
            pts = POINTS
            rows = []
            for p, r in enumerate(race.standings(), 1):
                rows.append({
                    "date": stamp, "season": season, "round": rnd, "circuit": circuit,
                    "position": p, "driver": r.d["code"], "name": r.d["name"], "team": r.d["team"],
                    "is_me": int(r.idx == race.player_idx), "finished": int(r.finished_at is not None),
                    "race_time": round(r.finished_at, 3) if r.finished_at is not None else "",
                    "laps_completed": round(min(race.laps, max(0.0, r.pos) / race.lap_len), 2),
                    "best_lap": round(r.best_lap, 3) if r.best_lap else "", "pits": r.pits,
                    "points": pts[p - 1] if p - 1 < len(pts) else 0,
                    "fastest_lap": int(bool(res.get("fastest")) and res["fastest"][1] == r.idx),
                    "weather_rain": int(race.rain_start is not None), "moved_by_hand": int(race.hand_moved),
                })
            self._append_csv(os.path.join(folder, "results.csv"), rows)
            laps = [dict({"date": stamp, "season": season, "round": rnd, "circuit": circuit}, **x)
                    for x in race.lap_log]
            for x in laps:
                x["raining"] = int(x["raining"])
                x["safety_car"] = int(x["safety_car"])
            self._append_csv(os.path.join(folder, "laps.csv"), laps)
        except Exception:
            log_error("csv")

    @staticmethod
    def _append_csv(path, rows):
        import csv
        if not rows:
            return
        new = not os.path.exists(path)
        with open(path, "a", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            if new:
                w.writeheader()
            w.writerows(rows)

    def watchdog(self):
        if getattr(self, "err_hide_at", 0) and time.perf_counter() > self.err_hide_at:
            try:
                self.c.itemconfigure(self.err_item, state="hidden")
            except Exception:
                pass
            self.err_hide_at = 0
        try:
            if time.perf_counter() - getattr(self, "_last_loop", 0) > 1.5:
                log_error("watchdog: loop restarted")
                try:
                    self.root.after_cancel(self._loop_after)
                except Exception:
                    pass
                self.prev = time.perf_counter()
                self._last_loop = self.prev
                self._loop_after = self.root.after(10, self.loop)
        finally:
            self.root.after(1000, self.watchdog)

    def loop(self):
        now = time.perf_counter()
        self._last_loop = now
        dt = min(0.1, now - self.prev)
        self.prev = now
        self.frame_no += 1
        try:
            self.poll_input()
            self.visibility_step(dt)
            self.update_poll(dt)
            self.poll_drag()
            self.feed_step(dt)
            self.f1_step(dt)
            self.career_view_t = max(0.0, self.career_view_t - dt)
            self.bond_view_t = max(0.0, self.bond_view_t - dt)
            self.league_view_t = max(0.0, self.league_view_t - dt)
            self.dex_view_t = max(0.0, self.dex_view_t - dt)
            if self.league_view_t <= 0:
                self.league_msg = ""
            for k in list(self.wave_t):
                self.wave_t[k] -= dt
                if self.wave_t[k] <= 0:
                    del self.wave_t[k]
            if self.frame_no % 900 == 0:
                n = is_night()
                self.night = n
            if not self.racing_on:
                self.race.tick_input(dt)
                self.free_step(dt)
                self.snack_step(dt)
                if not self.is_hidden:
                    self.draw(dt)
                self._loop_after = self.root.after(int(1000 / FPS), self.loop)
                return
            self.race.step(dt)
            self.race_sounds()
            st = self.race.state
            if st != self.prev_state:
                if st == Race.RESULTS:
                    self.build_podium()
                    self.refresh_stats_win()             # 레벨 업으로 포인트가 늘었을 수 있음
                    pod = (self.race.last_result or {}).get("podium", [])
                    self.podium_talk = {}
                    for p, idx in enumerate(pod[:3]):
                        # (말 시작 시각, 대사) - 1위부터 차례로
                        self.podium_talk[idx] = (self.race.t + 1.2 + p * 2.6, random.choice(PODIUM_TALK[p]))
                    self.write_csv()
                    if LEAGUE_ENABLED:
                        self.league_record()
                    self.persist()
                elif self.prev_state == Race.RESULTS and self.event_race:
                    self.event_race = False
                    self.race.xp_mult = 1.0
                    self.clear_podium()
                    self.racing_var = tk.BooleanVar(value=False)
                    self.toggle_racing(False)
                    self.notify("이벤트 레이스 끝! XP 2배 받았어")
                    self.prev_state = self.race.state
                    self._loop_after = self.root.after(int(1000 / FPS), self.loop)
                    return
                elif self.prev_state == Race.RESULTS:
                    self.clear_podium()
                    self.persist()
                self.prev_state = st
            if st == Race.RESULTS and self.race.timer > 2 and random.random() < 0.5 and not self.is_hidden:
                self.champagne()
            if not self.is_hidden:
                self.draw(dt)
        except Exception as ex:  # 한 프레임 오류로 프로그램이 죽지 않게
            self.show_error("frame", ex)
        self._loop_after = self.root.after(int(1000 / FPS), self.loop)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    App().run()
