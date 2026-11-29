from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class Growth:
    start_value: int
    end_value: int
    start_at: datetime
    end_at: datetime

    @property
    def absolute(self) -> int:
        return self.end_value - self.start_value

    @property
    def percent(self) -> float | None:
        return self.absolute / self.start_value * 100 if self.start_value else None

    @property
    def days(self) -> float:
        return (self.end_at - self.start_at).total_seconds() / 86400

    @property
    def per_day(self) -> float | None:
        return self.absolute / self.days if self.days > 0 else None


def calculate_growth(snapshots, field):
    known = sorted((s for s in snapshots if getattr(s, field) is not None),
                   key=lambda s: (s.recorded_at, s.snapshot_id))
    if len(known) < 2 or known[0].recorded_at == known[-1].recorded_at:
        return None
    first, last = known[0], known[-1]
    return Growth(getattr(first, field), getattr(last, field), first.recorded_at, last.recorded_at)
