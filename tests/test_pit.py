from datetime import datetime

import pytest

from examples.pit_fixture import at, fixture
from bankiller_research.pit import Observation, as_of, forward_label


def test_late_arrival_and_vintage_boundaries():
    rows = fixture()
    original = ("ALPHA", at(5, 16))
    late = ("BETA", at(5, 16))
    assert not as_of(rows, at(5, 16))
    assert late not in as_of(rows, at(6, 12))
    assert as_of(rows, at(6, 13))[late].close == 200
    assert as_of(rows, at(7, 11))[original].vintage == 1
    assert as_of(rows, at(7, 12))[original].vintage == 2


def test_future_observation_and_revision_cannot_change_past_features():
    rows = fixture()
    decision = at(6, 12)
    past = as_of(rows[:1], decision)
    assert as_of(reversed(rows), decision) == past
    start = past[("ALPHA", at(5, 16))]
    assert forward_label(rows, start, decision, at(8, 16), at(9, 8)) is None
    label = forward_label(rows, start, decision, at(8, 16), at(9, 9))
    assert label.value == pytest.approx(0.10)
    assert label.available_at == at(9, 9)
    assert ("ALPHA", label.end_observed_at) not in past


def test_rejects_invalid_times_and_vintages():
    with pytest.raises(ValueError, match="availability precedes"):
        Observation("ALPHA", at(5, 16), at(5, 15), 1, 100)
    with pytest.raises(ValueError, match="timezone-aware"):
        as_of(fixture(), datetime(2026, 1, 5))
    rows = fixture()
    with pytest.raises(ValueError, match="duplicate"):
        as_of(rows + rows[:1], at(6, 12))


def test_stale_vintage_cannot_replace_a_newer_visible_vintage():
    event = at(5, 16)
    first = Observation("ALPHA", event, at(6, 13), 1, 100)
    second = Observation("ALPHA", event, at(6, 12), 2, 105)
    rows = [second, first]
    assert as_of(rows, at(6, 14))[("ALPHA", event)] == second
    with pytest.raises(ValueError, match="selected decision vintage"):
        forward_label(rows, first, at(6, 14), at(8, 16), at(9, 9))
