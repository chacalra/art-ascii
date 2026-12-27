import numpy as np

from art_ascii.artworks.tulips.timeline import DURATION, gather_progress
from art_ascii.engine.canvas import Array
from art_ascii.engine.cloud import Cloud
from art_ascii.engine.geometry import normalize
from art_ascii.engine.render import Camera, DirectionalLight, Lighting, Points
from art_ascii.engine.scatter import Scatter

CAMERA = Camera(
    eye=np.array([0.0, 4.6, 13.0]), target=np.array([0.0, 1.98, 0.0]), visible_height=7.9
)

LIGHTING = Lighting(
    key=DirectionalLight(
        direction=normalize(np.array([-1.0, 0.70, 0.55])),
        color=np.array([1.00, 0.72, 0.44]) * 2.9,
    ),
    fill=DirectionalLight(
        direction=normalize(np.array([0.75, 0.55, -0.55])),
        color=np.array([0.30, 0.45, 1.00]) * 1.1,
    ),
    ambient=np.array([0.10, 0.08, 0.14]),
)

SCATTER = Scatter(
    low=(-2.4, -2.0, -1.5),
    high=(2.4, 6.0, 1.5),
    center=np.array([0.0, 0.7, 0.0]),
    radius=6.0,
    period=DURATION,
)


def arrange(cloud: Cloud, color: Array, time: float) -> Points:
    return SCATTER.points(cloud, color, gather_progress(time), time)
