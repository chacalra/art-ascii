from dataclasses import dataclass

import numpy as np

from art_ascii.engine.geometry import Array


@dataclass(frozen=True)
class Span:
    start: float
    end: float

    def progress(self, time: float) -> float:
        return float(np.clip((time - self.start) / (self.end - self.start), 0, 1))


def ease[Amount: (float, Array)](progress: Amount) -> Amount:
    return progress * progress * (3 - 2 * progress)


def staggered(progress: float, delay: Array | float, stagger: float) -> Array:
    """Eased progress of one part of a group: delay 0 goes first and delay 1 goes last.

    With stagger 0 all the parts move together; the larger it is, the less they overlap.
    """
    return ease(np.clip(progress * (1 + stagger) - stagger * delay, 0, 1))


def presence(arrival: Span, departure: Span, time: float) -> float:
    """Eased 0 to 1 as something arrives, and back to 0 as it departs."""
    return ease(arrival.progress(time)) * (1 - ease(departure.progress(time)))
