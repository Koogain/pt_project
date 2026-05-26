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
import screens.user
import screens.calendar
import screens.graph

def run_server():
    from server.app import app
    app.run(host="0.0.0.0", port=5000, debug=False)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("알약PT")
        self.setFixedSize(600, 1050)
        self._user_id = ""
        self._name = ""

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.login_screen    = screens.login.LoginWidget(self)
        self.signup_screen   = screens.signUp.SignUpWidget(self)
        self.main_screen     = screens.mainMenu.MainMenuWidget(self)
        self.mediregi_screen = screens.mediRegi.MediRegiWidget(self)
        self.modify_screen   = screens.modify.ModifyWidget(self)
        self.setting_screen  = screens.setting.SettingWidget(self)
        self.user_screen     = screens.user.UserWidget(self)
        self.calendar_screen = screens.calendar.CalendarWidget(self)
        self.graph_screen    = screens.graph.GraphWidget(self)

        self.stack.addWidget(self.login_screen)
        self.stack.addWidget(self.signup_screen)
        self.stack.addWidget(self.main_screen)
        self.stack.addWidget(self.mediregi_screen)
        self.stack.addWidget(self.modify_screen)
        self.stack.addWidget(self.setting_screen)
        self.stack.addWidget(self.user_screen)
        self.stack.addWidget(self.calendar_screen)
        self.stack.addWidget(self.graph_screen)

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

        # 메인 → 설정/달력/그래프
        self.main_screen.switch_to_setting.connect(self._go_to_setting)
        self.main_screen.switch_to_calendar.connect(self._go_to_calendar)
        self.main_screen.switch_to_graph.connect(self._go_to_graph)

        # 설정 → 메인/달력/그래프/회원정보수정
        self.setting_screen.switch_to_home.connect(self._go_to_main)
        self.setting_screen.switch_to_calendar.connect(self._go_to_calendar)
        self.setting_screen.switch_to_graph.connect(self._go_to_graph)
        self.setting_screen.switch_to_user.connect(self._go_to_user)

        # 달력 → 메인/그래프/설정
        self.calendar_screen.switch_to_home.connect(self._go_to_main)
        self.calendar_screen.switch_to_setting.connect(self._go_to_setting)
        self.calendar_screen.switch_to_graph.connect(self._go_to_graph)

        # 그래프 → 메인/달력/설정
        self.graph_screen.switch_to_home.connect(self._go_to_main)
        self.graph_screen.switch_to_calendar.connect(self._go_to_calendar)
        self.graph_screen.switch_to_setting.connect(self._go_to_setting)

        # 회원정보수정 → 설정
        self.user_screen.switch_to_setting.connect(self._go_to_setting_from_user)

        # 회원탈퇴 → 로그인
        self.user_screen.switch_to_login.connect(self._on_account_deleted)

        self.stack.setCurrentWidget(self.login_screen)

    def _on_login_success(self, name, user_id):
        self._user_id = user_id
        self._name = name
        self.main_screen.set_user(name, user_id)
        self.stack.setCurrentWidget(self.main_screen)

    def _go_to_mediregi(self):
        self.mediregi_screen.set_user_id(self._user_id)
        self.stack.setCurrentWidget(self.mediregi_screen)

    def _go_to_modify(self, med):
        self.modify_screen.set_med(med)
        self.stack.setCurrentWidget(self.modify_screen)

    def _go_to_main(self):
        self.main_screen.load_medications()
        self.stack.setCurrentWidget(self.main_screen)

    def _go_to_setting(self):
        self.setting_screen.set_user(self._name, self._user_id)
        self.stack.setCurrentWidget(self.setting_screen)

    def _go_to_calendar(self):
        self.calendar_screen.set_user_id(self._user_id)
        self.stack.setCurrentWidget(self.calendar_screen)

    def _go_to_graph(self):
        self.graph_screen.set_user_id(self._user_id)
        self.stack.setCurrentWidget(self.graph_screen)

    def _go_to_user(self):
        self.user_screen.set_user_id(self._user_id)
        self.stack.setCurrentWidget(self.user_screen)

    def _go_to_setting_from_user(self, updated_name):
        if updated_name:
            self._name = updated_name
        self.setting_screen.set_user(self._name, self._user_id)
        self.stack.setCurrentWidget(self.setting_screen)

    def _on_account_deleted(self):
        self._user_id = ""
        self._name = ""
        self.stack.setCurrentWidget(self.login_screen)

if __name__ == "__main__":
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
