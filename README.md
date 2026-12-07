# Telemetrie odpružení

Jednoduchý projekt pro analýzu BLE telemetrie kola. Program načte vzorky ze souboru nRF Connect nebo vytvoří ukázková data. Vyhladí signály V a P, spočítá statistiky a počet změn povelu motoru M a uloží tabulky a graf.

## Instalace

Potřebuješ Python 3.11 nebo novější a knihovnu Matplotlib. V terminálu otevři složku projektu a spusť následující příkaz.

```powershell
python -m pip install -r requirements.txt
```

Pokud používáš Windows Python Launcher, můžeš místo `python` zadat `py`.

## Spuštění a nastavení

```powershell
python main.py
```

Veškeré nastavení je na začátku souboru `main.py`.

```python
INPUT_FILE = None
WINDOW_SIZE = 5
USE_FILTER = True
```

- `INPUT_FILE = None` vygeneruje 120 umělých vzorků s náhodnými hodnotami.
- `INPUT_FILE = "data/sample.log"` načte připravený umělý příklad notifikací.
- `INPUT_FILE = "data/ride.txt"` načte vlastní textový export uložený pod tímto názvem.
- `WINDOW_SIZE` určuje počet vzorků pro klouzavý průměr. Musí být alespoň 1.
- `USE_FILTER = False` použije původní hodnoty V a P.

Po změně nastavení soubor ulož a znovu spusť program. Cesty se vztahují k aktuální složce terminálu, proto program spouštěj ze složky projektu.

## Výsledky

Program vypíše počet vzorků, délku záznamu, počet změn M a minimum, maximum a průměr všech tří kanálů. Ve stejné složce vytvoří následující soubory.

| Soubor | Obsah |
|---|---|
| `samples.csv` | Čas v ms, původní a filtrované V/P a povel M |
| `summary.csv` | Minimum, maximum a průměr každého kanálu |
| `telemetry.svg` | Graf tří signálů, který otevřeš v prohlížeči |

Při dalším spuštění se tyto soubory přepíšou. Před zpracováním další jízdy si výsledky, které chceš uchovat, zkopíruj do jiné složky.

## Zpracování dat

Čtečka používá informační řádky `I` se zprávou `Notification received from …` a payloadem ve tvaru `"V:0.1 P:7 M:18"`. Pomocné řádky `A` opakující zprávu přeskočí. Čas se počítá od prvního platného vzorku. Velký pokles hodin slouží jako jednoduché rozpoznání půlnoci.

Klouzavý průměr zpracuje posledních N vzorků včetně aktuálního. Na začátku použije dostupné kratší okno. Statistiky V a P vycházejí ze zpracovaných hodnot. M se zachovává v původní podobě a každá změna oproti předchozímu vzorku se započítá jednou.

Jednotky V a P ověř podle dokumentace firmwaru. M v programu představuje cílovou polohu motoru. Pro vyhodnocení skutečného zdvihu odpružení je potřeba samostatné měření.

## Soubory projektu

| Soubor | Úloha |
|---|---|
| `main.py` | Nastavení a hlavní průběh programu |
| `data.py` | Třída vzorku, čtečka logu a generátor ukázkových dat |
| `filters.py` | Základní filtr a jeho potomek s klouzavým průměrem |
| `analysis.py` | Výpočty a zápis CSV |
| `visualization.py` | Graf přes Matplotlib |
| `basic_tests.py` | Jednoduché testovací funkce s `assert` |
| `data/sample.log` | Krátký umělý log pro vyzkoušení čtečky |

## Testy

```powershell
python basic_tests.py
```

Testy ověří načítání ukázkového logu, generování dat, filtry, základní výpočty a odmítnutí několika neplatných vstupů. Po úspěšném dokončení vypíšou zprávu o osmi úspěšných testech.
