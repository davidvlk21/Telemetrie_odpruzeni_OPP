import csv
import json


class ReportExporter:
    def export(self, report, directory):
        raise NotImplementedError("Potomek musí implementovat export")


class JsonExporter(ReportExporter):
    def export(self, report, directory):
        result = report.summary()
        changes = []
        for change in report.motor_changes:
            changes.append({
                "time_ms": change.time_ms,
                "previous": change.previous,
                "target": change.target,
            })
        result["motor_changes"] = changes

        with open(directory / "report.json", "w", encoding="utf-8") as file:
            json.dump(result, file, indent=2, allow_nan=False)
            file.write("\n")


class CsvExporter(ReportExporter):
    def export(self, report, directory):
        v, p, m = report.channels
        with open(directory / "samples.csv", "w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["time_ms", "V_raw", "V_filtered", "P_raw", "P_filtered", "M"])
            for index in range(len(report.times_ms)):
                writer.writerow([
                    report.times_ms[index],
                    v.raw[index], v.processed[index],
                    p.raw[index], p.processed[index],
                    m.raw[index],
                ])

        with open(directory / "summary.csv", "w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["channel", "min", "max", "mean"])
            for channel in report.channels:
                stats = channel.statistics()
                writer.writerow([channel.name, stats["min"], stats["max"], stats["mean"]])
