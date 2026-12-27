"""Renders every frame in parallel and encodes them with FFmpeg."""

import subprocess
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from functools import partial
from pathlib import Path

from imageio_ffmpeg import get_ffmpeg_exe

from art_ascii.engine.canvas import HEIGHT, WIDTH
from art_ascii.engine.scene import Scene, draw_frame

FRAME_RATE = 30


@dataclass(frozen=True)
class Encoding:
    """How FFmpeg filters the frames, after resizing them, and how it writes them."""

    filters: str
    codec: tuple[str, ...]


def h264(quality: int) -> Encoding:
    to_bt709 = "scale=out_color_matrix=bt709:out_range=tv"
    color_tags = "setparams=color_primaries=bt709:color_trc=bt709"
    codec = ("-c:v", "libx264", "-preset", "slow", "-crf", str(quality))
    playback = ("-pix_fmt", "yuv420p", "-movflags", "+faststart")
    return Encoding(f"{to_bt709},{color_tags}", codec + playback)


GALLERY_FRAME_RATE = 12


def webp(quality: int) -> Encoding:
    """An animated image that repeats forever, light enough for a web page."""
    codec = ("-c:v", "libwebp_anim", "-q:v", str(quality), "-loop", "0")
    return Encoding(f"fps={GALLERY_FRAME_RATE}", codec)


def draw_frame_bytes(scene: Scene, index: int) -> bytes:
    return draw_frame(scene, index / FRAME_RATE).tobytes()


def ffmpeg_command(path: Path, width: int, encoding: Encoding) -> list[str]:
    program = [get_ffmpeg_exe(), "-y", "-loglevel", "error"]
    pixels = ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}"]
    source = ["-r", str(FRAME_RATE), "-i", "-"]
    filters = ["-vf", f"scale={width}:-2:flags=lanczos,{encoding.filters}"]
    return [*program, *pixels, *source, *filters, *encoding.codec, str(path)]


def unfinished_path(path: Path) -> Path:
    return path.with_stem(f"{path.stem}-unfinished")


WORKERS = 6
FRAMES_IN_FLIGHT = 2 * WORKERS


def encode_video(scene: Scene, path: Path, width: int, encoding: Encoding) -> None:
    """Write the video, replacing an existing one only once the new one is complete."""
    unfinished = unfinished_path(path)
    frame_count = round(scene.duration * FRAME_RATE)
    draw = partial(draw_frame_bytes, scene)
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
