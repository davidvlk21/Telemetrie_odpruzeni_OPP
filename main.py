from analysis import SuspensionAnalyzer, save_csv
from data import MockDataGenerator, NrfLogReader
from filters import DataFilter, MovingAverageFilter
from visualization import save_plot

# Nastavení měň přímo zde. None znamená simulovaná data.
INPUT_FILE = None
WINDOW_SIZE = 5
USE_FILTER = True


def main():
    if INPUT_FILE is None:
        source = MockDataGenerator()
    else:
        source = NrfLogReader(INPUT_FILE)

    if USE_FILTER:
        data_filter = MovingAverageFilter(WINDOW_SIZE)
    else:
        data_filter = DataFilter()

    samples = source.load()
    analyzer = SuspensionAnalyzer(data_filter)
    report = analyzer.analyze(samples)

    summary = report["summary"]
    print(f"Počet vzorků: {summary['samples']}")
    print(f"Délka záznamu: {summary['duration_s']:.3f} s")
    print(f"Změny povelu motoru: {summary['motor_change_count']}")
    for name, stats in summary["channels"].items():
        print(f"{name}: min {stats['min']:.3f}, max {stats['max']:.3f}, průměr {stats['mean']:.3f}")

    save_csv(report)
    save_plot(report)
    print("Výsledky jsou v samples.csv, summary.csv a telemetry.svg.")


if __name__ == "__main__":
    main()
