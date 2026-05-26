from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QScrollArea, QFileDialog
)
from PyQt5.QtGui import (
    QFont, QFontDatabase, QPalette, QColor,
    QPixmap, QIcon, QPainter, QPainterPath
)
from PyQt5.QtCore import Qt, pyqtSignal, QSize, QRectF
import requests
import config


class AvatarWidget(QWidget):
    """클릭하면 사진을 선택할 수 있는 프로필 아바타"""
    clicked = pyqtSignal()

    def __init__(self, size=62, parent=None):
        super().__init__(parent)
        self._size = size
        self._pixmap = None
        self.setFixedSize(size, size)
        self.setCursor(Qt.PointingHandCursor)

    def set_photo(self, path):
        px = QPixmap(path)
        if not px.isNull():
            self._pixmap = px.scaled(self._size, self._size,
                                     Qt.KeepAspectRatioByExpanding,
                                     Qt.SmoothTransformation)
            self.update()

    def clear_photo(self):
        self._pixmap = None
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # 원형 클리핑
        path = QPainterPath()
        path.addEllipse(QRectF(0, 0, self._size, self._size))
        painter.setClipPath(path)

        if self._pixmap:
            # 사진이 있으면 원형으로 표시
            x = (self._size - self._pixmap.width()) // 2
            y = (self._size - self._pixmap.height()) // 2
            painter.drawPixmap(x, y, self._pixmap)
        else:
            # 기본 실루엣
            painter.setBrush(QColor(config.COLOR_BG_CIRCLE))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(QRectF(0, 0, self._size, self._size))

            painter.setBrush(QColor("#8AAABB"))
            head_r = self._size * 0.18
            cx = self._size / 2
            painter.drawEllipse(QRectF(cx - head_r, self._size * 0.17,
                                       head_r * 2, head_r * 2))

            body_path = QPainterPath()
            bx, by = self._size / 2, self._size * 0.78
            br = self._size * 0.28
            body_path.moveTo(bx - br, by)
            body_path.arcTo(QRectF(bx - br, by - br, br * 2, br * 2), 180, 180)
            body_path.closeSubpath()
            painter.drawPath(body_path)

        # 테두리 원
        painter.setClipping(False)
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QColor(config.COLOR_INPUT_LINE))
        painter.drawEllipse(QRectF(0.5, 0.5, self._size - 1, self._size - 1))


