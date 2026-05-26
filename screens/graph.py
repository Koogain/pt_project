from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QScrollArea
)
from PyQt5.QtGui import (
    QFont, QFontDatabase, QPalette, QColor, QPixmap, QIcon,
    QPainter, QPen, QBrush
)
from PyQt5.QtCore import Qt, pyqtSignal, QSize, QRectF, QPointF
import requests
import config

GREEN = config.COLOR_GRAPG_GREEN
RED   = config.COLOR_GRAPG_RED
BLUE  = config.COLOR_GRAPH_BLUE


class BarChartWidget(QWidget):
    """월별 복약 현황 막대 그래프"""
    def __init__(self, family_b, family_r, parent=None):
        super().__init__(parent)
        self.family_b = family_b
        self.family_r = family_r
        self.data = []   # [{label, rate}]
        self.setFixedHeight(235)

    def set_data(self, data):
        self.data = data
        self.update()

    def paintEvent(self, event):
        if not self.data:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()
        top_pad    = 32   # % 라벨
        bottom_pad = 30   # 월 라벨
        plot_h = h - top_pad - bottom_pad

        n = len(self.data)
        slot = w / n
        bar_w = min(slot * 0.55, 54)

        for i, item in enumerate(self.data):
            rate = item["rate"]
            cx   = slot * i + slot / 2
            bar_h = max(plot_h * rate / 100, 4)
            x = cx - bar_w / 2
            y = top_pad + (plot_h - bar_h)

            color = QColor(GREEN if rate >= 80 else RED)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(color))
            painter.drawRoundedRect(QRectF(x, y, bar_w, bar_h), 8, 8)

            # % 라벨
            painter.setPen(QColor(color))
            painter.setFont(QFont(self.family_b, 11))
            painter.drawText(QRectF(cx - slot / 2, y - 26, slot, 22),
                             Qt.AlignCenter, f"{rate}%")

            # 월 라벨
            is_this = item["label"] == "이번달"
            painter.setPen(QColor(config.COLOR_TEXT_DARKNAVY if is_this
                                  else config.COLOR_TEXT_GRAY))
            painter.setFont(QFont(self.family_b if is_this else self.family_r, 10))
            painter.drawText(QRectF(cx - slot / 2, h - bottom_pad + 2, slot, 22),
                             Qt.AlignCenter, item["label"])

        # 하단 점선
        pen = QPen(QColor(config.COLOR_INPUT_LINE))
        pen.setStyle(Qt.DashLine)
        painter.setPen(pen)
        painter.drawLine(0, top_pad + plot_h, w, top_pad + plot_h)


class LineChartWidget(QWidget):
    """주간 복약률 추이 선 그래프"""
    def __init__(self, family_b, family_r, parent=None):
        super().__init__(parent)
        self.family_b = family_b
        self.family_r = family_r
        self.data = []
        self.setFixedHeight(180)

    def set_data(self, data):
        self.data = data
        self.update()

    def paintEvent(self, event):
        if not self.data:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()
        left_pad   = 66
        top_pad    = 28
        bottom_pad = 28
        plot_h = h - top_pad - bottom_pad
        plot_w = w - left_pad - 20

        # Y축 그리드 (0 / 50 / 100)
        painter.setFont(QFont(self.family_r, 9))
        for val in (0, 50, 100):
            y = top_pad + plot_h * (1 - val / 100)
            painter.setPen(QColor(config.COLOR_INPUT_LINE))
            painter.drawLine(left_pad, int(y), w - 20, int(y))
            painter.setPen(QColor(config.COLOR_TEXT_GRAY))
            painter.drawText(QRectF(6, y - 10, left_pad - 14, 20),
                             Qt.AlignRight | Qt.AlignVCenter, f"{val}%")

        n = len(self.data)
        pts = []
        for i, item in enumerate(self.data):
            x = left_pad + (plot_w * i / (n - 1) if n > 1 else plot_w / 2)
            y = top_pad + plot_h * (1 - item["rate"] / 100)
            pts.append(QPointF(x, y))

        # 선
        pen = QPen(QColor(GREEN))
        pen.setWidth(3)
        painter.setPen(pen)
        for i in range(len(pts) - 1):
            painter.drawLine(pts[i], pts[i + 1])

        # 점 + 라벨
        for i, (pt, item) in enumerate(zip(pts, self.data)):
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(QColor(GREEN)))
            painter.drawEllipse(pt, 6, 6)
            painter.setBrush(QBrush(QColor("#FFFFFF")))
            painter.drawEllipse(pt, 3, 3)

            painter.setPen(QColor(config.COLOR_TEXT_DARKNAVY))
            painter.setFont(QFont(self.family_b, 10))
            painter.drawText(QRectF(pt.x() - 40, pt.y() - 28, 80, 20),
                             Qt.AlignCenter, f"{item['rate']}%")

            painter.setPen(QColor(config.COLOR_TEXT_GRAY))
            painter.setFont(QFont(self.family_r, 10))
            painter.drawText(QRectF(pt.x() - 40, h - bottom_pad + 4, 80, 20),
                             Qt.AlignCenter, item["label"])


