from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont, QPainter, QPixmap
from PyQt6.QtWidgets import (
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from claritymachine.backend.youtube_api import Channel, Video


def make_avatar(name: str, color: str, size: int = 64) -> QPixmap:
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setBrush(QColor(color))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawEllipse(0, 0, size, size)
    painter.setPen(Qt.GlobalColor.white)
    font = QFont()
    font.setBold(True)
    font.setPointSize(max(12, size // 3))
    painter.setFont(font)
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, name[:1].upper())
    painter.end()
    return pixmap


class ChannelDetailsWindow(QMainWindow):
    def __init__(self, channel: Channel, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.channel = channel
        self.setWindowTitle(f"{channel.name} - Channel details")
        self.resize(850, 560)
        self._create_content()

    def _create_content(self) -> None:
        content = QWidget()
        layout = QHBoxLayout(content)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(24)

        details_panel = QVBoxLayout()
        avatar = QLabel()
        avatar.setPixmap(
            make_avatar(self.channel.name, self.channel.avatar_color, size=120)
        )
        avatar.setFixedSize(120, 120)
        name = QLabel(self.channel.name)
        name.setObjectName("heading")
        name.setWordWrap(True)
        subscribers = QLabel(
            f"{self.channel.subscriber_count:,} subscribers"
        )
        videos = QLabel(f"{self.channel.video_count:,} videos")
        profile_status = QLabel(
            "Profile image: mock avatar"
            if self.channel.profile_image_url is None
            else "Profile image loaded"
        )
        profile_status.setWordWrap(True)

        details_panel.addWidget(avatar, alignment=Qt.AlignmentFlag.AlignLeft)
        details_panel.addWidget(name)
        details_panel.addWidget(subscribers)
        details_panel.addWidget(videos)
        details_panel.addWidget(profile_status)
        details_panel.addStretch()

        video_panel = QVBoxLayout()
        video_heading = QLabel("Videos")
        video_heading.setObjectName("sectionHeading")
        video_description = QLabel(
            "Check a video when it has been downloaded."
        )
        video_description.setWordWrap(True)

        video_rows = QWidget()
        self._video_list_layout = QVBoxLayout(video_rows)
        self._video_list_layout.setContentsMargins(0, 0, 0, 0)
        self._video_list_layout.setSpacing(8)
        for video in self.channel.videos:
            self._video_list_layout.addWidget(self._create_video_row(video))
        self._video_list_layout.addStretch()

        video_scroll = QScrollArea()
        video_scroll.setWidgetResizable(True)
        video_scroll.setWidget(video_rows)

        video_panel.addWidget(video_heading)
        video_panel.addWidget(video_description)
        video_panel.addWidget(video_scroll, stretch=1)

        layout.addLayout(details_panel, stretch=1)
        layout.addLayout(video_panel, stretch=2)
        self.setCentralWidget(content)

    @staticmethod
    def _create_video_row(video: Video) -> QWidget:
        row = QFrame()
        row.setFrameShape(QFrame.Shape.StyledPanel)
        row_layout = QHBoxLayout(row)

        title = QLabel(video.title)
        title.setWordWrap(True)
        downloaded = QCheckBox("Downloaded")
        downloaded.setChecked(video.downloaded)
        downloaded.toggled.connect(
            lambda checked, item=video: setattr(item, "downloaded", checked)
        )

        row_layout.addWidget(title, stretch=1)
        row_layout.addWidget(downloaded)
        return row