class SettingWidget(QWidget):
    switch_to_home     = pyqtSignal()
    switch_to_calendar = pyqtSignal()
    switch_to_graph    = pyqtSignal()
    switch_to_user     = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._user_id = ""
        self._name = ""
        self._photo_path = None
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
        title = QLabel("설정")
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
        self.cl = QVBoxLayout(content)
        self.cl.setContentsMargins(20, 50, 20, 20)
        self.cl.setSpacing(16)

        self._build_profile_card()

        # ── 메뉴 항목 ──────────────────────────────────────
        for label in ["문의하기"]:
            self.cl.addWidget(self._make_menu_row(label))

        # ── 앱버전 ──────────────────────────────────────
        version_card = QFrame()
        version_card.setFixedHeight(96)
        version_card.setStyleSheet(
            f"QFrame {{ background-color: {config.COLOR_BG_ICON}; border-radius: 16px; }}")
        vl = QHBoxLayout(version_card)
        vl.setContentsMargins(22, 0, 22, 0)
        v_left = QLabel("앱버전")
        v_left.setFont(QFont(self.family_b, 14))
        v_left.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")
        v_right = QLabel("1.0.0 v")
        v_right.setFont(QFont(self.family_r, 14))
        v_right.setStyleSheet(f"color: {config.COLOR_TEXT_GRAY};")
        vl.addWidget(v_left)
        vl.addStretch()
        vl.addWidget(v_right)
        self.cl.addWidget(version_card)

        self.cl.addStretch()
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
            ("icons/밑단통계.png",  self._on_graph),
            ("icons/설정클릭.png",  None),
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

    def _build_profile_card(self):
        card = QFrame()
        card.setFixedHeight(110)
        card.setStyleSheet(
            f"QFrame {{ background-color: {config.COLOR_BG_ICON}; border-radius: 16px; }}")
        hl = QHBoxLayout(card)
        hl.setContentsMargins(20, 0, 20, 0)
        hl.setSpacing(16)

        # 프로필 이미지
        profile_img = QLabel()
        px = QPixmap("icons/설정프로필.png").scaled(62, 62, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        profile_img.setPixmap(px)
        profile_img.setFixedSize(62, 62)
        profile_img.setAlignment(Qt.AlignCenter)
        profile_img.setStyleSheet("background: transparent;")
        hl.addWidget(profile_img, 0, Qt.AlignVCenter)

        # 이름 + 전화번호
        info = QVBoxLayout()
        info.setSpacing(0)
        info.setContentsMargins(0, 0, 0, 0)
        self.name_label = QLabel(self._name if self._name else "사용자")
        self.name_label.setFont(QFont(self.family_b, 16))
        self.name_label.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")
        self.name_label.setContentsMargins(0, 14, 0, 0)
        info.addWidget(self.name_label)
        self.phone_label = QLabel("")
        self.phone_label.setFont(QFont(self.family_r, 12))
        self.phone_label.setStyleSheet(f"color: {config.COLOR_TEXT_GRAY};")
        self.phone_label.setContentsMargins(0, 0, 0, 26)
        info.addWidget(self.phone_label)
        hl.addLayout(info)
        hl.addStretch()

        # 관리 버튼
        manage_btn = QPushButton("관리")
        manage_btn.setFont(QFont(self.family_b, 14))
        manage_btn.setFixedSize(86, 44)
        manage_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.COLOR_TEXT_SIGNUP2};
                color: white;
                border: none;
                border-radius: 12px;
            }}
            QPushButton:hover {{ background-color: #3DA882; }}
        """)
        manage_btn.setCursor(Qt.PointingHandCursor)
        manage_btn.clicked.connect(self.switch_to_user)
        hl.addWidget(manage_btn, 0, Qt.AlignVCenter)

        self.cl.addWidget(card)

    def _make_menu_row(self, text):
        card = QFrame()
        card.setFixedHeight(96)
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {config.COLOR_BG_ICON};
                border-radius: 16px;
            }}
            QFrame:hover {{ background-color: #EAF4FB; }}
        """)
        card.setCursor(Qt.PointingHandCursor)
        hl = QHBoxLayout(card)
        hl.setContentsMargins(22, 0, 18, 0)
        hl.setSpacing(0)

        text_lbl = QLabel(text)
        text_lbl.setFont(QFont(self.family_b, 15))
        text_lbl.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY}; background: transparent;")

        arrow = QLabel("›")
        arrow.setFont(QFont(self.family_r, 22))
        arrow.setStyleSheet(f"color: {config.COLOR_TEXT_GRAY}; background: transparent;")

        hl.addWidget(text_lbl)
        hl.addStretch()
        hl.addWidget(arrow)
        return card

    def _on_change_photo(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "프로필 사진 선택", "", "이미지 (*.png *.jpg *.jpeg *.bmp)"
        )
        if path:
            self._photo_path = path
            self.avatar.set_photo(path)

    def set_user(self, name, user_id):
        self._name = name
        self._user_id = user_id
        self.name_label.setText(name)
        self._load_phone()

    def _load_phone(self):
        try:
            resp = requests.get(f"http://127.0.0.1:5000/get_user/{self._user_id}")
            data = resp.json()
            if data.get("success"):
                self.phone_label.setText(data.get("phone", ""))
        except Exception as e:
            print(f"[ERROR] 사용자 정보 로드 실패: {e}")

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

    def _on_graph(self):
        self.switch_to_graph.emit()
