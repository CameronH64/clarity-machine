import sys

from PyQt6.QtWidgets import QApplication

from claritymachine.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("ClarityMachine")
    app.setOrganizationName("ClarityMachine")

    window = MainWindow()
    window.show()

    return app.exec()
