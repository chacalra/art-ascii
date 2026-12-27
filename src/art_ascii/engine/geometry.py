import numpy as np

from art_ascii.engine.canvas import Array

RIGHT = np.array([1.0, 0.0, 0.0])
UP = np.array([0.0, 1.0, 0.0])
TOWARD_VIEWER = np.array([0.0, 0.0, 1.0])
FULL_TURN = 2 * np.pi
EPSILON = 1e-9


def normalize(vectors: Array) -> Array:
    lengths = np.linalg.norm(vectors, axis=-1, keepdims=True)
    return vectors / np.maximum(lengths, EPSILON)


def lerp[Value: (float, Array)](start: Value, end: Value, amount: Value) -> Value:
    return start + (end - start) * amount


def mix(start: Array, end: Array, amount: Array | float) -> Array:
    """Interpolate between vectors, with one amount per point."""
    return start + (end - start) * np.asarray(amount)[..., None]


def scaled(vectors: Array, amounts: Array) -> Array:
    """Multiply each vector by its own amount. A single vector gives one result per amount."""
    return vectors * amounts[..., None]


def cylindrical(radius: Array, angle: Array, height: Array) -> Array:
    return np.stack([radius * np.cos(angle), height, radius * np.sin(angle)], axis=-1)


def horizontal_direction(angle: float) -> Array:
    """Unit vector parallel to the ground."""
    return np.array([np.cos(angle), 0.0, np.sin(angle)])


def rotation(axis: Array, angle: float) -> Array:
    """Rodrigues' rotation matrix around a unit axis. Points are rows: points @ rotation(...)."""
    x, y, z = axis
    cross = np.array([[0, z, -y], [-z, 0, x], [y, -x, 0]])
    return np.eye(3) + np.sin(angle) * cross + (1 - np.cos(angle)) * cross @ cross
