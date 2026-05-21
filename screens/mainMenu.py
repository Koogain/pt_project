from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QSizePolicy, QScrollArea, QMessageBox
)
from PyQt5.QtGui import QFont, QFontDatabase, QPalette, QColor, QPixmap, QIcon, QPainter
from PyQt5.QtCore import Qt, pyqtSignal, QSize, QRectF
import config
import requests
from datetime import datetime

DAY_ORDER = ["월", "화", "수", "목", "금", "토", "일"]


class ClickableCard(QFrame):
    """클릭 이벤트를 가진 카드 프레임"""
    clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCursor(Qt.PointingHandCursor)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)


class MainMenuWidget(QWidget):
    switch_to_medi     = pyqtSignal()
    switch_to_calendar = pyqtSignal()
    switch_to_graph    = pyqtSignal()
    switch_to_setting  = pyqtSignal()
    switch_to_modify   = pyqtSignal(dict)   # 약 데이터를 dict로 전달

    def __init__(self, parent=None):
        super().__init__(parent)
        self._member_num = 0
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

        # ── 알약PT 텍스트 ──────────────────────────────────────
        app_name_bold = QLabel("알약PT", self)
        app_name_bold.setFont(QFont(self.family_b, 16))
        app_name_bold.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY}; background: transparent;")
        app_name_bold.move(20, 30)
        app_name_bold.adjustSize()

        app_name_sub = QLabel(": 똑똑한 복약 보조", self)
        app_name_sub.setFont(QFont(self.family_b, 16))
        app_name_sub.setStyleSheet("color: #5A7A8A; background: transparent;")
        app_name_sub.move(20 + app_name_bold.width() + 4, 30)
        app_name_sub.adjustSize()

        # ── 알림 아이콘 ──────────────────────────────────────
        alarm_btn = QPushButton(self)
        alarm_pixmap = QPixmap("icons/알림.png").scaled(40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        alarm_btn.setIcon(QIcon(alarm_pixmap))
        alarm_btn.setIconSize(QSize(40, 40))
        alarm_btn.setFixedSize(50, 50)
        alarm_btn.setStyleSheet("QPushButton { background: transparent; border: none; }")
        alarm_btn.setCursor(Qt.PointingHandCursor)
        alarm_btn.move(530, 140)

        # ── 인사말 ──────────────────────────────────────
        self.greeting = QLabel("안녕하세요!", self)
        self.greeting.setFont(QFont(self.family_b, 16))
        self.greeting.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY}; background: transparent;")
        self.greeting.move(20, 130)
        self.greeting.adjustSize()

        # ── 날짜 ──────────────────────────────────────
        now = datetime.now()
        weekdays = ["월요일", "화요일", "수요일", "목요일", "금요일", "토요일", "일요일"]
        date_str = f"오늘도 건강하세요! ({now.year}년 {now.month}월 {now.day}일 {weekdays[now.weekday()]})"
        date_label = QLabel(date_str, self)
        date_label.setFont(QFont(self.family_r, 11))
        date_label.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY}; background: transparent;")
        date_label.move(20, 172)
        date_label.adjustSize()

        # ── 나의 복용 약품 카드 ──────────────────────────────────────
        card = QFrame(self)
        card.setStyleSheet(f"QFrame {{ background-color: {config.COLOR_BG_ICON}; border-radius: 16px; }}")
        card.setGeometry(20, 215, 560, 750)

        card_title = QLabel("나의 복용 약품", card)
        card_title.setFont(QFont(self.family_b, 15))
        card_title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")
        card_title.move(20, 20)
        card_title.adjustSize()

        add_btn = QPushButton("+ 약 등록하기", card)
        add_btn.setFont(QFont(self.family_b, 11))
        add_btn.setFixedSize(160, 40)
        add_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.COLOR_TEXT_SIGNUP2};
                color: white; border: none; border-radius: 10px;
            }}
            QPushButton:hover {{ background-color: #3DA882; }}
        """)
        add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.clicked.connect(self.switch_to_medi)
        add_btn.move(380, 15)

        # 스크롤 영역 (약 목록)
        self.medi_scroll = QScrollArea(card)
        self.medi_scroll.setGeometry(0, 68, 560, 670)
        self.medi_scroll.setWidgetResizable(True)
        self.medi_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        self.medi_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.medi_list_widget = QWidget()
        self.medi_list_widget.setStyleSheet("background: transparent;")
        self.medi_list_layout = QVBoxLayout(self.medi_list_widget)
        self.medi_list_layout.setContentsMargins(16, 8, 16, 16)
        self.medi_list_layout.setSpacing(12)
        self.medi_list_layout.addStretch()

        self.medi_scroll.setWidget(self.medi_list_widget)

        # ── 네비게이션 바 ──────────────────────────────────────
        nav = QWidget(self)
        nav.setGeometry(0, 980, 600, 70)
        nav.setStyleSheet(f"background-color: {config.COLOR_BG_ICON};")
        nav_hl = QHBoxLayout(nav)
        nav_hl.setContentsMargins(10, 5, 10, 5)
        nav_hl.setSpacing(0)

        for icon_path, callback in [
            ("icons/밑단홈.png",    self._on_home),
            ("icons/달력체크.png",  self._on_calendar),
            ("icons/밑단통계.png",  self._on_graph),
            ("icons/설정.png",      self._on_setting),
        ]:
            btn = QPushButton(nav)
            px = QPixmap(icon_path).scaled(32, 32, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            btn.setIcon(QIcon(px))
            btn.setIconSize(QSize(32, 32))
            btn.setFixedSize(60, 60)
            btn.setStyleSheet("QPushButton { background: transparent; border: none; }")
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(callback)
            nav_hl.addWidget(btn)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor(config.COLOR_BG_CIRCLE))
        painter.setPen(Qt.NoPen)
        w = self.width()
        h = 60
        rect = QRectF(-w * 0.3, -h * 0.3, w * 1.6, h * 2.2)
        painter.drawEllipse(rect)

    def set_user(self, name, member_num):
        self._member_num = member_num
        self.greeting.setText(f"안녕하세요, {name}님!")
        self.greeting.adjustSize()
        self.load_medications()

    def set_username(self, name):
        self.greeting.setText(f"안녕하세요, {name}님!")
        self.greeting.adjustSize()

    def load_medications(self):
        # 기존 목록 전체 제거
        while self.medi_list_layout.count() > 0:
            item = self.medi_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.medi_list_layout.addStretch()

        try:
            resp = requests.get(f"http://127.0.0.1:5000/get_medi/{self._member_num}")
            data = resp.json()
        except Exception as e:
            print(f"[ERROR] 약 목록 로드 실패: {e}")
            self._show_empty()
            return

        meds = data.get("meds", [])
        if not meds:
            self._show_empty()
            return

        for med in meds:
            card = self._make_medi_card(med)
            self.medi_list_layout.insertWidget(self.medi_list_layout.count() - 1, card)
            # stretch는 항상 맨 끝에 유지됨

    def _show_empty(self):
        while self.medi_list_layout.count() > 0:
            item = self.medi_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        lbl = QLabel("등록된 약이 없어요.\n+ 약 등록하기를 눌러 약을 추가해보세요!")
        lbl.setFont(QFont(self.family_r, 11))
        lbl.setStyleSheet(f"color: {config.COLOR_TEXT_LIGHTBLUE}; background: transparent;")
        lbl.setAlignment(Qt.AlignCenter)
        self.medi_list_layout.addStretch()
        self.medi_list_layout.addWidget(lbl)
        self.medi_list_layout.addStretch()

    def _make_medi_card(self, med):
        card = ClickableCard()
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {config.COLOR_BACKGROUND};
                border-radius: 14px;
            }}
            QFrame:hover {{
                background-color: #C8DCEA;
            }}
        """)
        card.clicked.connect(lambda m=med: self.switch_to_modify.emit(m))
        h = QHBoxLayout(card)
        h.setContentsMargins(12, 10, 12, 10)
        h.setSpacing(16)
        h.setAlignment(Qt.AlignTop)

        # 약 이미지
        img_frame = QFrame()
        img_frame.setFixedSize(120, 120)
        img_frame.setStyleSheet(f"QFrame {{ background-color: {config.COLOR_CARD_GREEN}; border-radius: 14px; }}")
        img_layout = QVBoxLayout(img_frame)
        img_layout.setContentsMargins(8, 8, 8, 8)
        img_label = QLabel()
        img_label.setAlignment(Qt.AlignCenter)
        img_label.setStyleSheet("background: transparent;")

        photo_path = med.get("photo_path")
        if photo_path:
            px = QPixmap(photo_path)
            if not px.isNull():
                px = px.scaled(104, 104, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                img_label.setPixmap(px)
            else:
                self._set_default_pill(img_label)
        else:
            self._set_default_pill(img_label)

        img_layout.addWidget(img_label)
        # 이미지는 항상 상단 고정
        h.addWidget(img_frame, 0, Qt.AlignTop)

        # 약 정보 (텍스트가 이미지보다 길면 카드가 텍스트에 맞게 늘어남)
        info = QVBoxLayout()
        info.setSpacing(4)
        info.setContentsMargins(0, 0, 0, 0)
        info.setAlignment(Qt.AlignTop)

        name_lbl = QLabel(med["medi_name"])
        name_lbl.setFont(QFont(self.family_b, 16))
        name_lbl.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY}; background: transparent;")
        info.addWidget(name_lbl)
        info.addSpacing(4)

        # 일정 표시
        schedule = med.get("schedule", {})
        sorted_days = sorted(schedule.keys(), key=lambda d: DAY_ORDER.index(d) if d in DAY_ORDER else 99)
        for day in sorted_days:
            times = schedule[day]
            for i, t in enumerate(times):
                row = QHBoxLayout()
                row.setSpacing(12)
                row.setContentsMargins(0, 0, 0, 0)
                day_lbl = QLabel(f"{day}요일" if i == 0 else "")
                day_lbl.setFixedWidth(75)
                day_lbl.setFont(QFont(self.family_r, 12))
                day_lbl.setStyleSheet(f"color: {config.COLOR_TEXT_GRAY}; background: transparent;")
                time_lbl = QLabel(t)
                time_lbl.setFont(QFont(self.family_r, 12))
                time_lbl.setStyleSheet(f"color: {config.COLOR_TEXT_GRAY}; background: transparent;")
                row.addWidget(day_lbl)
                row.addWidget(time_lbl)
                row.addStretch()
                info.addLayout(row)

        h.addLayout(info, 1)

        # 삭제 버튼 (항상 우상단 고정)
        del_btn = QPushButton("✕")
        del_btn.setFixedSize(30, 30)
        del_btn.setFont(QFont(self.family_b, 11))
        del_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF6B6B;
                color: white;
                border: none;
                border-radius: 15px;
            }
            QPushButton:hover { background-color: #E05555; }
        """)
        del_btn.setCursor(Qt.PointingHandCursor)
        del_btn.clicked.connect(lambda _, mid=med["medi_id"], name=med["medi_name"]: self._on_delete(mid, name))

        v = QVBoxLayout()
        v.setAlignment(Qt.AlignTop)
        v.addWidget(del_btn, 0, Qt.AlignTop)
        h.addLayout(v)

        return card

    def _set_default_pill(self, label):
        px = QPixmap("icons/알약11.png")
        px = px.scaled(68, 68, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        label.setPixmap(px)

    def _on_delete(self, medi_id, name):
        reply = QMessageBox.question(
            self, "삭제 확인", f"'{name}'을(를) 삭제하시겠습니까?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return
        try:
            resp = requests.delete(f"http://127.0.0.1:5000/delete_medi/{medi_id}")
            if resp.json().get("success"):
                self.load_medications()
        except Exception as e:
            QMessageBox.critical(self, "오류", f"삭제 실패: {e}")

    def _on_home(self):
        pass

    def _on_calendar(self):
        self.switch_to_calendar.emit()

    def _on_graph(self):
        self.switch_to_graph.emit()

    def _on_setting(self):
        self.switch_to_setting.emit()
