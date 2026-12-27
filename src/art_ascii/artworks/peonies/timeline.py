"""When each event happens, in seconds."""

from art_ascii.engine.timing import Span

DURATION = 20.0
STILL_TIME = 13.0

DAWN = Span(0.5, 8.0)
SPROUT = Span(1.2, 4.4)
BLOOM = Span(3.4, 8.4)
LEAFING = Span(4.2, 8.0)

RIBBON_ENTRANCE = Span(7.4, 9.0)
TIE = Span(8.7, 11.2)
BURST = Span(TIE.end, 12.6)

MESSAGE_REVEAL = Span(11.4, 12.4)
MESSAGE_END = Span(17.8, 18.4)
PETALS_RETURN = Span(MESSAGE_END.start, 19.4)

SHEDDING = Span(15.6, 17.4)
UNTIE = Span(16.8, 18.2)
STEM_RETREAT = Span(UNTIE.start, 18.4)
RIBBON_FALL = Span(MESSAGE_END.start, 19.7)
DUSK = Span(17.4, DURATION)


def time_from_still(time: float) -> float:
    """Zero in the still, so that everything that oscillates is at rest there."""
    return time - STILL_TIME
