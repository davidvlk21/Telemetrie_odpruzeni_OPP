import argparse
from pathlib import Path

from telemetry.analysis import SuspensionAnalyzer
from telemetry.exports import CsvExporter, JsonExporter
from telemetry.filters import MovingAverageFilter, PassThroughFilter
from telemetry.plots import save_plot
from telemetry.sources import MockDataGenerator, NrfLogReader


def main(argv=None):
    parser = argparse.ArgumentParser(description="Analýza BLE telemetrie odpružení")
    source_args = parser.add_mutually_exclusive_group(required=True)
    source_args.add_argument("--input", type=Path, help="TXT export z nRF Connect")
    source_args.add_argument("--demo", action="store_true", help="Simulovaná data")
    parser.add_argument("--filter", choices=["moving-average", "none"], default="moving-average")
    parser.add_argument("--window", type=int, default=5, help="Velikost okna ve vzorcích")
    parser.add_argument("--export", choices=["json", "csv", "both"], default="both")
    parser.add_argument("--output", type=Path, default=Path("output"))
    args = parser.parse_args(argv)

    try:
        if args.demo:
            source = MockDataGenerator()
        else:
            source = NrfLogReader(args.input)

        if args.filter == "moving-average":
            data_filter = MovingAverageFilter(args.window)
        else:
            data_filter = PassThroughFilter()

        report = SuspensionAnalyzer(data_filter).analyze(source.load())
        args.output.mkdir(parents=True, exist_ok=True)
        exporters = []
        if args.export in ("json", "both"):
            exporters.append(JsonExporter())
        if args.export in ("csv", "both"):
            exporters.append(CsvExporter())
        for exporter in exporters:
            exporter.export(report, args.output)
        save_plot(report, args.output)
    except (OSError, ValueError) as error:
        parser.exit(2, f"Chyba: {error}\n")

    summary = report.summary()
    print(f"Vzorky: {summary['samples']} | Délka: {summary['duration_s']:.3f} s")
    print(f"Změny povelu motoru: {summary['motor_change_count']}")
    for name, stats in summary["channels"].items():
        print(f"{name}: min {stats['min']:.3f}, max {stats['max']:.3f}, průměr {stats['mean']:.3f}")
    print(f"Výstup: {args.output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
