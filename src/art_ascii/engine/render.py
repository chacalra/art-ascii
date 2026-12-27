"""The camera, the lights, and how points become an image with depth."""

from dataclasses import dataclass

import numpy as np

from art_ascii.engine.canvas import RENDER_HEIGHT, RENDER_WIDTH
from art_ascii.engine.cloud import Cloud
from art_ascii.engine.geometry import UP, Array, normalize

BACKGROUND_DEPTH = 30.0

EXPOSURE = 1.5
GAMMA = 2.2


def view_basis(backward: Array) -> Array:
    """Right, up and backward vectors, as rows, for a viewer looking along -backward."""
    right = normalize(np.cross(UP, backward))
    return np.stack([right, np.cross(backward, right), backward])


@dataclass(frozen=True)
class Camera:
    eye: Array
    target: Array
    visible_height: float

    def project(self, position: Array) -> tuple[Array, Array, Array]:
        """Column and row in the image, in render samples, and depth, in scene units."""
        backward_axis = self.eye - self.target
        focal_length = RENDER_HEIGHT * np.linalg.norm(backward_axis) / self.visible_height
        right, up, backward = view_basis(normalize(backward_axis)) @ (position - self.eye).T
        depth = -backward
        column = RENDER_WIDTH / 2 + focal_length * right / depth
        row = RENDER_HEIGHT / 2 - focal_length * up / depth
        return column, row, depth


@dataclass(frozen=True)
class DirectionalLight:
    direction: Array
    color: Array


@dataclass(frozen=True)
class Lighting:
    """The key light casts shadows; the fill light does not."""

    key: DirectionalLight
    fill: DirectionalLight
    ambient: Array


@dataclass(frozen=True)
class Points:
    position: Array
    color: Array


@dataclass(frozen=True)
class Render:
    color: Array
    depth: Array


SHADOW_TEXEL = 0.022
SHADOW_BIAS = 0.05
# Average the 3x3 texels around each point, so that shadows have soft edges.
SHADOW_OFFSETS = tuple((dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1))


def light_reaching(position: Array, direction: Array) -> Array:
    """How much light from the direction reaches each position, from 0 to 1."""
    if len(position) == 0:
        return np.empty(0)
    # Shadow mapping: a point is lit if nothing is nearer to the light on its line of sight.
    # The + 1 leaves an empty border, so every texel has neighbors.
    across, upward, toward_light = view_basis(direction) @ position.T
    column = np.floor((across - across.min()) / SHADOW_TEXEL).astype(int) + 1
    row = np.floor((upward - upward.min()) / SHADOW_TEXEL).astype(int) + 1
    nearest = np.full((row.max() + 2, column.max() + 2), -np.inf)
    np.maximum.at(nearest, (row, column), toward_light)
    lit = [
        toward_light + SHADOW_BIAS >= nearest[row + dy, column + dx] for dx, dy in SHADOW_OFFSETS
    ]
    return np.mean(lit, axis=0)


def received_light(light: DirectionalLight, normal: Array, translucency: Array) -> Array:
    facing = normal @ light.direction
    return np.maximum(facing, 0) + translucency * np.maximum(-facing, 0)


GLOSS_SHARPNESS = 18


def shade(cloud: Cloud, lighting: Lighting, camera: Camera) -> Array:
    toward_eye = normalize(camera.eye - cloud.position)
    faces_away = np.sum(cloud.normal * toward_eye, axis=1) < 0
    normal = np.where(faces_away[:, None], -cloud.normal, cloud.normal)

    key_visibility = light_reaching(cloud.position, lighting.key.direction)
    key = received_light(lighting.key, normal, cloud.translucency) * key_visibility
    fill = received_light(lighting.fill, normal, cloud.translucency)
    directed = key[:, None] * lighting.key.color + fill[:, None] * lighting.fill.color

    # Blinn-Phong highlight.
    halfway = normalize(toward_eye + lighting.key.direction)
    mirrored = np.maximum(np.sum(normal * halfway, axis=1), 0) ** GLOSS_SHARPNESS
    highlight = cloud.gloss * key_visibility * mirrored
    reflected = highlight[:, None] * lighting.key.color
    return cloud.albedo * (lighting.ambient + directed) + reflected + cloud.emission


def rasterize(points: Points, camera: Camera) -> Render:
    column, row, depth = camera.project(points.position)
    x, y = np.floor(column).astype(int), np.floor(row).astype(int)
    inside = (x >= 0) & (x < RENDER_WIDTH) & (y >= 0) & (y < RENDER_HEIGHT)
    visible = np.flatnonzero(inside & (depth > 0))
    # Painter's algorithm: the nearest point is written last and stays.
    far_to_near = visible[np.argsort(-depth[visible])]

    color_image = np.zeros((RENDER_HEIGHT, RENDER_WIDTH, 3))
    depth_image = np.full((RENDER_HEIGHT, RENDER_WIDTH), BACKGROUND_DEPTH)
    color_image[y[far_to_near], x[far_to_near]] = points.color[far_to_near]
    depth_image[y[far_to_near], x[far_to_near]] = depth[far_to_near]
    return Render(color_image, depth_image)


def display_color(linear: Array) -> Array:
    """From the light of the render to the color on the screen."""
    exposed = 1 - np.exp(-EXPOSURE * linear)
    return exposed ** (1 / GAMMA)


def linear_color(display: Array) -> Array:
    return -np.log(1 - display**GAMMA) / EXPOSURE
