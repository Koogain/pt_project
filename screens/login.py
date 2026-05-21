print("login.py 로그인 유아이 시작")

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QFrame, QSizePolicy
)
from PyQt5.QtGui import QFont, QFontDatabase, QPixmap, QIcon, QPalette, QColor, QPainter, QPainterPath
from PyQt5.QtCore import Qt, QSize, QRectF, QThread, pyqtSignal

import config

import requests

switch_to_main = pyqtSignal()

class LoginThread(QThread):
    result_signal = pyqtSignal(bool, str, int)

    def __init__(self, user_id, password):
        super().__init__()
        self.user_id = user_id
        self.password = password

    def run(self):
        try:
            response = requests.post(
                "http://127.0.0.1:5000/login",
                json={"username": self.user_id, "password": self.password}
            )
            data = response.json()
            print(f"서버 응답: {data}")
            self.result_signal.emit(data["success"], data.get("name", ""), data.get("memberNum", 0))

        except Exception as e:
            print(f"[ERROR] {type(e).__name__}: {e}")
            self.result_signal.emit(False, "", 0)

class LoginWidget(QWidget):
    switch_to_main = pyqtSignal(str, int)
    switch_to_signup = pyqtSignal()    

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        # 배경색 채우기
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(config.COLOR_BACKGROUND))
        self.setPalette(palette)
        self.setAutoFillBackground(True)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        
        # 헤더 영역 (반원 위에 아이콘 올리기)
        header_area = QWidget()
        header_area.setFixedHeight(300)
        header_area.setStyleSheet("background: transparent;")

        header_layout = QVBoxLayout(header_area)
        header_layout.setAlignment(Qt.AlignCenter)
        header_layout.addStretch()
        
        # 아이콘 프레임
        icon_frame = QFrame()
        icon_frame.setFixedSize(120, 120)
        icon_frame.setStyleSheet(
            f"""
            QFrame {{
                background-color: {config.COLOR_BG_ICON};
                border-radius: 20px;
            }}
            """
        )

        icon_layout = QVBoxLayout(icon_frame)
        icon_layout.setContentsMargins(10, 10, 10, 10)
        icon_layout.setAlignment(Qt.AlignCenter)

        icon_label = QLabel()
        pixmap = QPixmap("icons/알약.jpg")
        pixmap = pixmap.scaled(90, 90, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        icon_label.setPixmap(pixmap)
        icon_label.setStyleSheet("background: transparent;")
        icon_layout.addWidget(icon_label)

        header_layout.addWidget(icon_frame, 0, Qt.AlignCenter)

        # 상단 앱 이름 텍스트
        title = QLabel("알약PT")
        fid = QFontDatabase.addApplicationFont(config.FONTS["NanumSquareB"])
        family = QFontDatabase.applicationFontFamilies(fid)[0]
        title.setFont(QFont(family, 20))
        title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY}; background: transparent;")
        title.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(title, 0, Qt.AlignCenter)

        # 상단 응원 문구 텍스트
        subtitle = QLabel("건강한 하루를 함께 해요 !")
        subtitle.setFont(QFont(family, 11))
        subtitle.setStyleSheet(f"color: {config.COLOR_TEXT_BLACK}; background: transparent;")
        subtitle.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(subtitle, 0, Qt.AlignCenter)

        root.addWidget(header_area)
        root.addStretch()

        card = QFrame()
        card.setStyleSheet(
            f"""
            QFrame {{
                background-color: {config.COLOR_BG_ICON};
                border-radius: 20px;
            }}
            """
        )
        card.setFixedHeight(600)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(28, 28, 28, 28)
        card_layout.setAlignment(Qt.AlignTop)

        login_title = QLabel("로그인")
        fid = QFontDatabase.addApplicationFont(config.FONTS["NanumSquareB"])
        family = QFontDatabase.applicationFontFamilies(fid)[0]
        login_title.setFont(QFont(family, 18))
        login_title.setStyleSheet(f"color: {config.COLOR_TEXT_DARKNAVY};")
        card_layout.addWidget(login_title, 0, Qt.AlignLeft)

        # 로그인 입력창
        card_layout.addSpacing(16)

        # 아이디 입력창
        self.id_input = QLineEdit()
        self.id_input.setPlaceholderText("아이디를 입력하세요")
        self.id_input.setFixedHeight(58)
        self.id_input.setStyleSheet(
            f"""
            QLineEdit {{
                background-color: {config.COLOR_INPUT_BG};
                border: 1.5px solid {config.COLOR_INPUT_LINE};
                border-radius: 10px;
                padding: 0 14px;
                color: {config.COLOR_TEXT_BLACK};
            }}
            """
        )
        card_layout.addWidget(self.id_input)

        card_layout.addSpacing(10)

        # 비밀번호 입력창
        self.pw_input = QLineEdit()
        self.pw_input.setPlaceholderText("비밀번호를 입력하세요")
        self.pw_input.setFixedHeight(58)
        self.pw_input.setEchoMode(QLineEdit.Password)
        self.pw_input.setStyleSheet(
            f"""
            QLineEdit {{
                background-color: {config.COLOR_INPUT_BG};
                border: 1.5px solid {config.COLOR_INPUT_LINE};
                border-radius: 10px;
                padding: 0 14px;
                color: {config.COLOR_TEXT_BLACK};
            }}
            """
        )
        card_layout.addWidget(self.pw_input) 

        # 비밀번호 찾기 퀴 액션 텍스트
        forgot = QLabel("비밀번호를 잊으셨나요?")
        fid = QFontDatabase.addApplicationFont(config.FONTS["NanumSquare"])
        forgot.setFont(QFont(family, 10))
        forgot.setStyleSheet(f"color: {config.COLOR_TEXT_PASSWORD}; background: transparent;")
        card_layout.addWidget(forgot, 0, Qt.AlignCenter) 
        
        # 에러 메시지 (기본 숨김)
        self.error_label = QLabel("")
        self.error_label.setFont(QFont(family, 10))
        self.error_label.setStyleSheet(f"color: {config.COLOR_TEXT_ERROR};")
        self.error_label.setAlignment(Qt.AlignCenter)
        self.error_label.setFixedHeight(20)
        card_layout.addSpacing(10)
        card_layout.addWidget(self.error_label)

        card_layout.addSpacing(5)        

        # 로그인 버튼
        login_btn = QPushButton("로그인")
        login_btn.setFont(QFont(family, 14))
        login_btn.setFixedHeight(55)
        login_btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {config.COLOR_TEXT_SIGNUP2};
                color: #FFFFFF;
                border: none;
                border-radius: 12px;
            }}
            QPushButton:hover {{
                background-color: #3DA882;
            }}
            QPushButton:pressed {{
                background-color: #2E8A6A;
            }}
            """
        )
        login_btn.setCursor(Qt.PointingHandCursor)
        login_btn.clicked.connect(self._on_login)
        card_layout.addWidget(login_btn) 

        # 회원가입 텍스트
        signup_layout = QHBoxLayout()
        signup_layout.setAlignment(Qt.AlignCenter)
        signup_layout.setSpacing(4)

        signup_label = QLabel("아직 계정이 없으신가요?")
        signup_label.setFont(QFont(family, 10))
        signup_label.setStyleSheet(f"color: {config.COLOR_TEXT_PASSWORD};")

        signup_btn = QPushButton("회원가입")
        signup_btn.setFont(QFont(family, 10))
        signup_btn.setStyleSheet(
            f"""
            QPushButton {{
                color: {config.COLOR_TEXT_SIGNUP2};
                background: transparent;
                border: none;
                padding: 0;
            }}
            QPushButton:hover {{ text-decoration: underline; }}
            """
        )
        signup_btn.setFlat(True)
        signup_btn.setCursor(Qt.PointingHandCursor)
        signup_btn.clicked.connect(self._on_signup)

        signup_layout.addWidget(signup_label)
        signup_layout.addWidget(signup_btn)
        card_layout.addLayout(signup_layout)                             

        card_wrapper = QHBoxLayout()
        card_wrapper.setContentsMargins(30, 0, 30, 0)
        card_wrapper.addWidget(card)
        root.addLayout(card_wrapper)

        root.addStretch()       

    # 상단 반원 헤더      
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor(config.COLOR_BG_CIRCLE))
        painter.setPen(Qt.NoPen)

        w = self.width()
        h = 180 
        rect = QRectF(-w * 0.3, -h * 0.3, w * 1.6, h * 2.2)
        painter.drawEllipse(rect)

    def _on_login(self):
        user_id = self.id_input.text().strip()
        password = self.pw_input.text().strip()

        if not user_id or not password:
            self.error_label.setText("아이디와 비밀번호를 입력해주세요.")
            return

        self.thread = LoginThread(user_id, password)
        self.thread.result_signal.connect(self._on_login_result)
        self.thread.start()

    def _on_login_result(self, success, name, member_num):
        if success:
            self.error_label.setText("")
            print("[LOGIN] 로그인 성공!")
            self.switch_to_main.emit(name, member_num)
        else:
            self.error_label.setText("아이디 또는 비밀번호가 틀렸습니다.")
            
    def _on_signup(self):
        self.switch_to_signup.emit()