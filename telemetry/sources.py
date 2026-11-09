from abc import ABC, abstractmethod
from dataclasses import dataclass
from math import isfinite, sin
from pathlib import Path
import re


@dataclass(frozen=True)
class TelemetrySample:
    time_ms: int
    v: float
    p: float
    m: int


class SensorDataSource(ABC):
    @abstractmethod
    def load(self) -> list[TelemetrySample]:
        """Vrátí vzorky s časem od začátku záznamu."""


class NrfLogReader(SensorDataSource):
    _notification = re.compile(
        r"^I\t(\d{2}):(\d{2}):(\d{2})\.(\d{3})\tNotification received from "
    )
    _payload = re.compile(r'"V:([^\s"]+) P:([^\s"]+) M:([+-]?\d+)"')

    def __init__(self, path: Path):
        self.path = path

    def load(self) -> list[TelemetrySample]:
        samples = []
        first = previous = None
        day_offset = 0
        with self.path.open(encoding="utf-8-sig") as log:
            for line_number, line in enumerate(log, 1):
                notification = self._notification.match(line)
                if not notification:
                    continue
                payload = self._payload.search(line)
                if not payload:
                    if '"V:' in line:
                        raise ValueError(f"Neplatná telemetrie na řádku {line_number}")
                    continue

                hours, minutes, seconds, milliseconds = map(int, notification.groups())
                clock = ((hours * 60 + minutes) * 60 + seconds) * 1000 + milliseconds
                v, p = map(float, payload.groups()[:2])
                if hours >= 24 or minutes >= 60 or seconds >= 60 or not all(map(isfinite, (v, p))):
                    raise ValueError(f"Neplatný čas nebo hodnota na řádku {line_number}")
                if previous is not None and clock < previous:
                    # Výrazný pokles času značí přechod přes půlnoc.
                    if previous - clock <= 43_200_000:
                        raise ValueError(f"Čas jde zpět na řádku {line_number}")
                    day_offset += 86_400_000
                previous = clock
                absolute_time = clock + day_offset
                if first is None:
                    first = absolute_time
                samples.append(TelemetrySample(absolute_time - first, v, p, int(payload[3])))

        if not samples:
            raise ValueError(f"V souboru {self.path} nebyla nalezena telemetrie V/P/M")
        return samples


class MockDataGenerator(SensorDataSource):
    def load(self) -> list[TelemetrySample]:
        return [
            TelemetrySample(i * 500, abs(sin(i / 5)), 10 * sin(i / 12), 12 + i // 8 % 4)
            for i in range(120)
        ]
