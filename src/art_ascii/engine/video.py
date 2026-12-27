"""Renders every frame in parallel and encodes them with FFmpeg."""

import subprocess
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from functools import partial
from pathlib import Path

from imageio_ffmpeg import get_ffmpeg_exe

from art_ascii.engine.canvas import HEIGHT, WIDTH
from art_ascii.engine.scene import Scene, draw_frame


@dataclass(frozen=True)
class Encoding:
    """The filters run after FFmpeg has resized the frames."""

    frame_rate: int
    filters: tuple[str, ...]
    codec: tuple[str, ...]


MP4_FRAME_RATE = 60


def h264(quality: int) -> Encoding:
    to_bt709 = "scale=out_color_matrix=bt709:out_range=tv"
    color_tags = "setparams=color_primaries=bt709:color_trc=bt709"
    codec = ("-c:v", "libx264", "-preset", "slow", "-crf", str(quality))
    playback = ("-pix_fmt", "yuv420p", "-movflags", "+faststart")
    return Encoding(MP4_FRAME_RATE, (to_bt709, color_tags), codec + playback)


GALLERY_FRAME_RATE = 12


def webp(quality: int) -> Encoding:
    """An animated image that repeats forever, light enough for a web page."""
    codec = ("-c:v", "libwebp_anim", "-q:v", str(quality), "-loop", "0")
    return Encoding(GALLERY_FRAME_RATE, (), codec)


def draw_frame_bytes(scene: Scene, frame_rate: int, index: int) -> bytes:
    return draw_frame(scene, index / frame_rate).tobytes()


def ffmpeg_command(path: Path, width: int, encoding: Encoding) -> list[str]:
    program = [get_ffmpeg_exe(), "-y", "-loglevel", "error"]
    pixels = ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}"]
    source = ["-r", str(encoding.frame_rate), "-i", "-"]
    resize = f"scale={width}:-2:flags=lanczos"
    filters = ["-vf", ",".join([resize, *encoding.filters])]
    return [*program, *pixels, *source, *filters, *encoding.codec, str(path)]


def unfinished_path(path: Path) -> Path:
    return path.with_stem(f"{path.stem}-unfinished")


WORKERS = 6
FRAMES_IN_FLIGHT = 2 * WORKERS


def encode_video(scene: Scene, path: Path, width: int, encoding: Encoding) -> None:
    """Write the video, replacing an existing one only once the new one is complete."""
    unfinished = unfinished_path(path)
    frame_count = round(scene.duration * encoding.frame_rate)
    draw = partial(draw_frame_bytes, scene, encoding.frame_rate)
    command = ffmpeg_command(unfinished, width, encoding)
    try:
        with (
            ProcessPoolExecutor(WORKERS) as executor,
            subprocess.Popen(command, stdin=subprocess.PIPE) as encoder,
        ):
            assert encoder.stdin is not None
            for frame in executor.map(draw, range(frame_count), buffersize=FRAMES_IN_FLIGHT):
                encoder.stdin.write(frame)
    except BrokenPipeError as error:
        raise RuntimeError("The video is incomplete: a pipe closed early") from error
    if encoder.returncode != 0:
        raise subprocess.CalledProcessError(encoder.returncode, command)
    unfinished.replace(path)
