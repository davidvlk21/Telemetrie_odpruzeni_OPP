from abc import ABC, abstractmethod
from collections import deque
from collections.abc import Sequence


class DataFilter(ABC):
    @abstractmethod
    def apply(self, values: Sequence[float]) -> list[float]:
        """Vrátí časovou řadu se stejným počtem vzorků."""


class PassThroughFilter(DataFilter):
    def apply(self, values: Sequence[float]) -> list[float]:
        return list(values)


class MovingAverageFilter(DataFilter):
    def __init__(self, window: int):
        if window < 1:
            raise ValueError("Velikost okna musí být alespoň 1")
        self._window = window

    def apply(self, values: Sequence[float]) -> list[float]:
        result = []
        recent: deque[float] = deque()
        total = 0.0
        for value in values:
            recent.append(value)
            total += value
            if len(recent) > self._window:
                total -= recent.popleft()
            # Na začátku řady průměrujeme pouze dostupné vzorky.
            result.append(total / len(recent))
        return result
