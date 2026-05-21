from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QFrame, QScrollArea, QFileDialog, QTimeEdit, QSizePolicy, QMessageBox
)
from PyQt5.QtCore import QTimer
import requests
from PyQt5.QtGui import QFont, QFontDatabase, QPalette, QColor, QPainter, QPixmap, QIcon
from PyQt5.QtCore import Qt, QRectF, pyqtSignal, QTime, QSize, QPoint

import config

DAY_ORDER = ["월", "화", "수", "목", "금", "토", "일"]


class DayTimeSection(QWidget):
    """요일별 시간 입력 섹션 (초기 시간 지정 가능)"""
    def __init__(self, day, family_b, family_r, initial_times=None, parent=None):
        super().__init__(parent)
        self.day = day
        self.family_b = family_b
        self.family_r = family_r
        if initial_times:
            self._times = []
            for t_str in initial_times:
                parts = t_str.split(":")
                self._times.append(QTime(int(parts[0]), int(parts[1])))
        else:
            self._times = [QTime(8, 0)]
        self.setStyleSheet("background: transparent;")
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(4)
        self._rebuild()

    def _rebuild(self):
        while self._layout.count():
            item = self._layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for i in range(len(self._times)):
            self._layout.addWidget(self._make_row(i))

    def _make_row(self, idx):
        row = QWidget()
        row.setStyleSheet("background: transparent;")
        h = QHBoxLayout(row)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(8)

        label = QLabel(f"{self.day}요일" if idx == 0 else "")
        label.setFixedWidth(85)
        label.setFont(QFont(self.family_r, 15))
        label.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY}; background: transparent;")
        h.addWidget(label)

        te = QTimeEdit()
        te.setTime(self._times[idx])
        te.setDisplayFormat("HH:mm")
        te.setFixedSize(150, 56)
        te.setStyleSheet(f"""
            QTimeEdit {{
                background-color: {config.COLOR_INPUT_BG};
                border: 1.5px solid {config.COLOR_INPUT_LINE};
                border-radius: 10px;
                padding: 0 12px;
                color: {config.COLOR_TEXT_BLACK};
                font-size: 20px;
            }}
            QTimeEdit::up-button, QTimeEdit::down-button {{ width: 0px; }}
        """)
        te.timeChanged.connect(lambda t, i=idx: self._on_time_changed(i, t))
        h.addWidget(te)
        h.addStretch()

        if len(self._times) > 1:
            minus = QPushButton("－")
            minus.setFixedSize(46, 46)
            minus.setFont(QFont(self.family_b, 18))
            minus.setStyleSheet(self._circle_btn_style())
            minus.setCursor(Qt.PointingHandCursor)
            minus.clicked.connect(lambda _, i=idx: self._remove(i))
            h.addWidget(minus)

        if idx == len(self._times) - 1:
            plus = QPushButton("＋")
            plus.setFixedSize(46, 46)
            plus.setFont(QFont(self.family_b, 18))
            plus.setStyleSheet(self._circle_btn_style())
            plus.setCursor(Qt.PointingHandCursor)
            plus.clicked.connect(self._add)
            h.addWidget(plus)

        return row

    def _circle_btn_style(self):
        return f"""
            QPushButton {{
                background-color: {config.COLOR_BG_CIRCLE};
                color: {config.COLOR_TEXT_DARKNAVY};
                border: none;
                border-radius: 16px;
            }}
            QPushButton:hover {{ background-color: {config.COLOR_INPUT_LINE}; }}
        """

    def _on_time_changed(self, idx, time):
        self._times[idx] = time

    def _add(self):
        self._times.append(QTime(8, 0))
        self._rebuild()

    def _remove(self, idx):
        self._times.pop(idx)
        self._rebuild()

    def get_times(self):
        return [t.toString("HH:mm") for t in self._times]


