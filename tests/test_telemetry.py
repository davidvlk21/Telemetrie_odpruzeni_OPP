import csv
import json
from xml.etree import ElementTree

import pytest

from main import main
from analysis import SuspensionAnalyzer
from filters import DataFilter, MovingAverageFilter
from data import NrfLogReader, TelemetrySample


def notification(time, payload):
    return f'I\t{time}\tNotification received from test, value: (0x) 56, "{payload}"\n'


def read_log(tmp_path, content):
    path = tmp_path / "ride.txt"
    path.write_text(content, encoding="utf-8-sig")
    return NrfLogReader(path).load()


def test_ignores_display_duplicates(tmp_path):
    log = notification("14:23:01.746", "V:0.1 P:-7 M:18")
    log += 'A\t14:23:01.746\t"(0x) 56, "V:0.1 P:-7 M:18"" received\n'
    log += notification("14:23:02.260", "V:0 P:6 M:17")
    samples = read_log(tmp_path, log)
    values = [(sample.time_ms, sample.v, sample.p, sample.m) for sample in samples]
    assert values == [(0, 0.1, -7, 18), (514, 0, 6, 17)]


def test_handles_midnight(tmp_path):
    log = notification("23:59:59.900", "V:1 P:2 M:3")
    log += notification("00:00:00.100", "V:2 P:3 M:4")
    assert read_log(tmp_path, log)[1].time_ms == 200


def test_rejects_out_of_order_timestamp(tmp_path):
    log = notification("10:00:01.000", "V:1 P:2 M:3")
    log += notification("10:00:00.000", "V:1 P:2 M:3")
    with pytest.raises(ValueError, match="Čas jde zpět"):
        read_log(tmp_path, log)


def test_rejects_nonfinite_data(tmp_path):
    with pytest.raises(ValueError):
        read_log(tmp_path, notification("10:00:00.000", "V:nan P:1 M:2"))


def test_rejects_empty_log(tmp_path):
    with pytest.raises(ValueError, match="nebyla nalezena"):
        read_log(tmp_path, "nRF Connect\n")


def test_rejects_wrong_payload_fields(tmp_path):
    with pytest.raises(ValueError, match="řádku 1"):
        read_log(tmp_path, notification("10:00:00.000", "V:1 X:2 M:3"))


def test_rejects_invalid_timestamp(tmp_path):
    with pytest.raises(ValueError, match="řádku 1"):
        read_log(tmp_path, notification("25:00:00.000", "V:1 P:2 M:3"))


def test_moving_average():
    assert MovingAverageFilter(2).apply([10, 20, 30, 40]) == [10, 15, 25, 35]


def test_window_larger_than_series():
    assert MovingAverageFilter(5).apply([2, 4]) == [2, 3]


def test_invalid_window():
    with pytest.raises(ValueError):
        MovingAverageFilter(0)


def test_pass_through_copies_values():
    values = [1, 2]
    result = DataFilter().apply(values)
    assert result == values
    assert result is not values


def test_keeps_motor_discrete_and_counts_changes():
    samples = [
        TelemetrySample(0, 2, -1, 5),
        TelemetrySample(400, 4, 1, 5),
        TelemetrySample(1000, 8, 3, 2),
    ]
    report = SuspensionAnalyzer(MovingAverageFilter(2)).analyze(samples)
    assert report["channels"]["V"]["processed"] == [2, 3, 6]
    assert report["channels"]["M"]["processed"] == [5, 5, 2]
    assert report["motor_changes"] == [{"time_ms": 1000, "previous": 5, "target": 2}]
    assert report["summary"]["median_interval_ms"] == 500


def test_single_sample_has_no_interval():
    sample = TelemetrySample(0, 1, 2, 3)
    report = SuspensionAnalyzer(DataFilter()).analyze([sample])
    assert report["summary"]["median_interval_ms"] is None


def test_empty_samples():
    with pytest.raises(ValueError):
        SuspensionAnalyzer(DataFilter()).analyze([])


def test_cli_creates_readable_outputs(tmp_path):
    assert main(["--demo", "--output", str(tmp_path)]) == 0
    report = json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))
    with (tmp_path / "samples.csv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == report["samples"]
    assert rows[0]["time_ms"] == "0"
    assert (tmp_path / "summary.csv").is_file()
    assert ElementTree.parse(tmp_path / "telemetry.svg").getroot().tag.endswith("svg")


def test_cli_runs_without_arguments(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert main([]) == 0
    report = json.loads((tmp_path / "output/report.json").read_text(encoding="utf-8"))
    assert report["samples"] == 120
    assert report["duration_s"] == 59.5


@pytest.mark.parametrize("format", ["json", "csv"])
def test_cli_export_selection(tmp_path, format):
    assert main(["--demo", "--export", format, "--output", str(tmp_path)]) == 0
    assert (tmp_path / "report.json").exists() == (format == "json")
    assert (tmp_path / "samples.csv").exists() == (format == "csv")
    assert (tmp_path / "summary.csv").exists() == (format == "csv")
    assert (tmp_path / "telemetry.svg").is_file()


def test_cli_keeps_raw_values_with_no_filter(tmp_path):
    assert main(["--demo", "--filter", "none", "--output", str(tmp_path)]) == 0
    with (tmp_path / "samples.csv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    for row in rows:
        assert row["V_raw"] == row["V_filtered"]
        assert row["P_raw"] == row["P_filtered"]
