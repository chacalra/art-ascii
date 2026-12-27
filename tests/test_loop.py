import numpy as np
import pytest

from art_ascii.artworks import ARTWORKS
from art_ascii.engine.artwork import Artwork

LOOPS = {name: artwork for name, artwork in ARTWORKS.items() if artwork.loops}


@pytest.mark.parametrize("artwork", LOOPS.values(), ids=LOOPS)
def test_the_end_of_the_loop_meets_its_beginning(artwork: Artwork) -> None:
    np.testing.assert_array_equal(artwork.draw(0.0), artwork.draw(artwork.duration))