class ModifyWidget(QWidget):
    switch_to_main = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._medi_id = None
        self._member_num = 0
        self._selected_days = []
        self._med_type = None
        self._photo_path = None
        self._day_sections = {}
        self._init_ui()

    def _get_family(self, key):
        fid = QFontDatabase.addApplicationFont(config.FONTS[key])
        return QFontDatabase.applicationFontFamilies(fid)[0]

    def _input_style(self):
        return f"""
            QLineEdit {{
                background-color: {config.COLOR_INPUT_BG};
                border: 1.5px solid {config.COLOR_INPUT_LINE};
                border-radius: 10px;
                padding: 0 14px;
                color: {config.COLOR_TEXT_BLACK};
            }}
        """

    def _type_btn_style(self, selected):
        if selected:
            return f"""
                QPushButton {{
                    background-color: {config.COLOR_NAVI};
                    color: white;
                    border: none;
                    border-radius: 8px;
                }}
            """
        return f"""
            QPushButton {{
                background-color: {config.COLOR_INPUT_BG};
                border: 1.5px solid {config.COLOR_INPUT_LINE};
                border-radius: 8px;
            }}
            QPushButton:hover {{ background-color: {config.COLOR_BG_CIRCLE}; }}
        """

    def _type_text_btn_style(self, selected):
        if selected:
            return f"""
                QPushButton {{
                    background-color: {config.COLOR_NAVI};
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 0 10px;
                }}
            """
        return f"""
            QPushButton {{
                background-color: {config.COLOR_INPUT_BG};
                border: 1.5px solid {config.COLOR_INPUT_LINE};
                border-radius: 8px;
                color: {config.COLOR_TEXT_DARKNAVY};
                padding: 0 10px;
            }}
            QPushButton:hover {{ background-color: {config.COLOR_BG_CIRCLE}; }}
        """

    def _day_btn_style(self, selected):
        if selected:
            return f"""
                QPushButton {{
                    background-color: {config.COLOR_NAVI};
                    color: white;
                    border: none;
                    border-radius: 22px;
                }}
            """
        return f"""
            QPushButton {{
                background-color: {config.COLOR_BG_CIRCLE};
                color: {config.COLOR_TEXT_DARKNAVY};
                border: none;
                border-radius: 22px;
            }}
            QPushButton:hover {{ background-color: {config.COLOR_INPUT_LINE}; }}
        """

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
        header.setFixedHeight(75)
        header.setStyleSheet("background: transparent;")
        hl = QVBoxLayout(header)
        hl.setAlignment(Qt.AlignBottom)
        hl.setContentsMargins(0, 0, 0, 2)
        title = QLabel("약 수정하기")
        title.setFont(QFont(self.family_b, 20))
        title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY}; background: transparent;")
        title.setAlignment(Qt.AlignCenter)
        hl.addWidget(title)
        root.addWidget(header)

        # ── 스크롤 영역 ──────────────────────────────────────
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        content_widget = QWidget()
        content_widget.setStyleSheet("background: transparent;")
        self.content_layout = QVBoxLayout(content_widget)
        self.content_layout.setContentsMargins(20, 65, 20, 20)
        self.content_layout.setSpacing(8)

        self._build_basic_info()
        self._build_schedule()

        scroll.setWidget(content_widget)
        root.addWidget(scroll)

        # ── 하단 버튼 ──────────────────────────────────────
        btn_area = QWidget()
        btn_area.setFixedHeight(60)
        btn_area.setStyleSheet(f"background-color: {config.COLOR_BACKGROUND};")
        bl = QHBoxLayout(btn_area)
        bl.setContentsMargins(20, 8, 20, 8)
        bl.setSpacing(10)

        save_btn = QPushButton("수정하기")
        save_btn.setFont(QFont(self.family_b, 13))
        save_btn.setFixedHeight(44)
        save_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.COLOR_CARD_REGISTER};
                color: white;
                border: none;
                border-radius: 10px;
            }}
            QPushButton:hover {{ background-color: #3DA882; }}
        """)
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self._on_update)
        bl.addWidget(save_btn)

        cancel_btn = QPushButton("수정취소")
        cancel_btn.setFont(QFont(self.family_b, 13))
        cancel_btn.setFixedHeight(44)
        cancel_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.COLOR_CARD_CANCEL};
                color: {config.COLOR_TEXT_DARKNAVY};
                border: none;
                border-radius: 10px;
            }}
            QPushButton:hover {{ background-color: #E0D040; }}
        """)
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.clicked.connect(self.switch_to_main)
        bl.addWidget(cancel_btn)

        root.addWidget(btn_area)

        # ── 네비게이션 바 ──────────────────────────────────────
        nav = QWidget()
        nav.setFixedHeight(70)
        nav.setStyleSheet(f"background-color: {config.COLOR_BG_ICON};")
        nav_layout = QHBoxLayout(nav)
        nav_layout.setContentsMargins(10, 5, 10, 5)
        nav_layout.setSpacing(0)

        for icon_path in ["icons/밑단홈.png", "icons/달력체크.png", "icons/밑단통계.png", "icons/설정.png"]:
            btn = QPushButton()
            px = QPixmap(icon_path).scaled(32, 32, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            btn.setIcon(QIcon(px))
            btn.setIconSize(QSize(32, 32))
            btn.setFixedSize(60, 60)
            btn.setStyleSheet("QPushButton { background: transparent; border: none; }")
            btn.setCursor(Qt.PointingHandCursor)
            if icon_path == "icons/밑단홈.png":
                btn.clicked.connect(self.switch_to_main)
            nav_layout.addWidget(btn)

        root.addWidget(nav)

    def _build_basic_info(self):
        card = QFrame()
        card.setStyleSheet(f"QFrame {{ background-color: {config.COLOR_BG_ICON}; border-radius: 16px; }}")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(20, 20, 20, 20)
        cl.setSpacing(16)

        sec_title = QLabel("약 기본 정보")
        sec_title.setFont(QFont(self.family_b, 17))
        sec_title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")
        cl.addWidget(sec_title)

        top = QHBoxLayout()
        top.setSpacing(16)

        # 사진 버튼
        self.photo_btn = QPushButton()
        self.photo_btn.setFixedSize(120, 120)
        self.photo_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.COLOR_CARD_ORANGE};
                border: none;
                border-radius: 16px;
            }}
            QPushButton:hover {{ background-color: #FDDFC8; }}
        """)
        self.photo_btn.setCursor(Qt.PointingHandCursor)
        self.photo_btn.clicked.connect(self._on_photo)

        pb_layout = QVBoxLayout(self.photo_btn)
        pb_layout.setSpacing(4)
        pb_layout.setAlignment(Qt.AlignCenter)
        cam = QLabel()
        cam_px = QPixmap("icons/카메라.png").scaled(48, 48, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        cam.setPixmap(cam_px)
        cam.setAlignment(Qt.AlignCenter)
        cam.setStyleSheet("background: transparent;")
        pb_layout.addWidget(cam)
        self.photo_add_label = QLabel("+사진 추가")
        self.photo_add_label.setAlignment(Qt.AlignCenter)
        self.photo_add_label.setFont(QFont(self.family_r, 8))
        self.photo_add_label.setStyleSheet(f"color: {config.COLOR_TEXT_GRAY}; background: transparent;")
        pb_layout.addWidget(self.photo_add_label)

        top.addWidget(self.photo_btn)

        # 이름 + 종류
        right = QVBoxLayout()
        right.setSpacing(12)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("약 이름 (예: 비타민 C)")
        self.name_input.setFixedHeight(54)
        self.name_input.setFont(QFont(self.family_r, 13))
        self.name_input.setStyleSheet(self._input_style())
        right.addWidget(self.name_input)

        type_row = QHBoxLayout()
        type_row.setSpacing(8)
        type_label = QLabel("약 종류")
        type_label.setFont(QFont(self.family_b, 13))
        type_label.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY}; background: transparent;")
        type_row.addWidget(type_label)

        self.type_btns = {}
        for icon_path, name in [("icons/알약.png", "알약"), ("icons/가루약.png", "가루약"), ("icons/주사약.png", "주사약")]:
            b = QPushButton()
            px = QPixmap(icon_path).scaled(30, 30, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            b.setIcon(QIcon(px))
            b.setIconSize(QSize(30, 30))
            b.setFixedSize(44, 44)
            b.setStyleSheet(self._type_btn_style(False))
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _, n=name: self._on_type(n))
            self.type_btns[name] = b
            type_row.addWidget(b)

        self._more_btn = QPushButton("∨")
        self._more_btn.setFixedSize(44, 44)
        self._more_btn.setFont(QFont(self.family_b, 13))
        self._more_btn.setStyleSheet(self._type_btn_style(False))
        self._more_btn.setCursor(Qt.PointingHandCursor)
        self._more_btn.clicked.connect(self._toggle_extra_types)
        type_row.addWidget(self._more_btn)
        type_row.addStretch()
        right.addLayout(type_row)

        top.addLayout(right)
        cl.addLayout(top)

        self.purpose_input = QLineEdit()
        self.purpose_input.setPlaceholderText("복용 목적(예: 혈압, 비타민)")
        self.purpose_input.setFixedHeight(54)
        self.purpose_input.setFont(QFont(self.family_r, 13))
        self.purpose_input.setStyleSheet(self._input_style())
        cl.addWidget(self.purpose_input)

        self.content_layout.addWidget(card)

        # 추가 약 종류 팝업 — 기존 UI 위에 오버레이
        self._extra_popup = QFrame(self)
        self._extra_popup.setStyleSheet(f"""
            QFrame {{
                background-color: {config.COLOR_BG_ICON};
                border: 1.5px solid {config.COLOR_INPUT_LINE};
                border-radius: 10px;
            }}
        """)
        popup_vl = QVBoxLayout(self._extra_popup)
        popup_vl.setContentsMargins(10, 10, 10, 10)
        popup_vl.setSpacing(6)
        self._extra_type_btns = {}
        for name in ["시럽", "연고", "패치", "안약", "흡입제", "캡슐", "기타"]:
            b = QPushButton(name)
            b.setFont(QFont(self.family_r, 13))
            b.setFixedHeight(42)
            b.setStyleSheet(self._type_text_btn_style(False))
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _, n=name: self._select_extra_type(n))
            self._extra_type_btns[name] = b
            popup_vl.addWidget(b)
        self._extra_popup.adjustSize()
        self._extra_popup.setVisible(False)

    def _build_schedule(self):
        sched_card = QFrame()
        sched_card.setStyleSheet(f"QFrame {{ background-color: {config.COLOR_BG_ICON}; border-radius: 16px; }}")
        sched_card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.sched_layout = QVBoxLayout(sched_card)
        self.sched_layout.setContentsMargins(16, 16, 16, 16)
        self.sched_layout.setSpacing(12)

        sec_title = QLabel("복용 일정 설정")
        sec_title.setFont(QFont(self.family_b, 17))
        sec_title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")
        self.sched_layout.addWidget(sec_title)

        days_title = QLabel("복용 요일")
        days_title.setFont(QFont(self.family_b, 16))
        days_title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")
        self.sched_layout.addWidget(days_title)

        days_row = QHBoxLayout()
        days_row.setSpacing(8)
        self.day_btns = {}
        for day in DAY_ORDER:
            b = QPushButton(day)
            b.setFixedSize(56, 56)
            b.setFont(QFont(self.family_b, 15))
            b.setStyleSheet(self._day_btn_style(False))
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _, d=day: self._on_day_toggle(d))
            self.day_btns[day] = b
            days_row.addWidget(b)
        days_row.addStretch()
        self.sched_layout.addLayout(days_row)

        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet(f"color: {config.COLOR_INPUT_LINE};")
        line.setFixedHeight(1)
        self.sched_layout.addWidget(line)

        time_title = QLabel("반복 시간")
        time_title.setFont(QFont(self.family_b, 16))
        time_title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")
        self.sched_layout.addWidget(time_title)

        self.time_container = QVBoxLayout()
        self.time_container.setSpacing(8)
        self.sched_layout.addLayout(self.time_container)

        self.sched_layout.addStretch()
        self.content_layout.addWidget(sched_card, 1)

    # ── 기존 약 데이터로 폼 채우기 ──────────────────────────────────────
    def set_med(self, med):
        """화면 표시 전 기존 데이터를 폼에 채운다."""
        self._clear_form()

        self._medi_id = med["medi_id"]
        self.name_input.setText(med.get("medi_name", ""))
        self.purpose_input.setText(med.get("purpose", "") or "")

        if med.get("medi_type") and med["medi_type"] in self.type_btns:
            self._on_type(med["medi_type"])

        photo_path = med.get("photo_path")
        if photo_path:
            px = QPixmap(photo_path)
            if not px.isNull():
                self._photo_path = photo_path
                self._set_photo_preview(px)

        schedule = med.get("schedule", {})
        sorted_days = sorted(schedule.keys(), key=lambda d: DAY_ORDER.index(d) if d in DAY_ORDER else 99)
        for day in sorted_days:
            times = schedule[day]
            self._selected_days.append(day)
            self.day_btns[day].setStyleSheet(self._day_btn_style(True))
            section = DayTimeSection(day, self.family_b, self.family_r, initial_times=times)
            self._day_sections[day] = section
            self.time_container.addWidget(section)

    def _clear_form(self):
        self.name_input.setText("")
        self.purpose_input.setText("")
        self._photo_path = None
        self._med_type = None
        self._medi_id = None

        for btn in self.day_btns.values():
            btn.setStyleSheet(self._day_btn_style(False))
        for btn in self.type_btns.values():
            btn.setStyleSheet(self._type_btn_style(False))
        for btn in self._extra_type_btns.values():
            btn.setStyleSheet(self._type_text_btn_style(False))
        self._extra_popup.setVisible(False)
        self._more_btn.setText("∨")

        for day in list(self._day_sections.keys()):
            section = self._day_sections.pop(day)
            self.time_container.removeWidget(section)
            section.deleteLater()
        self._selected_days.clear()

        layout = self.photo_btn.layout()
        for i in reversed(range(layout.count())):
            w = layout.itemAt(i).widget()
            if w:
                w.deleteLater()
        cam = QLabel()
        cam_px = QPixmap("icons/카메라.png").scaled(40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        cam.setPixmap(cam_px)
        cam.setAlignment(Qt.AlignCenter)
        cam.setStyleSheet("background: transparent;")
        layout.addWidget(cam)
        add_lbl = QLabel("+사진 추가")
        add_lbl.setAlignment(Qt.AlignCenter)
        add_lbl.setFont(QFont(self.family_r, 7))
        add_lbl.setStyleSheet(f"color: {config.COLOR_TEXT_GRAY}; background: transparent;")
        layout.addWidget(add_lbl)

    def _set_photo_preview(self, pixmap):
        px = pixmap.scaled(96, 96, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
        layout = self.photo_btn.layout()
        for i in reversed(range(layout.count())):
            w = layout.itemAt(i).widget()
            if w:
                w.deleteLater()
        img = QLabel()
        img.setPixmap(px)
        img.setAlignment(Qt.AlignCenter)
        img.setStyleSheet("background: transparent;")
        layout.addWidget(img)

    # ── 인터랙션 ──────────────────────────────────────
    def _on_day_toggle(self, day):
        if day in self._selected_days:
            self._selected_days.remove(day)
            self.day_btns[day].setStyleSheet(self._day_btn_style(False))
            self._remove_day_section(day)
        else:
            self._selected_days.append(day)
            self.day_btns[day].setStyleSheet(self._day_btn_style(True))
            self._add_day_section(day)

    def _add_day_section(self, day):
        section = DayTimeSection(day, self.family_b, self.family_r)
        self._day_sections[day] = section
        sorted_days = sorted(self._selected_days, key=lambda d: DAY_ORDER.index(d))
        idx = sorted_days.index(day)
        self.time_container.insertWidget(idx, section)

    def _remove_day_section(self, day):
        if day in self._day_sections:
            section = self._day_sections.pop(day)
            self.time_container.removeWidget(section)
            section.deleteLater()

    def _toggle_extra_types(self):
        if self._extra_popup.isVisible():
            self._extra_popup.setVisible(False)
            self._more_btn.setText("∨")
        else:
            pos = self._more_btn.mapTo(self, QPoint(0, self._more_btn.height() + 4))
            self._extra_popup.move(pos)
            self._extra_popup.raise_()
            self._extra_popup.setVisible(True)
            self._more_btn.setText("∧")

    def _select_extra_type(self, name):
        self._on_type(name)
        self._extra_popup.setVisible(False)
        self._more_btn.setText("∨")

    def _on_type(self, selected):
        self._med_type = selected
        for name, btn in self.type_btns.items():
            btn.setStyleSheet(self._type_btn_style(name == selected))
        for name, btn in self._extra_type_btns.items():
            btn.setStyleSheet(self._type_text_btn_style(name == selected))

    def _on_photo(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "사진 선택", "", "이미지 (*.png *.jpg *.jpeg *.bmp)"
        )
        if not path:
            return
        self._photo_path = path
        self._set_photo_preview(QPixmap(path))

    def _on_update(self):
        name = self.name_input.text().strip()
        if not name:
            self.name_input.setStyleSheet(
                self._input_style() + "QLineEdit { border-color: #EB6F6F; }"
            )
            return
        self.name_input.setStyleSheet(self._input_style())

        purpose  = self.purpose_input.text().strip()
        schedule = {day: section.get_times() for day, section in self._day_sections.items()}

        try:
            response = requests.put(
                f"http://127.0.0.1:5000/update_medi/{self._medi_id}",
                json={
                    "medi_name":  name,
                    "medi_type":  self._med_type,
                    "purpose":    purpose,
                    "photo_path": self._photo_path,
                    "schedule":   schedule,
                }
            )
            data = response.json()
            if data["success"]:
                msg = QMessageBox(self)
                msg.setWindowTitle("수정 완료")
                msg.setText(f"'{name}'이(가) 수정되었습니다!")
                msg.setIcon(QMessageBox.Information)
                msg.setStandardButtons(QMessageBox.NoButton)
                QTimer.singleShot(1200, msg.accept)
                msg.exec_()
                self.switch_to_main.emit()
            else:
                QMessageBox.warning(self, "오류", data.get("message", "수정 실패"))
        except Exception as e:
            QMessageBox.critical(self, "오류", f"서버 오류 ({type(e).__name__}): {e}")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor(config.COLOR_BG_CIRCLE))
        painter.setPen(Qt.NoPen)
        w = self.width()
        h = 65
        rect = QRectF(-w * 0.3, -h * 0.3, w * 1.6, h * 2.2)
        painter.drawEllipse(rect)
