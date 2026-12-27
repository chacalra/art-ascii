import subprocess
from dataclasses import replace
from pathlib import Path

import pytest
from imageio_ffmpeg import get_ffmpeg_exe

from art_ascii.artworks.tulips import ARTWORK
from art_ascii.engine.video import MP4_FRAME_RATE, encode_video, h264, unfinished_path

TWO_FRAMES = replace(ARTWORK, duration=2 / MP4_FRAME_RATE)


def test_video_declares_its_color_space(tmp_path: Path) -> None:
    path = tmp_path / "tiny.mp4"
    encode_video(TWO_FRAMES, path, width=108, encoding=h264(quality=30))
    command = [get_ffmpeg_exe(), "-hide_banner", "-i", str(path)]
    description = subprocess.run(command, capture_output=True, text=True, check=False).stderr
    assert "yuv420p(tv, bt709, progressive), 108x192" in description


def test_failed_encoding_keeps_the_previous_video(tmp_path: Path) -> None:
    path = tmp_path / "tiny.mp4"
    path.write_bytes(b"previous video")
    unfinished_path(path).mkdir()
    with pytest.raises((RuntimeError, subprocess.CalledProcessError)):
        encode_video(TWO_FRAMES, path, width=108, encoding=h264(quality=30))
    assert path.read_bytes() == b"previous video"
