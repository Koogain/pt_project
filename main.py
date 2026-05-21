import sys
sys.dont_write_bytecode = True
from PyQt5.QtWidgets import QApplication, QMainWindow, QStackedWidget
import threading

import screens.login
import screens.signUp
import screens.mainMenu
import screens.mediRegi
import screens.modify
import screens.setting

def run_server():
    from server.app import app
    app.run(host="0.0.0.0", port=5000, debug=False)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("알약PT")
        self.setFixedSize(600, 1050)
        self._member_num = 0
        self._name = ""

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.login_screen    = screens.login.LoginWidget(self)
        self.signup_screen   = screens.signUp.SignUpWidget(self)
        self.main_screen     = screens.mainMenu.MainMenuWidget(self)
        self.mediregi_screen = screens.mediRegi.MediRegiWidget(self)
        self.modify_screen   = screens.modify.ModifyWidget(self)
        self.setting_screen  = screens.setting.SettingWidget(self)

        self.stack.addWidget(self.login_screen)
        self.stack.addWidget(self.signup_screen)
        self.stack.addWidget(self.main_screen)
        self.stack.addWidget(self.mediregi_screen)
        self.stack.addWidget(self.modify_screen)
        self.stack.addWidget(self.setting_screen)

        self.login_screen.switch_to_signup.connect(
            lambda: self.stack.setCurrentWidget(self.signup_screen)
        )
        self.signup_screen.switch_to_login.connect(
            lambda: self.stack.setCurrentWidget(self.login_screen)
        )
        self.login_screen.switch_to_main.connect(self._on_login_success)

        # 메인 → 약 등록
        self.main_screen.switch_to_medi.connect(self._go_to_mediregi)

        # 약 등록 완료/취소 → 메인
        self.mediregi_screen.switch_to_main.connect(self._go_to_main)

        # 메인 → 약 수정
        self.main_screen.switch_to_modify.connect(self._go_to_modify)

        # 약 수정 완료/취소 → 메인
        self.modify_screen.switch_to_main.connect(self._go_to_main)

        # 메인 → 설정
        self.main_screen.switch_to_setting.connect(self._go_to_setting)

        # 설정 → 메인/달력/그래프
        self.setting_screen.switch_to_home.connect(self._go_to_main)
        self.setting_screen.switch_to_calendar.connect(
            lambda: self.stack.setCurrentWidget(self.main_screen)
        )
        self.setting_screen.switch_to_graph.connect(
            lambda: self.stack.setCurrentWidget(self.main_screen)
        )

        self.stack.setCurrentWidget(self.login_screen)

    def _on_login_success(self, name, member_num):
        self._member_num = member_num
        self._name = name
        self.main_screen.set_user(name, member_num)
        self.stack.setCurrentWidget(self.main_screen)

    def _go_to_mediregi(self):
        self.mediregi_screen.set_member_num(self._member_num)
        self.stack.setCurrentWidget(self.mediregi_screen)

    def _go_to_modify(self, med):
        self.modify_screen.set_med(med)
        self.stack.setCurrentWidget(self.modify_screen)

    def _go_to_main(self):
        self.main_screen.load_medications()
        self.stack.setCurrentWidget(self.main_screen)

    def _go_to_setting(self):
        self.setting_screen.set_user(self._name, self._member_num)
        self.stack.setCurrentWidget(self.setting_screen)

if __name__ == "__main__":
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
