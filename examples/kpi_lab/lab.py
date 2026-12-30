"""Pure in-memory teaching model; no networking, credentials or production writes."""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Mapping


class Phase(Enum):
    EARLY = "EARLY"
    FULL = "FULL"


def aligned_utc(ts: datetime, minutes: int) -> bool:
    return (
        ts.tzinfo is not None
        and ts.utcoffset() == timedelta(0)
        and ts.second == ts.microsecond == 0
        and (ts.hour * 60 + ts.minute) % minutes == 0
    )


@dataclass(frozen=True)
class Counters:
    attempts: int = 0
    answers: int = 0
    delay_sum_ms: int = 0
    delay_samples: int = 0

    def __post_init__(self):
        values = (self.attempts, self.answers, self.delay_sum_ms, self.delay_samples)
        if any(type(value) is not int or value < 0 for value in values):
            raise ValueError("counters must be nonnegative integers")
        if self.answers > self.attempts:
            raise ValueError("answers cannot exceed attempts")
        if not self.delay_samples and self.delay_sum_ms:
            raise ValueError("delay sum requires samples")

    def __add__(self, other):
        return Counters(
            self.attempts + other.attempts,
            self.answers + other.answers,
            self.delay_sum_ms + other.delay_sum_ms,
            self.delay_samples + other.delay_samples,
        )

    @property
    def asr_percent(self):
        return 100 * self.answers / self.attempts if self.attempts else None

    @property
    def mean_delay_ms(self):
        return self.delay_sum_ms / self.delay_samples if self.delay_samples else None


@dataclass(frozen=True)
class Minute:
    timestamp: datetime
    group: str
    counters: Counters


@dataclass(frozen=True)
class Receipt:
    """Synthetic sealed coverage, separate from rows (which may be empty)."""

    hour: datetime
    phase: Phase
    expected_sources: frozenset[str]
    proven_sources: frozenset[str]
    rows: tuple[Minute, ...]

    def __post_init__(self):
        if not aligned_utc(self.hour, 60):
            raise ValueError("hour must be UTC-aligned")
        if not isinstance(self.phase, Phase):
            raise ValueError("unknown phase")
        if not self.expected_sources or self.expected_sources != self.proven_sources:
            raise ValueError("coverage is not certified")
        # A fictional early envelope; production window is metric-specific.
        end = self.hour + timedelta(minutes=30 if self.phase is Phase.EARLY else 60)
        keys = set()
        for row in self.rows:
            if not aligned_utc(row.timestamp, 1) or not self.hour <= row.timestamp < end:
                raise ValueError("row outside sealed scope")
            key = (row.timestamp, row.group)
            if key in keys:
                raise ValueError("duplicate native identity")
            keys.add(key)


def select_receipt(receipts: tuple[Receipt, ...], hour: datetime) -> Receipt | None:
    """Choose one phase globally, before any group filter."""
    matching = [r for r in receipts if r.hour == hour]
    selected = {}
    for r in matching:
        if r.phase in selected:
            raise ValueError("ambiguous receipt identity")
        selected[r.phase] = r
    return selected.get(Phase.FULL) or selected.get(Phase.EARLY)


def counters_for(receipt: Receipt, group: str | None = None) -> Counters:
    total = Counters()
    for row in receipt.rows:
        if group is None or group == row.group:
            total += row.counters
    return total


def six_hour_rollup(receipts: tuple[Receipt, ...], start: datetime,
                    group: str | None = None) -> Counters | None:
    """No rollup unless six consecutive full receipts exist.

    None means incomplete coverage; a Counters() result is a certified empty
    sum for this fictional population. No storage or publication is attempted.
    """
    if not aligned_utc(start, 360):
        raise ValueError("six-hour start must be UTC-aligned")
    total = Counters()
    for offset in range(6):
        receipt = select_receipt(receipts, start + timedelta(hours=offset))
        if receipt is None or receipt.phase is not Phase.FULL:
            return None
        total += counters_for(receipt, group)
    return total


class RepairAction(Enum):
    REUSE = "REUSE"
    MISSING_ONLY = "MISSING_ONLY"
    CONFLICT = "CONFLICT"
    QUARANTINE = "QUARANTINE"
    UNPROVEN = "UNPROVEN"


@dataclass(frozen=True)
class RecoveryPlan:
    action: RepairAction
    missing: tuple[str, ...] = ()


def plan_recovery(expected: Mapping[str, int | float],
                  observed: Mapping[str, int | float], *,
                  source_certified: bool,
                  unresolved_send: bool = False) -> RecoveryPlan:
    """Read-only classification of an exact, fictional target population.

    Type matters: integer 5 is not a float 5.0. Unknown observed fields or
    differing values are conflicts; the model refuses any mixed repair.
    Unresolved send intent takes precedence over missing-only admission.
    """
    if unresolved_send:
        return RecoveryPlan(RepairAction.QUARANTINE)
    if not source_certified:
        return RecoveryPlan(RepairAction.UNPROVEN)
    if any(key not in expected or type(value) is not type(expected[key])
           or value != expected[key] for key, value in observed.items()):
        return RecoveryPlan(RepairAction.CONFLICT)
    missing = tuple(sorted(expected.keys() - observed.keys()))
    if missing:
        return RecoveryPlan(RepairAction.MISSING_ONLY, missing)
    return RecoveryPlan(RepairAction.REUSE)


def demo_receipts():
    start = datetime(2030, 1, 1, tzinfo=timezone.utc)
    sources = frozenset({"Source-A", "Source-B"})
    rows = (
        Minute(start, "Group-A", Counters(10, 9, 900, 9)),
        Minute(start + timedelta(minutes=35), "Group-A", Counters(100, 10, 2000, 10)),
    )
    early = Receipt(start, Phase.EARLY, sources, sources, rows[:1])
    full = Receipt(start, Phase.FULL, sources, sources, rows)
    # The five other fictional hours have proven zero eligible events.
    remaining = tuple(
        Receipt(start + timedelta(hours=i), Phase.FULL, sources, sources, ())
        for i in range(1, 6)
    )
    return start, early, full, remaining


def main():
    start, early, full, rest = demo_receipts()
    selected = select_receipt((early, full), start)
    assert selected is not None
    print("SYNTHETIC KPI LAB — no live data or external services")
    print(f"Authoritative phase: {selected.phase.value}")
    total = six_hour_rollup((early, full, *rest), start)
    assert total is not None
    print(f"Six-hour attempts={total.attempts}, answers={total.answers}, ASR={total.asr_percent:.2f}%")
    print(f"Weighted mean delay={total.mean_delay_ms:.2f} ms")
    incomplete = six_hour_rollup((early, full, *rest[:-1]), start)
    print("Missing contributor:", "UNAVAILABLE (not zero)" if incomplete is None else incomplete)
    for label, observed, waiting in (
        ("Complete", {"attempts": 110, "answers": 19}, False),
        ("One absent field", {"attempts": 110}, False),
        ("Wrong physical type", {"attempts": 110.0}, False),
        ("Unresolved send", {"attempts": 110}, True),
    ):
        result = plan_recovery({"attempts": 110, "answers": 19}, observed,
                               source_certified=True, unresolved_send=waiting)
        print(f"{label}: {result.action.value}" + (f" {result.missing}" if result.missing else ""))


if __name__ == "__main__":
    main()