class MediRateBar(QWidget):
    """약별 복약률 가로 막대"""
    def __init__(self, family_b, family_r, name, rate, color, parent=None):
        super().__init__(parent)
        self.family_b = family_b
        self.family_r = family_r
        self.name  = name
        self.rate  = rate
        self.color = color
        self.setFixedHeight(56)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w = self.width()

        # 이름
        painter.setPen(QColor(config.COLOR_TEXT_DARKNAVY))
        painter.setFont(QFont(self.family_b, 12))
        painter.drawText(QRectF(0, 0, w - 60, 24),
                         Qt.AlignLeft | Qt.AlignVCenter, self.name)

        # 퍼센트
        painter.setPen(QColor(self.color))
        painter.setFont(QFont(self.family_b, 13))
        painter.drawText(QRectF(w - 60, 0, 60, 24),
                         Qt.AlignRight | Qt.AlignVCenter, f"{self.rate}%")

        # 트랙
        track_y = 32
        track_h = 14
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(QColor(config.COLOR_INPUT_BG)))
        painter.drawRoundedRect(QRectF(0, track_y, w, track_h), 7, 7)

        # 채움
        fill_w = max(w * self.rate / 100, track_h)
        painter.setBrush(QBrush(QColor(self.color)))
        painter.drawRoundedRect(QRectF(0, track_y, fill_w, track_h), 7, 7)


class GraphWidget(QWidget):
    switch_to_home     = pyqtSignal()
    switch_to_calendar = pyqtSignal()
    switch_to_setting  = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._user_id = ""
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
        title = QLabel("복약 통계")
        title.setFont(QFont(self.family_b, 22))
        title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY}; background: transparent;")
        hl.addWidget(title)
        root.addWidget(header)

        # ── 스크롤 콘텐츠 ──────────────────────────────────────
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        content = QWidget()
        content.setStyleSheet("background: transparent;")
        cl = QVBoxLayout(content)
        cl.setContentsMargins(20, 58, 20, 20)
        cl.setSpacing(16)

        cl.addWidget(self._build_monthly_card())
        cl.addWidget(self._build_weekly_card())
        cl.addWidget(self._build_medi_card())
        cl.addStretch()

        scroll.setWidget(content)
        root.addWidget(scroll)

        # ── 네비게이션 바 ──────────────────────────────────────
        nav = QWidget()
        nav.setFixedHeight(70)
        nav.setStyleSheet(f"background-color: {config.COLOR_BG_ICON};")
        nav_hl = QHBoxLayout(nav)
        nav_hl.setContentsMargins(10, 5, 10, 5)
        nav_hl.setSpacing(0)

        for icon_path, callback in [
            ("icons/홈미클릭.png",  self._on_home),
            ("icons/달력체크.png",  self._on_calendar),
            ("icons/통계클릭.png",  None),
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

    def _card(self, title_text):
        card = QFrame()
        card.setStyleSheet(
            f"QFrame {{ background-color: {config.COLOR_BG_ICON}; border-radius: 16px; }}")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(20, 18, 20, 18)
        cl.setSpacing(10)
        title = QLabel(title_text)
        title.setFont(QFont(self.family_b, 14))
        title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")
        cl.addWidget(title)
        return card, cl

    def _build_monthly_card(self):
        card, cl = self._card("월별 복약 현황 (최근 6개월)")

        self.bar_chart = BarChartWidget(self.family_b, self.family_r)
        cl.addWidget(self.bar_chart)

        # 범례
        legend = QHBoxLayout()
        for color, text in [(GREEN, "80% 이상"), (RED, "80% 미만")]:
            dot = QLabel()
            dot.setFixedSize(11, 11)
            dot.setStyleSheet(f"background-color: {color}; border-radius: 5px;")
            t = QLabel(text)
            t.setFont(QFont(self.family_r, 10))
            t.setStyleSheet(f"color: {config.COLOR_TEXT_GRAY};")
            legend.addWidget(dot)
            legend.addSpacing(5)
            legend.addWidget(t)
            legend.addSpacing(18)
        legend.addStretch()
        cl.addLayout(legend)
        return card

    def _build_weekly_card(self):
        card, cl = self._card("주간 복약률 추이")
        self.line_chart = LineChartWidget(self.family_b, self.family_r)
        cl.addWidget(self.line_chart)
        return card

    def _build_medi_card(self):
        card, cl = self._card("약별 복약률")
        self.medi_container = QVBoxLayout()
        self.medi_container.setSpacing(8)
        cl.addLayout(self.medi_container)
        self.medi_empty = QLabel("등록된 약이 없습니다.")
        self.medi_empty.setFont(QFont(self.family_r, 11))
        self.medi_empty.setStyleSheet(f"color: {config.COLOR_TEXT_GRAY};")
        self.medi_empty.setAlignment(Qt.AlignCenter)
        cl.addWidget(self.medi_empty)
        return card

    # ── 데이터 ──────────────────────────────────────
    def set_user_id(self, user_id):
        self._user_id = user_id
        self._load_stats()

    def _load_stats(self):
        try:
            resp = requests.get(
                f"http://127.0.0.1:5000/get_graph_stats/{self._user_id}")
            data = resp.json()
        except Exception as e:
            print(f"[ERROR] 그래프 통계 로드 실패: {e}")
            return

        if not data.get("success"):
            return

        self.bar_chart.set_data(data.get("monthly", []))
        self.line_chart.set_data(data.get("weekly", []))
        self._render_medi(data.get("per_medi", []))

    def _render_medi(self, per_medi):
        # 기존 막대 제거
        while self.medi_container.count():
            item = self.medi_container.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not per_medi:
            self.medi_empty.setVisible(True)
            return
        self.medi_empty.setVisible(False)

        colors = [GREEN, BLUE]
        for i, medi in enumerate(per_medi):
            bar = MediRateBar(
                self.family_b, self.family_r,
                medi["name"], medi["rate"], colors[i % len(colors)]
            )
            self.medi_container.addWidget(bar)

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

    def _on_calendar(self):
        self.switch_to_calendar.emit()

    def _on_setting(self):
        self.switch_to_setting.emit()
