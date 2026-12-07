from analysis import SuspensionAnalyzer, save_csv
from data import MockDataGenerator, NrfLogReader
from filters import DataFilter, MovingAverageFilter
from visualization import save_plot

# Nastavení měň přímo zde.
INPUT_FILE = None  # Cesta k logu. None zapne simulaci.
WINDOW_SIZE = 5  # Počet vzorků v okně klouzavého průměru.
USE_FILTER = True  # Zapnutí vyhlazování signálů V a P.


def main():
    # Výběr simulace nebo čtečky skutečného logu.
    if INPUT_FILE is None:
        source = MockDataGenerator()
    else:
        source = NrfLogReader(INPUT_FILE)

    # Volba vyhlazovacího nebo průchozího filtru.
    if USE_FILTER:
        data_filter = MovingAverageFilter(WINDOW_SIZE)
    else:
        data_filter = DataFilter()

    # Načtení vzorků a analýza pomocí zvoleného filtru.
    samples = source.load()
    analyzer = SuspensionAnalyzer(data_filter)
    report = analyzer.analyze(samples)

    # Výpis souhrnu a statistik jednotlivých signálů.
    summary = report["summary"]
    print(f"Počet vzorků: {summary['samples']}")
    print(f"Délka záznamu: {summary['duration_s']:.3f} s")
    print(f"Změny povelu motoru: {summary['motor_change_count']}")
    for name, stats in summary["channels"].items():
        print(f"{name}: min {stats['min']:.3f}, max {stats['max']:.3f}, průměr {stats['mean']:.3f}")

    # Uložení tabulek a grafu do aktuální pracovní složky.
    save_csv(report)
    save_plot(report)
    print("Výsledky jsou v samples.csv, summary.csv a telemetry.svg.")


# Vstupní bod při spuštění souboru z terminálu.
if __name__ == "__main__":
    main()
