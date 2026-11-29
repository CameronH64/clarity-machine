from PyQt6.QtGui import QAction, QIcon, QFont, QFontDatabase
from PyQt6.QtWidgets import (
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QPlainTextEdit,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)
import yaml
from PyQt6.uic.properties import QtGui

from claritymachine.frontend.channel_details_window import ChannelDetailsWindow, make_avatar
from claritymachine.backend.youtube_api import (
    Channel,
    DummyYouTubeApi,
    YouTubeApiError,
    parse_channel_urls,
)


class MainClarityWindow(QMainWindow):

    def __init__(self) -> None:

        # Initialize base UI and attributes.

        super().__init__()
        self.setWindowTitle("ClarityMachine")
        self.resize(900, 650)

        # Initialize UI objects.

        self._api = DummyYouTubeApi()
        self._channel_detail_windows: dict[str, ChannelDetailsWindow] = {}
        self._create_menu()
        self._create_main_window_content()
        self.statusBar().showMessage("Ready")

    def _create_menu(self) -> None:

        file_menu = self.menuBar().addMenu("&File")
        exit_action = QAction("E&xit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        help_menu = self.menuBar().addMenu("&Help")
        about_action = QAction("&About", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _create_main_window_content(self) -> None:

        heading = QLabel("YouTube channel library")
        heading.setObjectName("heading")

        instructions = QLabel(
            "Enter one YouTube channel URL per line. Select a channel below "
            "to view its details and video download status."
        )
        instructions.setWordWrap(True)

        # Create the channel input window for YouTube channels.
        self._channel_input = QPlainTextEdit()      # TODO: Convert this from a QPlainTextEdit to something more robust.

        # Set custom font details.
        font_path = r"./fonts/JetBrainsMono-Regular.ttf"        # TODO: Parameterize this.
        font_id = QFontDatabase.addApplicationFont(font_path)
        families = QFontDatabase.applicationFontFamilies(font_id)

        # Set font itself.
        channel_input_font = QFont(families[0], 14)
        channel_input_font.setStyleHint(QFont.StyleHint.Helvetica)
        channel_input_font.setFixedPitch(True)
        self._channel_input.setFont(channel_input_font)

        # First, check contents of YouTube channels config.

        # TODO: Does this path need to stay relative? Also, put path in a config?
        with open("./youtube_channels.yaml", mode="r", encoding="utf-8") as channel_file:
            channel_contents = yaml.safe_load(channel_file)

        # If it has channel information, set it in the config file.
        if channel_contents:

            input_box_contents = []

            for youtube_channel in channel_contents["channel_details"]:
                channel_name = youtube_channel["channel_name"]
                channel_upload_id = youtube_channel["channel_upload_id"]
                input_box_contents.append(f"{channel_name}: {channel_upload_id}\n")

            self._channel_input.setPlainText("".join(input_box_contents))

        # If it's empty, then put in placeholder text.
        else:
            self._channel_input.setPlaceholderText(
                "DummyChannel: UUwlk2dj334223pj2jpo2WFQ"
            )

        # TODO: Add CTRL+W to exit keyboard shortcut.
        # TODO: Add menu option that tells keyboard shortcuts.

        # If not empty, populate it with this the config contents.
        self._channel_input.setFixedHeight(110)
        self._channel_input.setAccessibleName("YouTube channel URLs")

        submit_button = QPushButton("Sync channels")
        submit_button.clicked.connect(self._load_channels)

        self._channel_list_layout = QVBoxLayout()
        self._channel_list_layout.setContentsMargins(0, 0, 0, 0)
        self._channel_list_layout.setSpacing(8)
        self._channel_list_layout.addStretch()

        channel_list = QWidget()
        channel_list.setLayout(self._channel_list_layout)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(channel_list)

        self._list_heading = QLabel("Channels")
        self._list_heading.setObjectName("sectionHeading")

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.addWidget(heading)
        layout.addWidget(instructions)
        layout.addWidget(self._channel_input)
        layout.addWidget(submit_button)
        layout.addWidget(self._list_heading)
        layout.addWidget(scroll_area, stretch=1)
        self.setCentralWidget(content)

    def _load_channels(self) -> None:
        try:
            urls = parse_channel_urls(self._channel_input.toPlainText())
            channels = [self._api.get_channel(url) for url in urls]
        except ValueError as error:
            QMessageBox.warning(self, "Invalid channel list", str(error))
            return
        except YouTubeApiError as error:
            QMessageBox.critical(self, "Could not sync channels", str(error))
            return

        self._clear_channel_cards()
        for channel in channels:
            self._add_channel_card(channel)

        self.statusBar().showMessage(f"Loaded {len(channels)} channel(s)")

    def _clear_channel_cards(self) -> None:
        while self._channel_list_layout.count() > 1:
            item = self._channel_list_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def _add_channel_card(self, channel: Channel) -> None:
        avatar = make_avatar(channel.name, channel.avatar_color)
        card = QPushButton(
            f"{channel.name}\n"
            f"{channel.subscriber_count:,} subscribers  ·  "
            f"{channel.video_count:,} videos"
        )
        card.setObjectName("channelCard")
        card.setIcon(QIcon(avatar))
        card.setIconSize(avatar.size())
        card.setMinimumHeight(78)
        card.setStyleSheet(
            "QPushButton { text-align: left; padding: 10px; }"
            "QPushButton:hover { background-color: #e8f0fe; }"
        )
        card.clicked.connect(lambda checked=False, item=channel: self._show_channel(item))
        self._channel_list_layout.insertWidget(
            self._channel_list_layout.count() - 1, card
        )

    def _show_channel(self, channel: Channel) -> None:
        window = self._channel_detail_windows.get(channel.url)
        if window is None:
            window = ChannelDetailsWindow(channel, self)
            self._channel_detail_windows[channel.url] = window
            window.destroyed.connect(
                lambda _object=None, url=channel.url: self._channel_detail_windows.pop(
                    url, None
                )
            )
        window.show()
        window.raise_()
        window.activateWindow()

    def _show_about(self) -> None:
        QMessageBox.about(
            self,
            "About ClarityMachine",
            "ClarityMachine is a YouTube channel library scaffold. "
            "Channel data is currently provided by a local mock API.",
        )
