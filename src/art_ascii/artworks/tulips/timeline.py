"""When each event happens, in seconds."""

from art_ascii.engine.timing import Span

DURATION = 12.0
STILL_TIME = 8.0

GATHER = Span(0.0, 3.0)
SPROUT = Span(GATHER.end, 5.2)
BLOOM = Span(4.0, 6.0)
BREEZE = Span(5.4, 7.0)
FIREFLIES = Span(6.0, 7.2)
MESSAGE_REVEAL = Span(6.4, 7.8)
DISSOLVE = Span(10.0, DURATION)
FADE_OUT = Span(DISSOLVE.start, 11.0)


def gather_progress(time: float) -> float:
    return GATHER.progress(time) - DISSOLVE.progress(time)


def time_from_still(time: float) -> float:
    """Zero in the still, so that everything that oscillates is at rest there."""
    return time - STILL_TIME
