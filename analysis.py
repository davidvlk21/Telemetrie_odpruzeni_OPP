import csv
import json
from statistics import median


class SuspensionAnalyzer:
    """Spočítá statistiky a vrátí výsledky v obyčejném slovníku."""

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
                    changes.append({
                        "time_ms": sample.time_ms,
                        "previous": previous.m,
                        "target": sample.m,
                    })

        # Stejné volání apply používá základní i vyhlazovací filtr.
        channels = {
            "V": {"raw": v, "processed": self._filter.apply(v)},
            "P": {"raw": p, "processed": self._filter.apply(p)},
            "M": {"raw": m, "processed": m},
        }
        statistics = {}
        for name, channel in channels.items():
            values = channel["processed"]
            statistics[name] = {
                "min": min(values),
                "max": max(values),
                "mean": sum(values) / len(values),
            }

        median_interval = None
        if intervals:
            median_interval = median(intervals)
        summary = {
            "samples": len(samples),
            "duration_s": (times[-1] - times[0]) / 1000,
            "median_interval_ms": median_interval,
            "motor_change_count": len(changes),
            "channels": statistics,
        }
        return {
            "times_ms": times,
            "channels": channels,
            "motor_changes": changes,
            "summary": summary,
        }


def save_json(report, directory):
    result = report["summary"].copy()
    result["motor_changes"] = report["motor_changes"]
    with open(directory / "report.json", "w", encoding="utf-8") as file:
        json.dump(result, file, indent=2, allow_nan=False)
        file.write("\n")


def save_csv(report, directory):
    channels = report["channels"]
    with open(directory / "samples.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["time_ms", "V_raw", "V_filtered", "P_raw", "P_filtered", "M"])
        for index, time in enumerate(report["times_ms"]):
            writer.writerow([
                time,
                channels["V"]["raw"][index], channels["V"]["processed"][index],
                channels["P"]["raw"][index], channels["P"]["processed"][index],
                channels["M"]["raw"][index],
            ])

    with open(directory / "summary.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["channel", "min", "max", "mean"])
        for name, stats in report["summary"]["channels"].items():
            writer.writerow([name, stats["min"], stats["max"], stats["mean"]])
