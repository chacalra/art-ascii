"""Points sampled from the surfaces of a scene, with their material."""

from collections.abc import Iterable
from dataclasses import dataclass, fields

import numpy as np

from art_ascii.engine.geometry import Array, normalize

type Color = tuple[float, float, float]


@dataclass(frozen=True)
class Cloud:
    position: Array
    normal: Array
    albedo: Array
    emission: Array
    translucency: Array
    gloss: Array


def cloud_from_grid(
    grid: Array,
    albedo: Array,
    *,
    emission: Array | float = 0.0,
    translucency: float = 0.0,
    gloss: float = 0.0,
) -> Cloud:
    """Turn a (rows, columns, 3) grid of surface positions into a cloud."""
    row_tangent = np.gradient(grid, axis=0)
    column_tangent = np.gradient(grid, axis=1)
    normal = normalize(np.cross(row_tangent, column_tangent))
    point_count = grid.shape[0] * grid.shape[1]
    return Cloud(
        position=grid.reshape(-1, 3),
        normal=normal.reshape(-1, 3),
        albedo=np.broadcast_to(albedo, grid.shape).reshape(-1, 3),
        emission=np.broadcast_to(emission, grid.shape).reshape(-1, 3),
        translucency=np.full(point_count, translucency),
        gloss=np.full(point_count, gloss),
    )


EMPTY_CLOUD = Cloud(
    position=np.empty((0, 3)),
    normal=np.empty((0, 3)),
    albedo=np.empty((0, 3)),
    emission=np.empty((0, 3)),
    translucency=np.empty(0),
    gloss=np.empty(0),
)


def merge(clouds: Iterable[Cloud]) -> Cloud:
    parts = [EMPTY_CLOUD, *clouds]
    columns = {
        field.name: np.concatenate([getattr(part, field.name) for part in parts])
        for field in fields(Cloud)
    }
    return Cloud(**columns)
