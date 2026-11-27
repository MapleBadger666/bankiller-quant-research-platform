from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest

from bankiller_research.pit import Observation, as_of, forward_label, training_label


UTC = timezone.utc
VANCOUVER = ZoneInfo("America/Vancouver")
PDT = timezone(timedelta(hours=-7))


def fall_back(minute, fold):
    return datetime(2025, 11, 2, 1, minute, tzinfo=VANCOUVER, fold=fold)


def test_fallback_cannot_expose_a_late_record_or_revision():
    before = fall_back(45, 0)
    release = fall_back(15, 1)
    event = datetime(2025, 11, 2, 0, 30, tzinfo=VANCOUVER)
    original = Observation("FIR", event, event, 1, 80)
    revised = Observation("FIR", event, release, 3, 120)
    late_asset = Observation("CEDAR", fall_back(10, 1), release, 1, 90)
    rows = [late_asset, revised, original]
    assert before.astimezone(UTC).hour == 8 and release.astimezone(UTC).hour == 9
    assert (release.astimezone(UTC) - before.astimezone(UTC)).total_seconds() == 1800
    assert as_of(rows, before) == as_of(reversed(rows), before.astimezone(UTC)) == {
        ("FIR", event.astimezone(UTC)): original,
    }
    visible = as_of(rows, release)
    assert visible == {late_asset.event_key: late_asset, revised.event_key: revised}


def test_fallback_wall_clock_has_two_sorted_event_keys_and_distinct_assets():
    early, late = fall_back(10, 0), fall_back(10, 1)
    early_row = Observation("CEDAR", early, early, 1, 10)
    late_row = Observation("CEDAR", late, late, 1, 11)
    other_asset = Observation("FIR", late, late, 1, 20)
    snapshot = as_of([other_asset, late_row, early_row], late)
    assert list(snapshot) == [
        ("CEDAR", datetime(2025, 11, 2, 8, 10, tzinfo=UTC)),
        ("CEDAR", datetime(2025, 11, 2, 9, 10, tzinfo=UTC)),
        ("FIR", datetime(2025, 11, 2, 9, 10, tzinfo=UTC)),
    ]
    assert list(snapshot.values()) == [early_row, late_row, other_asset]
    assert snapshot[early_row.event_key].observed_at.fold == 0
    assert snapshot[late_row.event_key].observed_at.fold == 1
    assert snapshot[late_row.event_key].observed_at.tzinfo is VANCOUVER


def test_equivalent_timezones_share_identity_and_cannot_duplicate_a_vintage():
    first = fall_back(10, 0)
    same = first.astimezone(UTC)
    local = Observation("CEDAR", first, first, 1, 10)
    utc = Observation("CEDAR", same, same, 1, 10)
    fixed = Observation("CEDAR", first.astimezone(PDT), same, 1, 10)
    assert local == utc == fixed
    assert local.event_key == utc.event_key == fixed.event_key
    with pytest.raises(ValueError, match="duplicate visible"):
        as_of([local, utc], same)
    with pytest.raises(ValueError, match="duplicate visible"):
        as_of([local, fixed], first)


def test_availability_order_uses_utc_even_inside_the_repeated_hour():
    Observation("CEDAR", fall_back(45, 0), fall_back(15, 1), 1, 10)
    with pytest.raises(ValueError, match="availability precedes"):
        Observation("CEDAR", fall_back(15, 1), fall_back(45, 0), 1, 10)


@pytest.mark.parametrize("fold", [0, 1])
def test_nonexistent_spring_forward_is_rejected_at_each_entry(fold):
    gap = datetime(2025, 3, 9, 2, 30, tzinfo=VANCOUVER, fold=fold)
    event = datetime(2025, 3, 9, 0, 30, tzinfo=VANCOUVER)
    end = event.astimezone(UTC) + timedelta(days=1)
    start = Observation("CEDAR", event, event, 1, 10)
    with pytest.raises(ValueError, match="nonexistent local timestamp"):
        Observation("CEDAR", gap, gap, 1, 10)
    with pytest.raises(ValueError, match="nonexistent local timestamp"):
        Observation("CEDAR", event, gap, 1, 10)
    with pytest.raises(ValueError, match="nonexistent local timestamp"):
        as_of([start], gap)
    for label_at in (forward_label, training_label):
        for timeline in [(gap, end, end), (event, gap, end), (event, end, gap)]:
            with pytest.raises(ValueError, match="nonexistent local timestamp"):
                label_at([start], start, *timeline)


