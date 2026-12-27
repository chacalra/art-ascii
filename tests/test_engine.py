import numpy as np

from art_ascii.artworks.daisy import CAMERA, LIGHTING
from art_ascii.engine.cloud import merge
from art_ascii.engine.render import BACKGROUND_DEPTH, Points, rasterize, shade


def test_an_empty_scene_can_be_drawn() -> None:
    empty = merge([])
    color = shade(empty, LIGHTING, CAMERA)
    image = rasterize(Points(empty.position, color), CAMERA)
    assert (image.depth == BACKGROUND_DEPTH).all()


def test_points_behind_the_camera_are_not_drawn() -> None:
    behind = CAMERA.eye + 0.1 * (CAMERA.eye - CAMERA.target)
    image = rasterize(Points(behind[None], np.ones((1, 3))), CAMERA)
    assert (image.depth == BACKGROUND_DEPTH).all()
