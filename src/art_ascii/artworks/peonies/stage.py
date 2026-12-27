import numpy as np

from art_ascii.engine.geometry import normalize
from art_ascii.engine.render import Camera, DirectionalLight, Lighting

CAMERA = Camera(
    eye=np.array([0.0, 3.6, 13.0]), target=np.array([0.0, 2.27, 0.0]), visible_height=8.5
)

PAPER = np.array([1.000, 0.965, 0.945])

LIGHTING = Lighting(
    key=DirectionalLight(
        direction=normalize(np.array([-0.75, 0.75, 0.70])),
        color=np.array([1.00, 0.92, 0.86]) * 1.8,
    ),
    fill=DirectionalLight(
        direction=normalize(np.array([0.90, 0.35, -0.30])),
        color=np.array([1.00, 0.60, 0.78]) * 0.7,
    ),
    ambient=np.array([0.36, 0.28, 0.36]),
)
