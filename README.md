# Bike Suspension Telemetry

A Python project for analysing BLE telemetry from a bicycle suspension controller. The application reads an nRF Connect log or generates sample data, smooths the input signals, calculates basic statistics and counts changes in the motor command.

## Requirements and installation

Use Python 3.11 or newer. Matplotlib is the only external library listed in the requirements.

Open a terminal in the project folder and install the dependencies.

```powershell
python -m pip install -r requirements.txt
```

## Running the application

```powershell
python main.py
```

By default, the application generates 120 random samples covering 59.5 seconds. The generated signal values can differ between runs.

## Configuration

Edit these values at the beginning of `main.py`, save the file and run the application again.

```python
INPUT_FILE = None
WINDOW_SIZE = 5
USE_FILTER = True
```

- `INPUT_FILE = None` generates sample data.
- `INPUT_FILE = "data/sample.log"` reads the small artificial example included in the project.
- `INPUT_FILE = "data/ride.txt"` reads the included real telemetry recording.
- `WINDOW_SIZE` sets the moving average window in samples. Use a positive integer.
- `USE_FILTER = False` keeps the original V and P values.

Run the application from the project folder so that relative input paths work correctly.

## Data processing

The reader extracts timestamps and payloads such as `"V:0.1 P:7 M:18"` from nRF Connect notification lines. It skips auxiliary A lines that repeat the notification text. Time starts at the first valid sample.

The moving average smooths V and P using up to the last N samples, including the current sample. Statistics use the processed values. M is kept unchanged, and each difference between consecutive M values counts as one motor command change.

V and P retain the field names from the log. Their physical meaning and units depend on the device firmware. M represents the target motor position in this application. Evaluating actual suspension travel requires a separate travel measurement.

## Output files

The application prints the sample count, recording duration, motor command change count, minimum, maximum and mean. It also creates three files in the current folder.

| File | Contents |
|---|---|
| `samples.csv` | Time in milliseconds, original and filtered V/P values, and M |
| `summary.csv` | Minimum, maximum and mean for each channel |
| `telemetry.svg` | Three signal plots, viewable in a web browser |

These files are overwritten on the next run. Copy any results you want to keep before analysing another recording.

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Configuration and main program |
| `data.py` | Telemetry sample class, log reader and sample data generator |
| `filters.py` | Base filter and moving average subclass |
| `analysis.py` | Statistics, motor command change count and CSV export |
| `visualization.py` | Plotting with Matplotlib |
| `basic_tests.py` | Basic tests using ordinary functions and assertions |

The project demonstrates inheritance through `MovingAverageFilter(DataFilter)`. The analyser calls the same `apply()` method for either filter, demonstrating polymorphism.

## Tests

```powershell
python basic_tests.py
```

The eight tests check the example log, generated data, filters, analysis results and several invalid inputs. A success message appears after all tests pass.
