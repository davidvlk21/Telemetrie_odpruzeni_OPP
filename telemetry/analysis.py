from dataclasses import dataclass
from statistics import mean, median

from .filters import DataFilter
from .sources import TelemetrySample


@dataclass(frozen=True)
class TelemetryChannel:
    name: str
    raw: tuple[float, ...]
    processed: tuple[float, ...]

    def statistics(self) -> dict[str, float]:
        return {
            "min": min(self.processed),
            "max": max(self.processed),
            "mean": mean(self.processed),
        }


@dataclass(frozen=True)
class MotorChange:
    time_ms: int
    previous: int
    target: int


@dataclass(frozen=True)
class AnalysisReport:
    times_ms: tuple[int, ...]
    channels: tuple[TelemetryChannel, ...]
    motor_changes: tuple[MotorChange, ...]
    median_interval_ms: float | None

    def summary(self) -> dict:
        return {
            "samples": len(self.times_ms),
            "duration_s": (self.times_ms[-1] - self.times_ms[0]) / 1000,
            "median_interval_ms": self.median_interval_ms,
            "motor_change_count": len(self.motor_changes),
            "channels": {channel.name: channel.statistics() for channel in self.channels},
        }


class SuspensionAnalyzer:
    def __init__(self, data_filter: DataFilter):
        self._filter = data_filter

    def analyze(self, samples: list[TelemetrySample]) -> AnalysisReport:
        if not samples:
            raise ValueError("Analýza vyžaduje alespoň jeden vzorek")

        times = tuple(sample.time_ms for sample in samples)
        intervals = [end - start for start, end in zip(times, times[1:])]
        if any(interval < 0 for interval in intervals):
            raise ValueError("Vzorky musí být seřazené podle času")

        v = tuple(sample.v for sample in samples)
        p = tuple(sample.p for sample in samples)
        m = tuple(sample.m for sample in samples)
        # Povel motoru je diskrétní. Filtrace by vytvořila neexistující mezihodnoty.
        channels = (
            TelemetryChannel("V", v, tuple(self._filter.apply(v))),
            TelemetryChannel("P", p, tuple(self._filter.apply(p))),
            TelemetryChannel("M", m, m),
        )
        changes = tuple(
            MotorChange(time, previous, target)
            for time, previous, target in zip(times[1:], m, m[1:])
            if previous != target
        )
        return AnalysisReport(times, channels, changes, median(intervals) if intervals else None)
