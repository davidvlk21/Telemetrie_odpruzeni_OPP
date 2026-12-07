from analysis import SuspensionAnalyzer
from data import MockDataGenerator, NrfLogReader, TelemetrySample
from filters import DataFilter, MovingAverageFilter


def test_read_log():
    samples = NrfLogReader("data/sample.log").load()
    assert len(samples) == 6  # Pomocný řádek A se znovu nezapočítá.
    assert samples[0].time_ms == 0
    assert samples[-1].time_ms == 2500
    assert samples[0].v == 0.1
    assert samples[0].p == 7
    assert samples[0].m == 18


def test_demo_data():
    samples = MockDataGenerator().load()
    assert len(samples) == 120
    assert samples[0].time_ms == 0
    assert samples[-1].time_ms == 59500
    for sample in samples:
        assert 0 <= sample.v <= 5
        assert -10 <= sample.p <= 30
        assert 1 <= sample.m <= 18


def test_filters():
    values = [10, 20, 30, 40]
    result = DataFilter().apply(values)
    assert result == values
    assert result is not values
    assert MovingAverageFilter(2).apply(values) == [10, 15, 25, 35]
    assert MovingAverageFilter(5).apply([2, 4]) == [2, 3]


def test_invalid_window():
    try:
        MovingAverageFilter(0)
    except ValueError:
        return
    assert False, "Nulové okno mělo vyvolat ValueError."


def test_analysis():
    samples = [
        TelemetrySample(0, 2, -1, 5),
        TelemetrySample(400, 4, 1, 5),
        TelemetrySample(1000, 8, 3, 2),
    ]
    report = SuspensionAnalyzer(MovingAverageFilter(2)).analyze(samples)
    assert report["channels"]["V"]["processed"] == [2, 3, 6]
    assert report["channels"]["M"]["processed"] == [5, 5, 2]
    assert report["summary"]["samples"] == 3
    assert report["summary"]["duration_s"] == 1
    assert report["summary"]["motor_change_count"] == 1
    assert report["summary"]["channels"]["V"]["mean"] == 11 / 3


def test_single_sample():
    samples = [TelemetrySample(0, 1, 2, 3)]
    report = SuspensionAnalyzer(DataFilter()).analyze(samples)
    assert report["summary"]["samples"] == 1
    assert report["summary"]["duration_s"] == 0
    assert report["summary"]["motor_change_count"] == 0


def test_empty_input():
    try:
        SuspensionAnalyzer(DataFilter()).analyze([])
    except ValueError:
        return
    assert False, "Prázdný vstup měl vyvolat ValueError."


def test_wrong_time_order():
    samples = [TelemetrySample(500, 1, 2, 3), TelemetrySample(0, 1, 2, 3)]
    try:
        SuspensionAnalyzer(DataFilter()).analyze(samples)
    except ValueError:
        return
    assert False, "Čas jdoucí zpět měl vyvolat ValueError."


if __name__ == "__main__":
    test_read_log()
    test_demo_data()
    test_filters()
    test_invalid_window()
    test_analysis()
    test_single_sample()
    test_empty_input()
    test_wrong_time_order()
    print("Všech 8 testů prošlo.")
