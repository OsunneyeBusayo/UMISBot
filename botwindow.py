import os

from PyQt5.QtCore import Qt,QObject,pyqtSignal,QThread
from PyQt5.QtWidgets import (QWidget, QVBoxLayout,QHBoxLayout,QPushButton,
                             QLabel,QComboBox,QDialog,QLineEdit,QCheckBox)
from PyQt5.QtSql import QSqlQuery
from crawler import InitCrawler

class BotWindow(QWidget):
    def __init__(self, stacked_widget,db_handler):

        super().__init__()
        self.stacked_widget = stacked_widget
        self.add = QPushButton("Add row")
        self.delete = QPushButton("Delete Selected Row")
        self.back = QPushButton("Back")
        self.start = QPushButton("Start Bot")
        self.stop = QPushButton("Stop")
        self.anti_bot_detection_text = QLabel("Anti bot detection strategy:")
        self.anti_bot_detection = QComboBox()
        self.course_text = QLabel("Course:")
        self.course = QComboBox()
        self.group_text = QLabel("Group:")
        self.group = QComboBox()
        self.hall_text = QLabel("Hall:")
        self.hall = QComboBox()
        self.worship_center_text = QLabel("Worship Center:")
        self.worship_center = QComboBox()
        self.db_handler = db_handler
        self.tableView = self.db_handler.table
        self.initUI()

    def initUI(self):

        vbox = QVBoxLayout()
        hbox = QHBoxLayout()
        hbox2 = QHBoxLayout()
        abd = QHBoxLayout()
        course = QHBoxLayout()
        group = QHBoxLayout()
        hall = QHBoxLayout()
        worship = QHBoxLayout()
        lower_rung = QHBoxLayout()
        databaseHandler_buttons = QHBoxLayout()
        self.setLayout(vbox)

        course.addWidget(self.course_text)
        course.addWidget(self.course, stretch=1)
        group.addWidget(self.group_text)
        group.addWidget(self.group, stretch=1)
        abd.addWidget(self.anti_bot_detection_text)
        abd.addWidget(self.anti_bot_detection, stretch=1)
        hbox.addLayout(course)
        hbox.addLayout(group)
        hbox.addLayout(abd)

        hall.addWidget(self.hall_text)
        hall.addWidget(self.hall, stretch=1)
        worship.addWidget(self.worship_center_text)
        worship.addWidget(self.worship_center, stretch=1)
        lower_rung.addLayout(hall)
        lower_rung.addLayout(worship)

        databaseHandler_buttons.addWidget(self.add)
        databaseHandler_buttons.addWidget(self.delete)

        hbox2.addWidget(self.back)
        hbox2.addWidget(self.start)
        hbox2.addWidget(self.stop)

        vbox.addLayout(hbox)
        vbox.addLayout(lower_rung)
        vbox.addWidget(self.tableView)
        vbox.addLayout(databaseHandler_buttons)
        vbox.addLayout(hbox2)

        self.back.clicked.connect(self.backBtn)
        self.add.clicked.connect(self.db_handler.insert)
        self.delete.clicked.connect(self.db_handler.delete_record)
        self.start.clicked.connect(self.startBtn)

    def backBtn(self):

        query = QSqlQuery(self.db_handler.db)
        query.exec_("DELETE FROM courses")
        query.exec_("DELETE FROM sqlite_sequence WHERE name='courses'")
        self.stacked_widget.setCurrentIndex(0)

    def startBtn(self):
        bot = InitCrawler()
        bot.login(os.getenv("USERNAME"), os.getenv("PASSWORD"))
        bot.register("Breakfast and Lunch", "Off Campus", "Sapphire Activity Hall")
        bot.register_courses(self.db_handler.get_courses(),"A")

"""
        class BotWorker(QObject):
            finished = pyqtSignal()
            error = pyqtSignal(str)
            step_started = pyqtSignal(str)
            step_done = pyqtSignal(str)

            def __init__(self, db_handler):
                super().__init__()
                self.db_handler = db_handler
                self.courses = self.db_handler.get_courses()

            def run(self):
                try:
                    self.step_started.emit("Launching browser")
                    bot = InitCrawler()
                    self.step_done.emit("Launching browser")

                    self.step_started.emit("Logging in")
                    bot.login(os.getenv("USERNAME"), os.getenv("PASSWORD"))
                    self.step_done.emit("Logging in")

                    self.step_started.emit("Registering meal and hall")
                    bot.register(
                        "Breakfast and Lunch",
                        "Off Campus",
                        "Sapphire Activity Hall"
                    )
                    self.step_done.emit("Registering meal / hall")

                    self.step_started.emit("Registering courses")
                    bot.register_courses(self.courses, "A")
                    self.step_done.emit("Registering courses")

                    self.step_started.emit("Finalizing")
                    self.step_done.emit("Finalizing")

                    self.finished.emit()

                except Exception as e:
                    self.error.emit(str(e))

        thread = QThread()
        worker = BotWorker(self.db_handler)
        worker.moveToThread(thread)
"""
"""class StartDialog(QDialog):
        def __init__(self,db_handler):
            super().__init__()
            self.setWindowTitle("Input Credentials")
            self.db_handler = db_handler

            layout = QVBoxLayout()

            self.matric_no = QLineEdit()
            self.password = QLineEdit()
            self.matric_no.setPlaceholderText("Matric Number")
            self.password.setPlaceholderText("Password")

            layout.addWidget(QLabel("Matric Number:"))
            layout.addWidget(self.matric_no)

            layout.addWidget(QLabel("Password:"))
            layout.addWidget(self.password)
            self.password.setEchoMode(QLineEdit.Password)

            self.show_password = QCheckBox("Show Password")
            self.show_password.stateChanged.connect(self.togglePassword)
            layout.addWidget(self.show_password)

            self.ok_btn = QPushButton("Start")
            self.ok_btn.clicked.connect(self.startBot)
            layout.addWidget(self.ok_btn)

            self.setLayout(layout)

        def startBot(self):

            matric = self.matric_no.text()
            password = self.password.text()
            print("Starting bot with:", matric, password)
            self.accept()

            courses = self.db_handler.get_courses()
            bot = InitCrawler()
            bot.login(matric, password)
            bot.register("Breakfast and Lunch", "Off Campus", "Sapphire Activity Hall")
            bot.register_courses(courses,"A")

        def togglePassword(self, state):

            if state == Qt.Checked:
                self.password.setEchoMode(QLineEdit.Normal)
            else:
                self.password.setEchoMode(QLineEdit.Password)

    dlg = StartDialog(self.db_handler)
    dlg.exec_()"""



