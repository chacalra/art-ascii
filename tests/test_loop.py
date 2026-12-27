import numpy as np
import pytest

from art_ascii.artworks import ARTWORKS
from art_ascii.engine.scene import Scene, draw_frame


@pytest.mark.parametrize("artwork", ARTWORKS.values(), ids=ARTWORKS)
def test_the_end_of_the_loop_meets_its_beginning(artwork: Scene) -> None:
    np.testing.assert_array_equal(draw_frame(artwork, 0.0), draw_frame(artwork, artwork.duration))
