import os, course_extractor,json
from PyQt5.QtWidgets import (QPushButton, QDialog,QVBoxLayout, QLineEdit, QLabel, QMessageBox,QTableView)
from PyQt5.QtSql import QSqlDatabase, QSqlTableModel, QSqlQuery
from queue import Queue

class InitDatabase:
    def __init__(self):

        self.db = QSqlDatabase.addDatabase("QSQLITE", "dbconnection")
        self.db.setDatabaseName("courses.db")

        if not self.db.open():
            print("Unable to open database")
            return

        query = QSqlQuery(self.db)
        if os.path.exists("courses.db"):
            query.exec_("DELETE FROM courses")
            query.exec_("DELETE FROM sqlite_sequence WHERE name='courses'")

        query.exec_("CREATE TABLE IF NOT EXISTS courses (id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT, title TEXT)")

        self.model = QSqlTableModel(None, self.db)
        self.model.setTable("courses")
        self.model.setEditStrategy(QSqlTableModel.OnFieldChange)
        self.model.select()

        self.table = QTableView()
        self.table.setModel(self.model)
        self.table.hideColumn(0)

    def fillCourses(self, file):

        query = QSqlQuery(self.db)
        courses = course_extractor.extract(file)

        for code, title in courses.items():
            query.prepare("INSERT INTO courses (code, title) VALUES (?, ?)")
            query.bindValue(0, code)
            query.bindValue(1, title)
            if not query.exec():
                print("Insert error:", query.lastError().text())
        self.model.select()
        self.table.resizeColumnsToContents()

    def insert(self):
        class InputDialog(QDialog):
            def __init__(self, model):
                super().__init__()
                self.model = model  # <-- store model here
                self.setWindowTitle("Add Course")

                layout = QVBoxLayout()

                self.code = QLineEdit()
                self.title = QLineEdit()
                self.code.setPlaceholderText("Course Code")
                self.title.setPlaceholderText("Course Title")

                layout.addWidget(QLabel("Code:"))
                layout.addWidget(self.code)
                layout.addWidget(QLabel("Title:"))
                layout.addWidget(self.title)

                self.ok_btn = QPushButton("Save")
                self.ok_btn.clicked.connect(self.save_data)
                layout.addWidget(self.ok_btn)

                self.setLayout(layout)

            def save_data(self):
                code = self.code.text().strip().upper()
                title = self.title.text().strip().title()

                if code == "":
                    QMessageBox.warning(self, "Error", "Code cannot be empty")
                    return
                if title == "":
                    QMessageBox.warning(self, "Error", "Title cannot be empty")
                    return

                row = self.model.rowCount()
                self.model.insertRow(row)
                self.model.setData(self.model.index(row, 1), code)
                self.model.setData(self.model.index(row, 2), title)
                self.model.submitAll()

                self.accept()  # close dialog

        # SHOW THE DIALOG
        dlg = InputDialog(self.model)
        dlg.exec_()

        # Refresh view after insertion
        self.model.select()
        self.table.resizeColumnsToContents()

    def delete_record(self):
        selection = self.table.selectionModel().currentIndex()

        if not selection.isValid():
            QMessageBox.warning(None, "Error", "Please select a row to delete")
            return

        row = selection.row()

        confirm = QMessageBox.question(
            None,
            "Confirm Delete",
            "Are you sure you want to delete this course?",
            QMessageBox.Yes | QMessageBox.No
        )

        if confirm == QMessageBox.Yes:
            self.model.removeRow(row)
            self.model.submitAll()
            self.model.select()

    def get_courses(self):
        courses = {}

        query = QSqlQuery(self.db)
        query.exec_("SELECT code, title FROM courses")

        while query.next():
            code = query.value(0)
            title = query.value(1)
            courses[code] = title

        return courses



