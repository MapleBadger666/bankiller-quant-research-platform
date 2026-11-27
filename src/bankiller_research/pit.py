"""Point-in-time alignment for the public synthetic fixture."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from math import isfinite


def utc_instant(stamp: datetime) -> datetime:
    """Resolve a valid aware datetime to UTC, honoring its fold value."""
    if not isinstance(stamp, datetime) or (offset := stamp.utcoffset()) is None:
        raise ValueError("expected timezone-aware timestamps")
    instant = stamp.astimezone(timezone.utc).replace(fold=0)
    local = instant.astimezone(stamp.tzinfo)
    if local.utcoffset() != offset or local.fold != stamp.fold:
        raise ValueError("nonexistent local timestamp or invalid fold")
    return instant


@dataclass(frozen=True)
class Observation:
    asset: str
    observed_at: datetime = field(compare=False)
    available_at: datetime = field(compare=False)
    vintage: int
    close: float
    observed_at_utc: datetime = field(init=False, repr=False)
    available_at_utc: datetime = field(init=False, repr=False)

    def __post_init__(self):
        observed = utc_instant(self.observed_at)
        available = utc_instant(self.available_at)
        if available < observed:
            raise ValueError("availability precedes observation")
        if (type(self.vintage) is not int or self.vintage < 1
                or not isfinite(self.close) or self.close <= 0):
            raise ValueError("expected a positive integer vintage and finite positive close")
        object.__setattr__(self, "observed_at_utc", observed)
        object.__setattr__(self, "available_at_utc", available)

    @property
    def event_key(self) -> tuple[str, datetime]:
        return self.asset, self.observed_at_utc


@dataclass(frozen=True)
class ForwardLabel:
    """A return whose event and publication timestamps are emitted in UTC."""
    end_observed_at: datetime
    available_at: datetime
    value: float


def as_of(observations, decision_at: datetime) -> dict[tuple[str, datetime], Observation]:
    """Select the highest visible vintage per event, ordered by asset and UTC event time."""
    cutoff = utc_instant(decision_at)
    visible = {}
    seen = set()
    for row in observations:
        if row.available_at_utc > cutoff or row.observed_at_utc > cutoff:
            continue
        key = row.event_key
        identity = (key, row.vintage)
        if identity in seen:
            raise ValueError("duplicate visible observation vintage")
        seen.add(identity)
        old = visible.get(key)
        if old is None or row.vintage > old.vintage:
            visible[key] = row
    return dict(sorted(visible.items()))


def forward_label(observations, start: Observation, decision_at: datetime,
                  end_observed_at: datetime, evaluate_at: datetime) -> ForwardLabel | None:
    """Return the outcome published by the evaluation cutoff, if available."""
    return _label_as_of(observations, start, decision_at, end_observed_at, evaluate_at)


def training_label(observations, start: Observation, decision_at: datetime,
                   end_observed_at: datetime, training_cutoff: datetime) -> ForwardLabel | None:
    """Return only an outcome that had matured by the training cutoff."""
    return _label_as_of(observations, start, decision_at, end_observed_at, training_cutoff)


def _label_as_of(observations, start: Observation, decision_at: datetime,
                 end_observed_at: datetime, label_cutoff: datetime) -> ForwardLabel | None:
    decision = utc_instant(decision_at)
    endpoint = utc_instant(end_observed_at)
    cutoff = utc_instant(label_cutoff)
    if not start.available_at_utc <= decision < endpoint:
        raise ValueError("expected visible start and future endpoint")
    rows = tuple(observations)
    if as_of(rows, decision).get(start.event_key) != start:
        raise ValueError("start must match the selected decision vintage")
    if cutoff < endpoint:
        return None
    end = as_of(rows, cutoff).get((start.asset, endpoint))
    if end is None:
        return None
    return ForwardLabel(end.observed_at_utc, end.available_at_utc, end.close / start.close - 1.0)
