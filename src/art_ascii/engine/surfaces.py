from dataclasses import dataclass

import numpy as np

from art_ascii.engine.canvas import Array
from art_ascii.engine.geometry import FULL_TURN, TOWARD_VIEWER, mix, normalize, scaled


def parameter_grid(samples: tuple[int, int]) -> tuple[Array, Array]:
    """Two arrays running from 0 to 1, one along each axis of the grid."""
    rows, columns = samples
    along, across = np.meshgrid(np.linspace(0, 1, rows), np.linspace(0, 1, columns), indexing="ij")
    return along, across


def blade_grid(samples: tuple[int, int]) -> tuple[Array, Array]:
    """Along from 0 to 1, and sideways from -1 to 1 with the midrib at 0."""
    along, across = parameter_grid(samples)
    return along, 2 * across - 1


def sine_arch(t: Array) -> Array:
    """Half a sine wave: 0 at both ends and 1 in the middle."""
    return np.sin(np.pi * t)


def strip_grid(spine: Array, lateral: Array, half_width: Array, sideways: Array) -> Array:
    return spine + scaled(lateral, sideways * half_width)


def basis_along(axis: Array) -> Array:
    """Orthonormal basis, as rows, whose second vector follows the axis."""
    side = normalize(np.cross(axis, TOWARD_VIEWER))
    return np.stack([side, axis, np.cross(side, axis)])


@dataclass(frozen=True)
class Curve:
    """Quadratic Bezier curve."""

    start: Array
    control: Array
    end: Array

    def point(self, t: Array | float) -> Array:
        return mix(mix(self.start, self.control, t), mix(self.control, self.end, t), t)

    def direction(self, t: Array | float) -> Array:
        return normalize(mix(self.control - self.start, self.end - self.control, t))


def tube_grid(curve: Curve, radius: float, samples: tuple[int, int], fraction: float) -> Array:
    """Grid of a tube that follows the curve, up to the given fraction of it."""
    along, across = parameter_grid(samples)
    side, _, front = basis_along(normalize(curve.end - curve.start))
    angle = (across * FULL_TURN)[..., None]
    return curve.point(along * fraction) + radius * (np.cos(angle) * side + np.sin(angle) * front)
