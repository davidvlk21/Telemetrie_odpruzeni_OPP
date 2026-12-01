from statistics import median


class TelemetryChannel:
    """Původní a zpracované hodnoty jednoho signálu."""

    def __init__(self, name, raw, processed):
        self.name = name
        self.raw = tuple(raw)
        self.processed = tuple(processed)

    def statistics(self):
        return {
            "min": min(self.processed),
            "max": max(self.processed),
            "mean": sum(self.processed) / len(self.processed),
        }


class MotorChange:
    def __init__(self, time_ms, previous, target):
        self.time_ms = time_ms
        self.previous = previous
        self.target = target


class AnalysisReport:
    def __init__(self, times_ms, channels, motor_changes, median_interval_ms):
        self.times_ms = tuple(times_ms)
        self.channels = tuple(channels)
        self.motor_changes = tuple(motor_changes)
        self.median_interval_ms = median_interval_ms

    def summary(self):
        channel_stats = {}
        for channel in self.channels:
            channel_stats[channel.name] = channel.statistics()

        return {
            "samples": len(self.times_ms),
            "duration_s": (self.times_ms[-1] - self.times_ms[0]) / 1000,
            "median_interval_ms": self.median_interval_ms,
            "motor_change_count": len(self.motor_changes),
            "channels": channel_stats,
        }


class SuspensionAnalyzer:
    def __init__(self, data_filter):
        self._filter = data_filter

    def analyze(self, samples):
        if not samples:
            raise ValueError("Analýza vyžaduje alespoň jeden vzorek")

        times = []
        v = []
        p = []
        m = []
        intervals = []
        changes = []

        for index, sample in enumerate(samples):
            times.append(sample.time_ms)
            v.append(sample.v)
            p.append(sample.p)
            m.append(sample.m)

            if index > 0:
                previous = samples[index - 1]
                interval = sample.time_ms - previous.time_ms
                if interval < 0:
                    raise ValueError("Vzorky musí být seřazené podle času")
                intervals.append(interval)
                if sample.m != previous.m:
                    changes.append(MotorChange(sample.time_ms, previous.m, sample.m))

        # Stejné volání apply funguje pro oba druhy filtru (polymorfismus).
        channels = [
            TelemetryChannel("V", v, self._filter.apply(v)),
            TelemetryChannel("P", p, self._filter.apply(p)),
            TelemetryChannel("M", m, m),
        ]
        median_interval = None
        if intervals:
            median_interval = median(intervals)
        return AnalysisReport(times, channels, changes, median_interval)