def test_naive_timestamps_are_rejected_at_each_entry():
    naive = datetime(2025, 2, 20)
    event = naive.replace(tzinfo=UTC)
    end = event + timedelta(days=1)
    start = Observation("FIR", event, event, 1, 80)
    with pytest.raises(ValueError, match="timezone-aware"):
        Observation("FIR", naive, event, 1, 80)
    with pytest.raises(ValueError, match="timezone-aware"):
        Observation("FIR", event, naive, 1, 80)
    with pytest.raises(ValueError, match="timezone-aware"):
        as_of([start], naive)
    for label_at in (forward_label, training_label):
        for timeline in [(naive, end, end), (event, naive, end), (event, end, naive)]:
            with pytest.raises(ValueError, match="timezone-aware"):
                label_at([start], start, *timeline)


def test_invalid_fold_outside_repeated_hour_is_rejected():
    invalid = datetime(2025, 3, 9, 12, tzinfo=VANCOUVER, fold=1)
    with pytest.raises(ValueError, match="invalid fold"):
        as_of([], invalid)


def test_cutoff_is_inclusive_and_older_out_of_order_vintage_stays_stale():
    event = datetime(2025, 7, 6, 10, tzinfo=UTC)
    cutoff = event + timedelta(hours=4)
    higher = Observation("FIR", event, cutoff, 3, 120)
    older = Observation("FIR", event, cutoff + timedelta(microseconds=1), 1, 80)
    original = Observation("FIR", event, event, 2, 90)
    rows = [older, original, higher]
    assert as_of(rows, cutoff - timedelta(microseconds=1))[original.event_key] == original
    assert as_of(rows, cutoff.astimezone(PDT))[original.event_key] == higher
    assert as_of(iter(rows), older.available_at)[original.event_key] == higher


def test_training_and_evaluation_select_only_mature_vintages_at_their_own_cutoffs():
    start_at = datetime(2025, 11, 1, 15, tzinfo=UTC)
    decision = fall_back(45, 0)
    endpoint = fall_back(10, 1)
    published = fall_back(15, 1)
    corrected = fall_back(20, 1)
    start = Observation("CEDAR", start_at, start_at, 1, 80)
    start_late = Observation("CEDAR", start_at, published, 3, 160)
    first_end = Observation("CEDAR", endpoint, published, 1, 100)
    final_end = Observation("CEDAR", endpoint, corrected, 2, 104)
    rows = [final_end, start_late, first_end, start]
    for label_at in (forward_label, training_label):
        assert label_at(rows, start, decision, endpoint, decision) is None
        assert label_at(rows, start, decision, endpoint, endpoint) is None
        assert label_at(rows, start, decision, endpoint, published.astimezone(UTC) - timedelta(microseconds=1)) is None
        assert label_at(rows, start, decision, endpoint, published).value == pytest.approx(.25)
        with pytest.raises(ValueError, match="visible start"):
            label_at(rows, start_late, decision, endpoint, corrected)
    trained = training_label(iter(rows), start, decision, endpoint, published)
    evaluated = forward_label(iter(rows), start, decision.astimezone(PDT), endpoint.astimezone(UTC), corrected)
    assert trained.value == pytest.approx(.25)
    assert trained.available_at == published.astimezone(UTC)
    assert evaluated.value == pytest.approx(.30)
    assert evaluated.available_at == corrected.astimezone(UTC)
    assert evaluated.end_observed_at == endpoint.astimezone(UTC)
    assert as_of(rows, decision)[start.event_key] == start


def test_label_start_accepts_equivalent_offset_and_requires_matching_content():
    begin = fall_back(10, 0)
    end = fall_back(5, 1)
    equivalent = begin.astimezone(UTC)
    start = Observation("FIR", begin, begin, 1, 10)
    other_offset = Observation("FIR", equivalent, equivalent, 1, 10)
    different_price = Observation("FIR", equivalent, equivalent, 1, 11)
    result = Observation("FIR", end, end, 1, 12)
    rows = [result, start]
    assert forward_label(rows, other_offset, equivalent, end, end).value == pytest.approx(.20)
    with pytest.raises(ValueError, match="selected decision vintage"):
        training_label(rows, different_price, equivalent, end, end)
    with pytest.raises(ValueError, match="future endpoint"):
        forward_label(rows, start, equivalent, begin, end)


@pytest.mark.parametrize("vintage", [True, 1.5])
def test_vintage_requires_a_positive_integer(vintage):
    event = datetime(2025, 7, 6, 10, tzinfo=UTC)
    with pytest.raises(ValueError, match="integer vintage"):
        Observation("FIR", event, event, vintage, 80)
