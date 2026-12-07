import csv


class SuspensionAnalyzer:
    """Použije zvolený filtr a spočítá základní výsledky."""

    def __init__(self, data_filter):
        self._filter = data_filter

    def analyze(self, samples):
        if not samples:
            raise ValueError("Analýza vyžaduje alespoň jeden vzorek")

        times = []
        v = []
        p = []
        m = []
        changes = 0

        for index, sample in enumerate(samples):
            times.append(sample.time_ms)
            v.append(sample.v)
            p.append(sample.p)
            m.append(sample.m)
            if index > 0:
                previous = samples[index - 1]
                if sample.time_ms < previous.time_ms:
                    raise ValueError("Vzorky musí být seřazené podle času")
                if sample.m != previous.m:
                    changes += 1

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

        return {
            "times_ms": times,
            "channels": channels,
            "summary": {
                "samples": len(samples),
                "duration_s": (times[-1] - times[0]) / 1000,
                "motor_change_count": changes,
                "channels": statistics,
            },
        }


def save_csv(report, samples_file="samples.csv", summary_file="summary.csv"):
    """Uloží vzorky a statistiky do dvou obyčejných tabulek."""
    channels = report["channels"]
    with open(samples_file, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["time_ms", "V_raw", "V_filtered", "P_raw", "P_filtered", "M"])
        for index, time in enumerate(report["times_ms"]):
            writer.writerow([
                time,
                channels["V"]["raw"][index], channels["V"]["processed"][index],
                channels["P"]["raw"][index], channels["P"]["processed"][index],
                channels["M"]["raw"][index],
            ])

    with open(summary_file, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["channel", "min", "max", "mean"])
        for name, stats in report["summary"]["channels"].items():
            writer.writerow([name, stats["min"], stats["max"], stats["mean"]])
