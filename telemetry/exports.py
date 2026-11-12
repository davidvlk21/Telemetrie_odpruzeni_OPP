from abc import ABC, abstractmethod
import csv
from dataclasses import asdict
import json
from pathlib import Path

from .analysis import AnalysisReport


class ReportExporter(ABC):
    @abstractmethod
    def export(self, report: AnalysisReport, directory: Path) -> None:
        """Uloží výsledek do existující výstupní složky."""


class JsonExporter(ReportExporter):
    def export(self, report: AnalysisReport, directory: Path) -> None:
        result = report.summary()
        result["motor_changes"] = [asdict(change) for change in report.motor_changes]
        (directory / "report.json").write_text(
            json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8"
        )


class CsvExporter(ReportExporter):
    def export(self, report: AnalysisReport, directory: Path) -> None:
        v, p, m = report.channels
        with (directory / "samples.csv").open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["time_ms", "V_raw", "V_filtered", "P_raw", "P_filtered", "M"])
            writer.writerows(zip(report.times_ms, v.raw, v.processed, p.raw, p.processed, m.raw))

        with (directory / "summary.csv").open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["channel", "min", "max", "mean"])
            for channel in report.channels:
                stats = channel.statistics()
                writer.writerow([channel.name, stats["min"], stats["max"], stats["mean"]])
