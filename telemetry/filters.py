class DataFilter:
    """Základní filtr vrací kopii původních hodnot."""

    def apply(self, values):
        return list(values)


class PassThroughFilter(DataFilter):
    pass


class MovingAverageFilter(DataFilter):
    def __init__(self, window):
        if window < 1:
            raise ValueError("Velikost okna musí být alespoň 1")
        self._window = window

    def apply(self, values):
        result = []
        for index in range(len(values)):
            # Výřez seznamu obsahuje nejvýše posledních N vzorků.
            start = max(0, index - self._window + 1)
            window = values[start:index + 1]
            result.append(sum(window) / len(window))
        return result
