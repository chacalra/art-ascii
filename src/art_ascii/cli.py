from argparse import ArgumentParser
from functools import partial
from pathlib import Path

from art_ascii.artworks import ARTWORKS
from art_ascii.engine.scene import Scene, draw_frame
from art_ascii.engine.video import encode_video, h264, webp


def save_still(artwork: Scene, path: Path) -> None:
    draw_frame(artwork, artwork.still_time).save(path)


OUTPUT_DIRECTORY = Path("output")
OUTPUTS = {
    "still": (".png", save_still),
    "540p": (".mp4", partial(encode_video, width=540, encoding=h264(quality=23))),
    "720p": (".mp4", partial(encode_video, width=720, encoding=h264(quality=25))),
    "1080p": (".mp4", partial(encode_video, width=1080, encoding=h264(quality=16))),
    "gallery": (".webp", partial(encode_video, width=270, encoding=webp(quality=45))),
}


def main() -> None:
    parser = ArgumentParser(description="Render an artwork.")
    parser.add_argument("artwork", choices=ARTWORKS)
    parser.add_argument("output", choices=OUTPUTS)
    arguments = parser.parse_args()
    extension, save = OUTPUTS[arguments.output]

    path = OUTPUT_DIRECTORY / arguments.artwork / f"{arguments.output}{extension}"
    path.parent.mkdir(parents=True, exist_ok=True)
    save(ARTWORKS[arguments.artwork], path)
    print(path)
