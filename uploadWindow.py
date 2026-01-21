import sys,os,botwindow,databaseHandler
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout,QHBoxLayout,QPushButton,
                             QLabel,QFileDialog,QStackedWidget,QDesktopWidget)
from PyQt5.QtCore import Qt

class UploadWindow(QWidget):
    def __init__(self,stacked_widget,db_handler):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.fileLabel = QLabel("Drop course form here\n PDFs work the best but screenshots are fine too"
                                " but the extractor is not as accurate(cropping decreases accuracy)",self)
        self.nextBtn = QPushButton("Next",self)
        self.browseBtn = QPushButton("Browse",self)
        self.selected_file= None
        self.allowed_ext = [".pdf", ".png", ".jpg", ".jpeg"]
        self.setAcceptDrops(True)
        self.nextBtn.clicked.connect(self.nextBtnFunction)
        self.nextBtn.setEnabled(False)
        self.db_handler = db_handler
        self.initUI()

    def initUI(self):

        vbox = QVBoxLayout()
        hbox = QHBoxLayout()

        self.fileLabel.setAlignment(Qt.AlignCenter)
        self.fileLabel.setStyleSheet("border: 2px dashed #aaa; padding: 40px;")

        vbox.addWidget(self.fileLabel)

        hbox.addWidget(self.browseBtn)
        hbox.addStretch()
        hbox.addWidget(self.nextBtn)

        vbox.addLayout(hbox)
        self.setLayout(vbox)

        self.browseBtn.clicked.connect(self.open_file_dialog)

    #Detects drag and drop and recognises if it's a file
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    #gets file url
    def dropEvent(self, event):
        files =[u.toLocalFile() for u in event.mimeData().urls()]

        #file type and number validation
        if len(files) == 1:
            if self.is_allowed(files[0]):
                self.set_file(files[0])
                self.nextBtn.setEnabled(True)
            else:
                self.fileLabel.setText("Invalid file type.\nOnly PDF or Images allowed")
        else:
            self.fileLabel.setText("Please select only one file")

    #Browse functionality
    def open_file_dialog(self):
        file, _ = QFileDialog.getOpenFileName(
            self,
            "Select File",
            "",
            "All Files (*);;PDF Files (*.pdf);;Images (*.png *.jpg *.jpeg)"
        )
        if file and self.is_allowed(file):
            self.nextBtn.setEnabled(True)
            self.set_file(file)
        elif file:
            self.fileLabel.setText("Invalid file type.\nOnly PDF or Images allowed")

    def is_allowed(self, file):
        _, ext = os.path.splitext(file.lower())
        return ext in self.allowed_ext

    def set_file(self, file_path):
        self.selected_file = file_path
        self.fileLabel.setText(f"Selected file:\n{file_path}")

    def nextBtnFunction(self):
        self.db_handler.fillCourses(self.selected_file)
        self.stacked_widget.setCurrentIndex(1)
        print(self.db_handler.get_courses())

def center(window):
    screen = QDesktopWidget().availableGeometry()
    width = int(screen.width() * 0.5)  # 50% of screen width
    height = int(screen.height() * 0.5)  # 50% of screen height
    window.resize(width, height)
    window.move(
        (screen.width() - width) // 2,
        (screen.height() - height) // 2
    )
def main():
    app = QApplication(sys.argv)
    window = QStackedWidget()
    window.setWindowTitle("Umis Bot")
    center(window)

    db_handler = databaseHandler.InitDatabase()

    window.addWidget(UploadWindow(stacked_widget=window,db_handler=db_handler))
    window.addWidget(botwindow.BotWindow(stacked_widget=window,db_handler=db_handler))

    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()