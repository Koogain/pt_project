from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
    QPushButton, QFrame
)
from PyQt5.QtGui import QFont, QFontDatabase, QPalette, QColor, QPixmap, QIcon, QPainter
from PyQt5.QtCore import Qt, pyqtSignal, QSize, QRectF
import requests
import config
import calendar as pycalendar
from datetime import date

WEEKDAYS = ["일", "월", "화", "수", "목", "금", "토"]

COLOR_DONE    = config.COLOR_GRAPG_GREEN   # 완료
COLOR_MISSED  = config.COLOR_GRAPG_RED     # 미완료
COLOR_PENDING = "#9CA3AF"                  # 예정


class CalendarWidget(QWidget):
    switch_to_home    = pyqtSignal()
    switch_to_graph   = pyqtSignal()
    switch_to_setting = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._user_id = ""
        today = date.today()
        self._year  = today.year
        self._month = today.month
        self._stats = {}   # {"YYYY-MM-DD": {total, taken, rate}}
        self._init_ui()

    def _get_family(self, key):
        fid = QFontDatabase.addApplicationFont(config.FONTS[key])
        return QFontDatabase.applicationFontFamilies(fid)[0]

    def _init_ui(self):
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(config.COLOR_BACKGROUND))
        self.setPalette(palette)
        self.setAutoFillBackground(True)

        self.family_b = self._get_family("NanumSquareB")
        self.family_r = self._get_family("NanumSquare")

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── 헤더 ──────────────────────────────────────
        header = QWidget()
        header.setFixedHeight(80)
        header.setStyleSheet("background: transparent;")
        hl = QVBoxLayout(header)
        hl.setAlignment(Qt.AlignBottom)
        hl.setContentsMargins(24, 0, 0, 10)
        title = QLabel("복약 캘린더")
        title.setFont(QFont(self.family_b, 22))
        title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY}; background: transparent;")
        hl.addWidget(title)
        root.addWidget(header)

        # ── 콘텐츠 ──────────────────────────────────────
        content = QWidget()
        content.setStyleSheet("background: transparent;")
        cl = QVBoxLayout(content)
        cl.setContentsMargins(20, 55, 20, 16)
        cl.setSpacing(16)

        cl.addWidget(self._build_calendar_card())
        cl.addWidget(self._build_stats_card())
        cl.addStretch()
        root.addWidget(content)

        # ── 네비게이션 바 ──────────────────────────────────────
        nav = QWidget()
        nav.setFixedHeight(70)
        nav.setStyleSheet(f"background-color: {config.COLOR_BG_ICON};")
        nav_hl = QHBoxLayout(nav)
        nav_hl.setContentsMargins(10, 5, 10, 5)
        nav_hl.setSpacing(0)

        for icon_path, callback in [
            ("icons/홈미클릭.png",  self._on_home),
            ("icons/달력클릭.png",  None),
            ("icons/밑단통계.png",  self._on_graph),
            ("icons/설정.png",      self._on_setting),
        ]:
            btn = QPushButton()
            px = QPixmap(icon_path).scaled(32, 32, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            btn.setIcon(QIcon(px))
            btn.setIconSize(QSize(32, 32))
            btn.setFixedSize(60, 60)
            btn.setStyleSheet("QPushButton { background: transparent; border: none; }")
            if callback:
                btn.setCursor(Qt.PointingHandCursor)
                btn.clicked.connect(callback)
            nav_hl.addWidget(btn)

        root.addWidget(nav)

        self._render()

    # ── 캘린더 카드 ──────────────────────────────────────
    def _build_calendar_card(self):
        card = QFrame()
        card.setStyleSheet(
            f"QFrame {{ background-color: {config.COLOR_BG_ICON}; border-radius: 16px; }}")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(20, 18, 20, 16)
        cl.setSpacing(10)

        # 월 이동 행
        nav_row = QHBoxLayout()
        prev_btn = QPushButton("‹")
        next_btn = QPushButton("›")
        for b in (prev_btn, next_btn):
            b.setFont(QFont(self.family_b, 18))
            b.setFixedSize(36, 36)
            b.setCursor(Qt.PointingHandCursor)
            b.setStyleSheet(f"""
                QPushButton {{
                    background: transparent; border: none;
                    color: {config.COLOR_TEXT_GRAY};
                }}
                QPushButton:hover {{ color: {config.COLOR_TEXT_DARKNAVY}; }}
            """)
        prev_btn.clicked.connect(self._prev_month)
        next_btn.clicked.connect(self._next_month)

        self.month_label = QLabel("")
        self.month_label.setFont(QFont(self.family_b, 16))
        self.month_label.setAlignment(Qt.AlignCenter)
        self.month_label.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")

        nav_row.addWidget(prev_btn)
        nav_row.addStretch()
        nav_row.addWidget(self.month_label)
        nav_row.addStretch()
        nav_row.addWidget(next_btn)
        cl.addLayout(nav_row)

        # 요일 헤더
        wd_row = QHBoxLayout()
        wd_row.setSpacing(0)
        for i, wd in enumerate(WEEKDAYS):
            lbl = QLabel(wd)
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setFont(QFont(self.family_b, 11))
            if i == 0:
                color = config.COLOR_TEXT_SUNDAY
            elif i == 6:
                color = config.COLOR_TEXT_SATURDAY
            else:
                color = config.COLOR_TEXT_DARKNAVY
            lbl.setStyleSheet(f"color: {color}; background: transparent;")
            wd_row.addWidget(lbl)
        cl.addLayout(wd_row)

        # 날짜 그리드
        self.grid = QGridLayout()
        self.grid.setSpacing(0)
        cl.addLayout(self.grid)

        # 범례
        legend = QHBoxLayout()
        legend.addStretch()
        for color, text in [
            (COLOR_DONE, "완료"), (COLOR_MISSED, "미완료"), (COLOR_PENDING, "예정")
        ]:
            legend.addWidget(self._make_dot(color))
            t = QLabel(text)
            t.setFont(QFont(self.family_r, 10))
            t.setStyleSheet(f"color: {config.COLOR_TEXT_GRAY}; background: transparent;")
            legend.addSpacing(4)
            legend.addWidget(t)
            legend.addSpacing(16)
        legend.addStretch()
        cl.addSpacing(4)
        cl.addLayout(legend)

        return card

    def _make_dot(self, color, size=9):
        dot = QLabel()
        dot.setFixedSize(size, size)
        dot.setStyleSheet(
            f"background-color: {color}; border-radius: {size // 2}px;")
        return dot

    # ── 통계 카드 ──────────────────────────────────────
    def _build_stats_card(self):
        card = QFrame()
        card.setStyleSheet(
            f"QFrame {{ background-color: {config.COLOR_BG_ICON}; border-radius: 16px; }}")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(20, 16, 20, 18)
        cl.setSpacing(12)

        self.stats_title = QLabel("복약 통계")
        self.stats_title.setFont(QFont(self.family_b, 15))
        self.stats_title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")
        cl.addWidget(self.stats_title)

        row = QHBoxLayout()
        row.setSpacing(10)

        self.rate_value, rate_card = self._make_stat_box(
            config.COLOR_CARD_GREEN, config.COLOR_GRAPG_GREEN, "0%", "복약률")
        self.missed_value, missed_card = self._make_stat_box(
            config.COLOR_CARD_ORANGE, config.COLOR_TEXT_NODAYS, "0일", "미복약")
        self.done_value, done_card = self._make_stat_box(
            config.COLOR_CARD_BLUE, config.COLOR_TEXT_YESDAYS, "0일", "복약 완료")

        row.addWidget(rate_card)
        row.addWidget(missed_card)
        row.addWidget(done_card)
        cl.addLayout(row)

        return card

    def _make_stat_box(self, bg_color, text_color, value, label):
        box = QFrame()
        box.setFixedHeight(96)
        box.setStyleSheet(f"QFrame {{ background-color: {bg_color}; border-radius: 12px; }}")
        bl = QVBoxLayout(box)
        bl.setContentsMargins(8, 8, 8, 8)
        bl.setSpacing(2)
        bl.setAlignment(Qt.AlignCenter)

        value_lbl = QLabel(value)
        value_lbl.setFont(QFont(self.family_b, 20))
        value_lbl.setAlignment(Qt.AlignCenter)
        value_lbl.setStyleSheet(f"color: {text_color}; background: transparent;")
        bl.addWidget(value_lbl)

        label_lbl = QLabel(label)
        label_lbl.setFont(QFont(self.family_b, 11))
        label_lbl.setAlignment(Qt.AlignCenter)
        label_lbl.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY}; background: transparent;")
        bl.addWidget(label_lbl)

        return value_lbl, box

    # ── 데이터 ──────────────────────────────────────
    def set_user_id(self, user_id):
        self._user_id = user_id
        self._load_stats()

    def _load_stats(self):
        ym = f"{self._year:04d}-{self._month:02d}"
        try:
            resp = requests.get(
                f"http://127.0.0.1:5000/get_monthly_stats/{self._user_id}/{ym}")
            data = resp.json()
            self._stats = data.get("stats", {}) if data.get("success") else {}
        except Exception as e:
            print(f"[ERROR] 통계 로드 실패: {e}")
            self._stats = {}
        self._render()

    def _prev_month(self):
        self._month -= 1
        if self._month < 1:
            self._month = 12
            self._year -= 1
        self._load_stats()

    def _next_month(self):
        self._month += 1
        if self._month > 12:
            self._month = 1
            self._year += 1
        self._load_stats()

    # ── 렌더링 ──────────────────────────────────────
    def _day_status(self, d):
        """반환: 'done' | 'missed' | 'pending' | None"""
        key = f"{self._year:04d}-{self._month:02d}-{d:02d}"
        st = self._stats.get(key)
        if not st or st["total"] == 0:
            return None
        if st["taken"] >= st["total"]:
            return "done"
        if date(self._year, self._month, d) >= date.today():
            return "pending"
        return "missed"

    def _render(self):
        self.month_label.setText(f"{self._year}년 {self._month}월")
        self.stats_title.setText(f"{self._month}월 복약 통계")

        # 그리드 비우기
        while self.grid.count():
            item = self.grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        first_weekday, days_in_month = pycalendar.monthrange(self._year, self._month)
        # python weekday: 월=0 → 일요일 시작 컬럼으로 변환
        start_col = (first_weekday + 1) % 7
        today = date.today()

        row, col = 0, start_col
        for d in range(1, days_in_month + 1):
            is_today = (self._year == today.year and self._month == today.month
                        and d == today.day)
            cell = self._make_day_cell(d, self._day_status(d), is_today, col)
            self.grid.addWidget(cell, row, col)
            col += 1
            if col > 6:
                col = 0
                row += 1

        self._update_summary(days_in_month)

    def _make_day_cell(self, day, status, is_today, col):
        cell = QFrame()
        cell.setFixedHeight(62)
        if is_today:
            cell.setStyleSheet(
                f"QFrame {{ background-color: {config.COLOR_CARD_GREEN}; border-radius: 10px; }}")
        else:
            cell.setStyleSheet("QFrame { background: transparent; }")

        vl = QVBoxLayout(cell)
        vl.setContentsMargins(0, 8, 0, 6)
        vl.setSpacing(4)
        vl.setAlignment(Qt.AlignTop)

        num = QLabel(str(day))
        num.setAlignment(Qt.AlignCenter)
        num.setFont(QFont(self.family_b if is_today else self.family_r, 12))
        if col == 0:
            color = config.COLOR_TEXT_SUNDAY
        elif col == 6:
            color = config.COLOR_TEXT_SATURDAY
        else:
            color = config.COLOR_TEXT_DARKNAVY
        num.setStyleSheet(f"color: {color}; background: transparent;")
        vl.addWidget(num)

        # 도트 영역 (상태 없으면 빈 공간 유지)
        dot_color = {
            "done":    COLOR_DONE,
            "missed":  COLOR_MISSED,
            "pending": COLOR_PENDING,
        }.get(status)
        dot_row = QHBoxLayout()
        dot_row.setContentsMargins(0, 0, 0, 0)
        dot_row.setAlignment(Qt.AlignCenter)
        if dot_color:
            dot_row.addWidget(self._make_dot(dot_color, 8))
        else:
            spacer = QLabel()
            spacer.setFixedSize(8, 8)
            spacer.setStyleSheet("background: transparent;")
            dot_row.addWidget(spacer)
        vl.addLayout(dot_row)

        return cell

    def _update_summary(self, days_in_month):
        today = date.today()
        sum_total = sum_taken = 0
        done_days = missed_days = 0

        for d in range(1, days_in_month + 1):
            key = f"{self._year:04d}-{self._month:02d}-{d:02d}"
            st = self._stats.get(key)
            if not st or st["total"] == 0:
                continue
            day_dt = date(self._year, self._month, d)
            if day_dt > today:
                continue   # 미래 제외
            sum_total += st["total"]
            sum_taken += st["taken"]
            if st["taken"] >= st["total"]:
                done_days += 1
            elif day_dt < today:
                missed_days += 1

        rate = round(sum_taken / sum_total * 100) if sum_total > 0 else 0
        self.rate_value.setText(f"{rate}%")
        self.missed_value.setText(f"{missed_days}일")
        self.done_value.setText(f"{done_days}일")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor(config.COLOR_BG_CIRCLE))
        painter.setPen(Qt.NoPen)
        w = self.width()
        h = 60
        rect = QRectF(-w * 0.3, -h * 0.3, w * 1.6, h * 2.2)
        painter.drawEllipse(rect)

    def _on_home(self):
        self.switch_to_home.emit()

    def _on_graph(self):
        self.switch_to_graph.emit()

    def _on_setting(self):
        self.switch_to_setting.emit()
