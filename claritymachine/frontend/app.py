import sys

from PyQt6.QtWidgets import QApplication

from claritymachine.frontend.main_clarity_window import MainClarityWindow


def main() -> int:

    app = QApplication(sys.argv)
    app.setApplicationName("ClarityMachine")
    app.setOrganizationName("ClarityMachine")

    main_clarity_window = MainClarityWindow()
    main_clarity_window.show()

    return app.exec()

if __name__ == "__main__":
    main()
