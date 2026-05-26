from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QFrame, QScrollArea, QMessageBox, QInputDialog
)
from PyQt5.QtGui import QFont, QFontDatabase, QPalette, QColor, QPainter, QPixmap, QIcon
from PyQt5.QtCore import Qt, pyqtSignal, QRectF, QSize, QTimer
import requests
import config


class UserWidget(QWidget):
    switch_to_setting = pyqtSignal(str)   # 저장/취소 후 갱신된 이름 전달
    switch_to_login   = pyqtSignal()      # 탈퇴 후 로그인 화면으로

    def __init__(self, parent=None):
        super().__init__(parent)
        self._user_id = ""
        self._init_ui()

    def _get_family(self, key):
        fid = QFontDatabase.addApplicationFont(config.FONTS[key])
        return QFontDatabase.applicationFontFamilies(fid)[0]

    def _input_style(self, error=False):
        border = "#EB6F6F" if error else config.COLOR_INPUT_LINE
        return f"""
            QLineEdit {{
                background-color: {config.COLOR_INPUT_BG};
                border: 1.5px solid {border};
                border-radius: 10px;
                padding: 0 14px;
                color: {config.COLOR_TEXT_BLACK};
                font-size: 16px;
            }}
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
        header.setFixedHeight(80)
        header.setStyleSheet("background: transparent;")
        hl = QHBoxLayout(header)
        hl.setContentsMargins(12, 0, 20, 10)
        hl.setAlignment(Qt.AlignBottom)

        back_btn = QPushButton("←")
        back_btn.setFont(QFont(self._get_family("NanumSquareB"), 16))
        back_btn.setFixedSize(40, 40)
        back_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent; border: none;
                color: {config.COLOR_TEXT_DARKNAVY};
            }}
        """)
        back_btn.setCursor(Qt.PointingHandCursor)
        back_btn.clicked.connect(self._on_cancel)

        title = QLabel("회원 정보 수정")
        title.setFont(QFont(self.family_b, 20))
        title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY}; background: transparent;")

        hl.addWidget(back_btn)
        hl.addSpacing(4)
        hl.addWidget(title)
        hl.addStretch()
        root.addWidget(header)

        # ── 반원 아래 여백 (스크롤바가 반원에 겹치지 않도록) ──────────────
        spacer = QWidget()
        spacer.setFixedHeight(45)
        spacer.setStyleSheet("background: transparent;")
        root.addWidget(spacer)

        # ── 스크롤 영역 ──────────────────────────────────────
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        content = QWidget()
        content.setStyleSheet("background: transparent;")
        cl = QVBoxLayout(content)
        cl.setContentsMargins(20, 10, 20, 20)
        cl.setSpacing(20)

        # ── 기본 정보 카드 ──────────────────────────────────────
        basic_card = QFrame()
        basic_card.setStyleSheet(
            f"QFrame {{ background-color: {config.COLOR_BG_ICON}; border-radius: 16px; }}")
        bl = QVBoxLayout(basic_card)
        bl.setContentsMargins(22, 22, 22, 22)
        bl.setSpacing(12)

        sec1 = QLabel("기본 정보")
        sec1.setFont(QFont(self.family_b, 21))
        sec1.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")
        bl.addWidget(sec1)
        bl.addSpacing(4)

        # 아이디 (읽기 전용)
        bl.addWidget(self._make_label("아이디"))
        self.id_input = QLineEdit()
        self.id_input.setFixedHeight(58)
        self.id_input.setReadOnly(True)
        self.id_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {config.COLOR_BG_CIRCLE};
                border: 1.5px solid {config.COLOR_INPUT_LINE};
                border-radius: 10px;
                padding: 0 14px;
                color: {config.COLOR_TEXT_GRAY};
                font-size: 16px;
            }}
        """)
        bl.addWidget(self.id_input)

        # 이름
        bl.addWidget(self._make_label("이름 *"))
        self.name_input = QLineEdit()
        self.name_input.setFixedHeight(58)
        self.name_input.setStyleSheet(self._input_style())
        bl.addWidget(self.name_input)

        # 전화번호
        bl.addWidget(self._make_label("전화번호"))
        self.phone_input = QLineEdit()
        self.phone_input.setFixedHeight(58)
        self.phone_input.setPlaceholderText("010-0000-0000")
        self.phone_input.setStyleSheet(self._input_style())
        bl.addWidget(self.phone_input)

        # 이메일
        bl.addWidget(self._make_label("이메일"))
        self.email_input = QLineEdit()
        self.email_input.setFixedHeight(58)
        self.email_input.setPlaceholderText("example@email.com")
        self.email_input.setStyleSheet(self._input_style())
        bl.addWidget(self.email_input)

        # 생년월일
        bl.addWidget(self._make_label("생년월일"))
        self.birth_input = QLineEdit()
        self.birth_input.setFixedHeight(58)
        self.birth_input.setPlaceholderText("YYYY-MM-DD")
        self.birth_input.setStyleSheet(self._input_style())
        bl.addWidget(self.birth_input)

        cl.addWidget(basic_card)

        # ── 비밀번호 변경 카드 ──────────────────────────────────────
        pw_card = QFrame()
        pw_card.setStyleSheet(
            f"QFrame {{ background-color: {config.COLOR_BG_ICON}; border-radius: 16px; }}")
        pl = QVBoxLayout(pw_card)
        pl.setContentsMargins(22, 22, 22, 22)
        pl.setSpacing(12)

        sec2 = QLabel("비밀번호 변경")
        sec2.setFont(QFont(self.family_b, 21))
        sec2.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")
        pl.addWidget(sec2)

        hint = QLabel("변경하지 않으려면 비워두세요.")
        hint.setFont(QFont(self.family_r, 11))
        hint.setStyleSheet(f"color: {config.COLOR_TEXT_GRAY};")
        pl.addWidget(hint)

        pl.addWidget(self._make_label("현재 비밀번호"))
        self.cur_pw_input = QLineEdit()
        self.cur_pw_input.setFixedHeight(58)
        self.cur_pw_input.setEchoMode(QLineEdit.Password)
        self.cur_pw_input.setStyleSheet(self._input_style())
        pl.addWidget(self.cur_pw_input)

        pl.addWidget(self._make_label("새 비밀번호"))
        self.new_pw_input = QLineEdit()
        self.new_pw_input.setFixedHeight(58)
        self.new_pw_input.setEchoMode(QLineEdit.Password)
        self.new_pw_input.setStyleSheet(self._input_style())
        pl.addWidget(self.new_pw_input)

        pl.addWidget(self._make_label("새 비밀번호 확인"))
        self.confirm_pw_input = QLineEdit()
        self.confirm_pw_input.setFixedHeight(58)
        self.confirm_pw_input.setEchoMode(QLineEdit.Password)
        self.confirm_pw_input.setStyleSheet(self._input_style())
        pl.addWidget(self.confirm_pw_input)

        self.pw_error_label = QLabel("")
        self.pw_error_label.setFont(QFont(self.family_r, 11))
        self.pw_error_label.setStyleSheet(f"color: {config.COLOR_TEXT_ERROR};")
        pl.addWidget(self.pw_error_label)

        cl.addWidget(pw_card)

        # ── 회원 탈퇴 카드 ──────────────────────────────────────
        leave_card = QFrame()
        leave_card.setStyleSheet(
            f"QFrame {{ background-color: {config.COLOR_BG_ICON}; border-radius: 16px; }}")
        ll = QVBoxLayout(leave_card)
        ll.setContentsMargins(22, 22, 22, 22)
        ll.setSpacing(12)

        sec3 = QLabel("회원 탈퇴")
        sec3.setFont(QFont(self.family_b, 21))
        sec3.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")
        ll.addWidget(sec3)

        leave_hint = QLabel("탈퇴 시 모든 약 정보와 복약 기록이 삭제되며 복구할 수 없습니다.")
        leave_hint.setFont(QFont(self.family_r, 11))
        leave_hint.setWordWrap(True)
        leave_hint.setStyleSheet(f"color: {config.COLOR_TEXT_GRAY};")
        ll.addWidget(leave_hint)

        leave_btn = QPushButton("회원 탈퇴하기")
        leave_btn.setFont(QFont(self.family_b, 13))
        leave_btn.setFixedHeight(52)
        leave_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.COLOR_TEXT_ERROR};
                color: white; border: none; border-radius: 12px;
            }}
            QPushButton:hover {{ background-color: #D85555; }}
        """)
        leave_btn.setCursor(Qt.PointingHandCursor)
        leave_btn.clicked.connect(self._on_delete_account)
        ll.addWidget(leave_btn)

        cl.addWidget(leave_card)
        cl.addStretch()

        scroll.setWidget(content)
        root.addWidget(scroll)

        # ── 하단 버튼 ──────────────────────────────────────
        btn_area = QWidget()
        btn_area.setFixedHeight(68)
        btn_area.setStyleSheet(f"background-color: {config.COLOR_BACKGROUND};")
        btn_hl = QHBoxLayout(btn_area)
        btn_hl.setContentsMargins(20, 10, 20, 10)
        btn_hl.setSpacing(10)

        save_btn = QPushButton("저장하기")
        save_btn.setFont(QFont(self.family_b, 13))
        save_btn.setFixedHeight(48)
        save_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.COLOR_CARD_REGISTER};
                color: white; border: none; border-radius: 12px;
            }}
            QPushButton:hover {{ background-color: #3DA882; }}
        """)
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self._on_save)

        cancel_btn = QPushButton("취소")
        cancel_btn.setFont(QFont(self.family_b, 13))
        cancel_btn.setFixedHeight(48)
        cancel_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.COLOR_CARD_CANCEL};
                color: {config.COLOR_TEXT_DARKNAVY};
                border: none; border-radius: 12px;
            }}
            QPushButton:hover {{ background-color: #E0D040; }}
        """)
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.clicked.connect(self._on_cancel)

        btn_hl.addWidget(save_btn)
        btn_hl.addWidget(cancel_btn)
        root.addWidget(btn_area)

    def _make_label(self, text):
        lbl = QLabel(text)
        lbl.setFont(QFont(self.family_b, 13))
        lbl.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY}; background: transparent;")
        return lbl

    # ── 데이터 로드 ──────────────────────────────────────
    def set_user_id(self, user_id):
        self._user_id = user_id
        self._load_user()

    def _load_user(self):
        try:
            resp = requests.get(f"http://127.0.0.1:5000/get_user_detail/{self._user_id}")
            data = resp.json()
            if data.get("success"):
                self.id_input.setText(data.get("userID", ""))
                self.name_input.setText(data.get("name", ""))
                self.phone_input.setText(data.get("phone", ""))
                self.email_input.setText(data.get("email", ""))
                self.birth_input.setText(data.get("birth", ""))
        except Exception as e:
            print(f"[ERROR] 사용자 정보 로드 실패: {e}")

    # ── 저장 ──────────────────────────────────────
    def _on_save(self):
        name = self.name_input.text().strip()
        if not name:
            self.name_input.setStyleSheet(self._input_style(error=True))
            return
        self.name_input.setStyleSheet(self._input_style())

        new_pw  = self.new_pw_input.text().strip()
        cur_pw  = self.cur_pw_input.text().strip()
        conf_pw = self.confirm_pw_input.text().strip()

        if new_pw:
            if not cur_pw:
                self.pw_error_label.setText("현재 비밀번호를 입력해주세요.")
                return
            if new_pw != conf_pw:
                self.pw_error_label.setText("새 비밀번호가 일치하지 않습니다.")
                return
        self.pw_error_label.setText("")

        try:
            resp = requests.put(
                f"http://127.0.0.1:5000/update_user/{self._user_id}",
                json={
                    "name":             name,
                    "phone":            self.phone_input.text().strip(),
                    "email":            self.email_input.text().strip(),
                    "birth":            self.birth_input.text().strip(),
                    "current_password": cur_pw,
                    "new_password":     new_pw,
                }
            )
            data = resp.json()
            if data.get("success"):
                msg = QMessageBox(self)
                msg.setWindowTitle("저장 완료")
                msg.setText("회원 정보가 수정되었습니다!")
                msg.setIcon(QMessageBox.Information)
                msg.setStandardButtons(QMessageBox.NoButton)
                QTimer.singleShot(1200, msg.accept)
                msg.exec_()
                self._clear_pw_fields()
                self.switch_to_setting.emit(data.get("name", name))
            else:
                self.pw_error_label.setText(data.get("message", "저장 실패"))
        except Exception as e:
            QMessageBox.critical(self, "오류", f"서버 오류: {e}")

    def _on_cancel(self):
        self._clear_pw_fields()
        self.switch_to_setting.emit("")

    def _clear_pw_fields(self):
        self.cur_pw_input.clear()
        self.new_pw_input.clear()
        self.confirm_pw_input.clear()
        self.pw_error_label.setText("")

    # ── 회원 탈퇴 ──────────────────────────────────────
    def _on_delete_account(self):
        reply = QMessageBox.question(
            self, "회원 탈퇴",
            "정말 탈퇴하시겠습니까?\n모든 약 정보와 복약 기록이 삭제되며 복구할 수 없습니다.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        pw, ok = QInputDialog.getText(
            self, "비밀번호 확인", "탈퇴하려면 비밀번호를 입력하세요:",
            QLineEdit.Password
        )
        if not ok:
            return
        if not pw.strip():
            QMessageBox.warning(self, "오류", "비밀번호를 입력해주세요.")
            return

        try:
            resp = requests.delete(
                f"http://127.0.0.1:5000/delete_user/{self._user_id}",
                json={"current_password": pw.strip()}
            )
            data = resp.json()
            if data.get("success"):
                msg = QMessageBox(self)
                msg.setWindowTitle("탈퇴 완료")
                msg.setText("회원 탈퇴가 완료되었습니다.")
                msg.setIcon(QMessageBox.Information)
                msg.setStandardButtons(QMessageBox.NoButton)
                QTimer.singleShot(1400, msg.accept)
                msg.exec_()
                self._clear_pw_fields()
                self.switch_to_login.emit()
            else:
                QMessageBox.warning(self, "탈퇴 실패", data.get("message", "탈퇴에 실패했습니다."))
        except Exception as e:
            QMessageBox.critical(self, "오류", f"서버 오류: {e}")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor(config.COLOR_BG_CIRCLE))
        painter.setPen(Qt.NoPen)
        w = self.width()
        h = 60
        rect = QRectF(-w * 0.3, -h * 0.3, w * 1.6, h * 2.2)
        painter.drawEllipse(rect)
