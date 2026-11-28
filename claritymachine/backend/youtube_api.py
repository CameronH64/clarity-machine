from dataclasses import dataclass, field
from urllib.parse import unquote, urlparse


class YouTubeApiError(RuntimeError):
    """Raised when the real or mock channel provider cannot load a channel."""


@dataclass
class Video:
    title: str
    video_id: str
    downloaded: bool = False


@dataclass
class Channel:
    url: str
    name: str
    subscriber_count: int
    video_count: int
    profile_image_url: str | None
    avatar_color: str
    videos: list[Video] = field(default_factory=list)


def parse_channel_urls(text: str) -> list[str]:
    """Validate and normalize one YouTube channel URL per non-empty line."""
    urls: list[str] = []
    errors: list[str] = []
    seen: set[str] = set()

    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        value = raw_line.strip()
        if not value:
            continue

        candidate = value if "://" in value else f"https://{value}"
        parsed = urlparse(candidate)
        path_parts = [part for part in parsed.path.split("/") if part]
        valid_channel_path = bool(path_parts) and (
            path_parts[0].startswith("@")
            or (
                len(path_parts) >= 2
                and path_parts[0] in {"channel", "c", "user"}
                and bool(path_parts[1])
            )
        )
        if (
            parsed.scheme not in {"http", "https"}
            or parsed.netloc.lower()
            not in {"youtube.com", "www.youtube.com", "m.youtube.com"}
            or not valid_channel_path
        ):
            errors.append(f"Line {line_number}: {raw_line.strip()}")
            continue

        normalized = f"https://www.youtube.com/{'/'.join(path_parts)}"
        if normalized not in seen:
            urls.append(normalized)
            seen.add(normalized)

    if errors:
        raise ValueError(
            "Enter valid YouTube channel URLs (for example, "
            "https://www.youtube.com/@DummyChannel). Invalid lines:\n"
            + "\n".join(errors)
        )
    if not urls:
        raise ValueError("Enter at least one YouTube channel URL.")
    return urls


class DummyYouTubeApi:
    """Local stand-in for the YouTube API; replace get_channel with real fetching."""

    _colors = ("#c0392b", "#2874a6", "#239b56", "#8e44ad", "#d68910")

    def get_channel(self, url: str) -> Channel:
        path = urlparse(url).path
        channel_key = unquote(path.rstrip("/").rsplit("/", 1)[-1])
        name = channel_key.lstrip("@") or "YouTube Channel"
        color = self._colors[sum(ord(char) for char in name) % len(self._colors)]
        videos = [
            Video(f"{name}: Sample video {number}", f"dummy-{number:03}")
            for number in range(1, 6)
        ]
        return Channel(
            url=url,
            name=name,
            subscriber_count=12_345,
            video_count=128,
            profile_image_url=None,
            avatar_color=color,
            videos=videos,
        )
