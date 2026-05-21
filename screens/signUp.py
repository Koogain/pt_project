from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QFrame, QScrollArea,
    QComboBox, QMessageBox
)
from PyQt5.QtGui import QFont, QFontDatabase, QPalette, QColor, QPainter
from PyQt5.QtCore import Qt, QRectF, pyqtSignal

import requests

import config

class SignUpWidget(QWidget):
    switch_to_login = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _get_family(self, key):
        fid = QFontDatabase.addApplicationFont(config.FONTS[key])
        return QFontDatabase.applicationFontFamilies(fid)[0]

    def _init_ui(self):
        # 배경색
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(config.COLOR_BACKGROUND))
        self.setPalette(palette)
        self.setAutoFillBackground(True)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # 헤더 (반원 + 타이틀)
        header_area = QWidget()
        header_area.setFixedHeight(160)
        header_area.setStyleSheet("background: transparent;")

        header_layout = QVBoxLayout(header_area)
        header_layout.setAlignment(Qt.AlignCenter)

        family_b = self._get_family("NanumSquareB")

        title = QLabel("회원가입")
        title.setFont(QFont(family_b, 22))
        title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY}; background: transparent;")
        title.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(title)

        root.addWidget(header_area)

        # 스크롤 영역
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        scroll_content = QWidget()
        scroll_content.setStyleSheet("background: transparent;")
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(30, 10, 30, 20)
        scroll_layout.setSpacing(0)

        # 카드
        card = QFrame()
        card.setStyleSheet(
            f"""
            QFrame {{
                background-color: {config.COLOR_BG_ICON};
                border-radius: 20px;
            }}
            """
        )

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(28, 28, 28, 28)
        card_layout.setSpacing(8)

        family = self._get_family("NanumSquareB")
        family_r = self._get_family("NanumSquare")

        # ── 아이디 ──────────────────────────────────────
        id_row = QHBoxLayout()
        id_title = QLabel("아이디")
        id_title.setFont(QFont(family, 14))
        id_title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")

        self.id_error = QLabel("사용할 수 없는 아이디입니다")
        self.id_error.setFont(QFont(family_r, 10))
        self.id_error.setStyleSheet(f"color: {config.COLOR_TEXT_ERROR};")
        self.id_error.setVisible(False)

        id_row.addWidget(id_title)
        id_row.addWidget(self.id_error)
        id_row.addStretch()
        card_layout.addLayout(id_row)

        id_input_row = QHBoxLayout()
        id_input_row.setSpacing(8)

        self.id_input = QLineEdit()
        self.id_input.setPlaceholderText("아이디 입력(6~20자)")
        self.id_input.setFixedHeight(52)
        self.id_input.setStyleSheet(self._input_style())
        id_input_row.addWidget(self.id_input)

        check_btn = QPushButton("중복확인")
        check_btn.setFixedSize(90, 52)
        check_btn.setFont(QFont(family, 10))
        check_btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {config.COLOR_TEXT_SIGNUP2};
                color: white;
                border: none;
                border-radius: 10px;
            }}
            QPushButton:hover {{ background-color: #3DA882; }}
            """
        )
        check_btn.setCursor(Qt.PointingHandCursor)
        check_btn.clicked.connect(self._on_check_id)
        id_input_row.addWidget(check_btn)
        card_layout.addLayout(id_input_row)

        card_layout.addSpacing(12)

        # ── 비밀번호 ──────────────────────────────────────
        pw_row = QHBoxLayout()
        pw_title = QLabel("비밀번호")
        pw_title.setFont(QFont(family, 14))
        pw_title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")

        self.pw_error = QLabel("20자 이내의 비밀번호를 입력해주세요")
        self.pw_error.setFont(QFont(family_r, 10))
        self.pw_error.setStyleSheet(f"color: {config.COLOR_TEXT_ERROR};")
        self.pw_error.setVisible(False)

        pw_row.addWidget(pw_title)
        pw_row.addWidget(self.pw_error)
        pw_row.addStretch()
        card_layout.addLayout(pw_row)

        self.pw_input = QLineEdit()
        self.pw_input.setPlaceholderText("비밀번호 입력(문자, 숫자, 특수문자 포함 8~20자)")
        self.pw_input.setFixedHeight(52)
        self.pw_input.setEchoMode(QLineEdit.Password)
        self.pw_input.setStyleSheet(self._input_style())
        self.pw_input.textChanged.connect(self._on_pw_changed)
        card_layout.addWidget(self.pw_input)

        card_layout.addSpacing(12)

        # ── 비밀번호 확인 ──────────────────────────────────────
        pwc_row = QHBoxLayout()
        pwc_title = QLabel("비밀번호 확인")
        pwc_title.setFont(QFont(family, 14))
        pwc_title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")

        self.pwc_error = QLabel("비밀번호가 일치하지 않습니다")
        self.pwc_error.setFont(QFont(family_r, 10))
        self.pwc_error.setStyleSheet(f"color: {config.COLOR_TEXT_ERROR};")
        self.pwc_error.setVisible(False)

        pwc_row.addWidget(pwc_title)
        pwc_row.addWidget(self.pwc_error)
        pwc_row.addStretch()
        card_layout.addLayout(pwc_row)

        self.pwc_input = QLineEdit()
        self.pwc_input.setPlaceholderText("비밀번호 재입력")
        self.pwc_input.setFixedHeight(52)
        self.pwc_input.setEchoMode(QLineEdit.Password)
        self.pwc_input.setStyleSheet(self._input_style())
        self.pwc_input.textChanged.connect(self._on_pwc_changed)
        card_layout.addWidget(self.pwc_input)

        card_layout.addSpacing(12)

        # ── 이름 ──────────────────────────────────────
        name_row = QHBoxLayout()
        name_title = QLabel("이름")
        name_title.setFont(QFont(family, 14))
        name_title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")
        self.name_error = QLabel("")
        self.name_error.setFont(QFont(family_r, 10))
        self.name_error.setVisible(False)
        name_row.addWidget(name_title)
        name_row.addWidget(self.name_error)
        name_row.addStretch()
        card_layout.addLayout(name_row)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("이름을 입력해주세요")
        self.name_input.setFixedHeight(52)
        self.name_input.setStyleSheet(self._input_style())
        card_layout.addWidget(self.name_input)

        card_layout.addSpacing(12)

        # ── 전화번호 ──────────────────────────────────────
        phone_row = QHBoxLayout()
        phone_title = QLabel("전화번호")
        phone_title.setFont(QFont(family, 14))
        phone_title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")
        self.phone_error = QLabel("")
        self.phone_error.setFont(QFont(family_r, 10))
        self.phone_error.setVisible(False)
        phone_row.addWidget(phone_title)
        phone_row.addWidget(self.phone_error)
        phone_row.addStretch()
        card_layout.addLayout(phone_row)

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("휴대폰 번호 입력('-'제외 11자리 입력)")
        self.phone_input.setFixedHeight(52)
        self.phone_input.setStyleSheet(self._input_style())
        card_layout.addWidget(self.phone_input)

        card_layout.addSpacing(12)

        # ── 이메일 ──────────────────────────────────────
        email_title_row = QHBoxLayout()
        email_title = QLabel("이메일 주소")
        email_title.setFont(QFont(family, 14))
        email_title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")
        self.email_error = QLabel("")
        self.email_error.setFont(QFont(family_r, 10))
        self.email_error.setVisible(False)
        email_title_row.addWidget(email_title)
        email_title_row.addWidget(self.email_error)
        email_title_row.addStretch()
        card_layout.addLayout(email_title_row)

        email_row = QHBoxLayout()
        email_row.setSpacing(6)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("이메일 주소")
        self.email_input.setFixedHeight(52)
        self.email_input.setStyleSheet(self._input_style())
        email_row.addWidget(self.email_input)

        at_label = QLabel("@")
        at_label.setFont(QFont(family, 12))
        at_label.setStyleSheet("color: #333; background: transparent;")
        email_row.addWidget(at_label)

        self.email_domain = QComboBox()
        self.email_domain.addItems(["gmail.com", "naver.com", "kakao.com", "daum.net", "직접입력"])
        self.email_domain.setFixedHeight(52)
        self.email_domain.setStyleSheet(self._combo_style())
        email_row.addWidget(self.email_domain)

        card_layout.addLayout(email_row)

        card_layout.addSpacing(12)

        # ── 생년월일 ──────────────────────────────────────
        birth_title_row = QHBoxLayout()
        birth_title = QLabel("생년월일")
        birth_title.setFont(QFont(family, 14))
        birth_title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")
        self.birth_error = QLabel("")
        self.birth_error.setFont(QFont(family_r, 10))
        self.birth_error.setVisible(False)
        birth_title_row.addWidget(birth_title)
        birth_title_row.addWidget(self.birth_error)
        birth_title_row.addStretch()
        card_layout.addLayout(birth_title_row)

        birth_row = QHBoxLayout()
        birth_row.setSpacing(6)

        self.birth_year = QComboBox()
        self.birth_year.addItem("년도")
        self.birth_year.addItems([str(y) for y in range(1950, 2020)])
        self.birth_year.setFixedHeight(52)
        self.birth_year.setStyleSheet(self._combo_style())
        birth_row.addWidget(self.birth_year)

        self.birth_month = QComboBox()
        self.birth_month.addItem("월")
        self.birth_month.addItems([str(m) for m in range(1, 13)])
        self.birth_month.setFixedHeight(52)
        self.birth_month.setStyleSheet(self._combo_style())
        birth_row.addWidget(self.birth_month)

        self.birth_day = QComboBox()
        self.birth_day.addItem("일")
        self.birth_day.addItems([str(d) for d in range(1, 32)])
        self.birth_day.setFixedHeight(52)
        self.birth_day.setStyleSheet(self._combo_style())
        birth_row.addWidget(self.birth_day)

        card_layout.addLayout(birth_row)

        scroll_layout.addWidget(card)
        scroll.setWidget(scroll_content)
        root.addWidget(scroll)

        # ── 하단 버튼 ──────────────────────────────────────
        btn_area = QWidget()
        btn_area.setFixedHeight(80)
        btn_area.setStyleSheet(f"background-color: {config.COLOR_BACKGROUND};")

        btn_layout = QHBoxLayout(btn_area)
        btn_layout.setContentsMargins(30, 10, 30, 10)
        btn_layout.setSpacing(10)

        signup_btn = QPushButton("가입하기")
        signup_btn.setFont(QFont(family, 14))
        signup_btn.setFixedHeight(55)
        signup_btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {config.COLOR_TEXT_SIGNUP2};
                color: white;
                border: none;
                border-radius: 12px;
            }}
            QPushButton:hover {{ background-color: #3DA882; }}
            QPushButton:pressed {{ background-color: #2E8A6A; }}
            """
        )
        signup_btn.setCursor(Qt.PointingHandCursor)
        signup_btn.clicked.connect(self._on_signup)
        btn_layout.addWidget(signup_btn)

        cancel_btn = QPushButton("가입취소")
        cancel_btn.setFont(QFont(family, 14))
        cancel_btn.setFixedHeight(55)
        cancel_btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {config.COLOR_CARD_CANCEL};
                color: {config.COLOR_TEXT_DARKNAVY};
                border: none;
                border-radius: 12px;
            }}
            QPushButton:hover {{ background-color: #E0D040; }}
            """
        )
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.clicked.connect(self._on_cancel)
        btn_layout.addWidget(cancel_btn)

        root.addWidget(btn_area)

    def _input_style(self):
        return f"""
            QLineEdit {{
                background-color: {config.COLOR_INPUT_BG};
                border: 1.5px solid {config.COLOR_INPUT_LINE};
                border-radius: 10px;
                padding: 0 14px;
                color: {config.COLOR_TEXT_BLACK};
            }}
            QLineEdit:focus {{
                border: 1.5px solid {config.COLOR_NAVI};
            }}
        """

    def _combo_style(self):
        return f"""
            QComboBox {{
                background-color: {config.COLOR_INPUT_BG};
                border: 1.5px solid {config.COLOR_INPUT_LINE};
                border-radius: 10px;
                padding: 0 10px;
                color: {config.COLOR_TEXT_BLACK};
            }}
        """

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor(config.COLOR_BG_CIRCLE))
        painter.setPen(Qt.NoPen)

        w = self.width()
        h = 160
        rect = QRectF(-w * 0.3, -h * 0.3, w * 1.6, h * 2.2)
        painter.drawEllipse(rect)

    def _on_check_id(self):
            username = self.id_input.text().strip()

            # 글자수 검증
            if not username:
                self.id_error.setStyleSheet(f"color: {config.COLOR_TEXT_ERROR};")
                self.id_error.setText("아이디를 입력해주세요.")
                self.id_error.setVisible(True)
                return

            if len(username) < 6 or len(username) > 20:
                self.id_error.setStyleSheet(f"color: {config.COLOR_TEXT_ERROR};")
                self.id_error.setText("아이디는 6~20자로 입력해주세요.")
                self.id_error.setVisible(True)
                return

            try:
                response = requests.post(
                    "http://127.0.0.1:5000/check_id",
                    json={"username": username}
                )
                data = response.json()

                if data["available"]:
                    self.id_error.setStyleSheet(f"color: {config.COLOR_TEXT_SIGNUP2};")
                    self.id_error.setText("사용 가능한 아이디입니다.")
                    self.id_error.setVisible(True)
                else:
                    self.id_error.setStyleSheet(f"color: {config.COLOR_TEXT_ERROR};")
                    self.id_error.setText("이미 사용중인 아이디입니다.")
                    self.id_error.setVisible(True)

            except Exception as e:
                print(f"[ERROR] {e}")

    # 비밀번호 
    def _on_pw_changed(self, text):
        import re
        if not text:
            self.pw_error.setVisible(False)
            return

        has_letter = bool(re.search(r'[a-zA-Z가-힣]', text))
        has_digit = bool(re.search(r'\d', text))
        has_special = bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', text))
        valid_length = 8 <= len(text) <= 20

        if not valid_length:
            self.pw_error.setStyleSheet(f"color: {config.COLOR_GRAPG_RED};")
            self.pw_error.setText("8~20자로 입력해주세요.")
            self.pw_error.setVisible(True)
        elif not has_letter:
            self.pw_error.setStyleSheet(f"color: {config.COLOR_GRAPG_RED};")
            self.pw_error.setText("문자를 포함해주세요.")
            self.pw_error.setVisible(True)
        elif not has_digit:
            self.pw_error.setStyleSheet(f"color: {config.COLOR_GRAPG_RED};")
            self.pw_error.setText("숫자를 포함해주세요.")
            self.pw_error.setVisible(True)
        elif not has_special:
            self.pw_error.setStyleSheet(f"color: {config.COLOR_GRAPG_RED};")
            self.pw_error.setText("특수문자를 포함해주세요.")
            self.pw_error.setVisible(True)
        else:
            self.pw_error.setStyleSheet(f"color: {config.COLOR_TEXT_SIGNUP2};")
            self.pw_error.setText("사용 가능한 비밀번호입니다.")
            self.pw_error.setVisible(True)

    # 비밀번호 확인
    def _on_pwc_changed(self, text):
        if not text:
            self.pwc_error.setVisible(False)
            return

        if text == self.pw_input.text():
            self.pwc_error.setStyleSheet(f"color: {config.COLOR_TEXT_SIGNUP2};")
            self.pwc_error.setText("비밀번호가 확인되었습니다.")
            self.pwc_error.setVisible(True)
        else:
            self.pwc_error.setStyleSheet(f"color: {config.COLOR_TEXT_ERROR};")
            self.pwc_error.setText("비밀번호가 일치하지 않습니다.")
            self.pwc_error.setVisible(True)

    # 가입하기
    def _on_signup(self):
        username = self.id_input.text().strip()
        password = self.pw_input.text().strip()
        password_confirm = self.pwc_input.text().strip()
        name = self.name_input.text().strip()
        phone = self.phone_input.text().strip()
        email_local = self.email_input.text().strip()
        email_domain = self.email_domain.currentText()
        birth_year = self.birth_year.currentText()
        birth_month = self.birth_month.currentText()
        birth_day = self.birth_day.currentText()

        is_valid = True

        # 아이디 확인
        if not username:
            self.id_error.setStyleSheet(f"color: {config.COLOR_TEXT_ERROR};")
            self.id_error.setText("아이디를 입력해주세요.")
            self.id_error.setVisible(True)
            is_valid = False

        # 비밀번호 확인
        if not password:
            self.pw_error.setStyleSheet(f"color: {config.COLOR_TEXT_ERROR};")
            self.pw_error.setText("비밀번호를 입력해주세요.")
            self.pw_error.setVisible(True)
            is_valid = False

        # 비밀번호 확인란
        if not password_confirm:
            self.pwc_error.setStyleSheet(f"color: {config.COLOR_TEXT_ERROR};")
            self.pwc_error.setText("비밀번호 확인을 입력해주세요.")
            self.pwc_error.setVisible(True)
            is_valid = False
        elif password != password_confirm:
            self.pwc_error.setStyleSheet(f"color: {config.COLOR_TEXT_ERROR};")
            self.pwc_error.setText("비밀번호가 일치하지 않습니다.")
            self.pwc_error.setVisible(True)
            is_valid = False

        # 이름 확인
        if not name:
            self.name_error.setStyleSheet(f"color: {config.COLOR_TEXT_ERROR};")
            self.name_error.setText("이름을 입력해주세요.")
            self.name_error.setVisible(True)
            is_valid = False

        # 전화번호 확인
        if not phone:
            self.phone_error.setStyleSheet(f"color: {config.COLOR_TEXT_ERROR};")
            self.phone_error.setText("전화번호를 입력해주세요.")
            self.phone_error.setVisible(True)
            is_valid = False

        # 이메일 확인
        if not email_local:
            self.email_error.setStyleSheet(f"color: {config.COLOR_TEXT_ERROR};")
            self.email_error.setText("이메일을 입력해주세요.")
            self.email_error.setVisible(True)
            is_valid = False

        # 생년월일 확인
        if birth_year == "년도" or birth_month == "월" or birth_day == "일":
            self.birth_error.setStyleSheet(f"color: {config.COLOR_TEXT_ERROR};")
            self.birth_error.setText("생년월일을 선택해주세요.")
            self.birth_error.setVisible(True)
            is_valid = False

        if not is_valid:
            return

        # 모든 입력 완료 시 서버에 전송
        email = f"{email_local}@{email_domain}"
        birth = f"{birth_year}-{birth_month.zfill(2)}-{birth_day.zfill(2)}"
        phone_formatted = f"{phone[:3]}-{phone[3:7]}-{phone[7:]}"

        try:
            response = requests.post(
                "http://127.0.0.1:5000/signup",
                json={
                    "username": username,
                    "password": password,
                    "name": name,
                    "phone": phone_formatted,
                    "email": email,
                    "birth": birth
                }
            )
            data = response.json()

            if data["success"]:
                # 팝업 띄우기
                msg = QMessageBox()
                msg.setWindowTitle("회원가입 완료")
                msg.setText("회원가입이 완료되었습니다!\n로그인 화면으로 이동합니다.")
                msg.setIcon(QMessageBox.Information)
                msg.exec_()
                self.switch_to_login.emit()  # 팝업 닫으면 로그인 화면으로
            else:
                print(f"[SIGNUP ERROR] {data['message']}")

        except Exception as e:
            print(f"[ERROR] {e}")

    def _on_cancel(self):
        self.switch_to_login.emit()