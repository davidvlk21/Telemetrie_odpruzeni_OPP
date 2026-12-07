# Analýza telemetrie odpružení

Jednoduchá aplikace v Pythonu pro zpracování BLE telemetrie kola. Načítá čas a signály V, P a M z exportu nRF Connect, vyhladí V a P, spočítá statistiky a změny povelu motoru a uloží graf i výsledky.

## Instalace

Potřebuješ Python 3.11 nebo novější. V terminálu otevři složku projektu a nainstaluj knihovny.

```powershell
python -m pip install -r requirements.txt
```

Pokud používáš Windows Python Launcher, můžeš místo `python` zadat `py`.

## Spuštění

Pro vyzkoušení stačí následující příkaz. Program vytvoří simulovaná data a výsledky uloží do složky `output`.

```powershell
python main.py
```

Připravený soubor `data/sample.log` obsahuje krátký umělý příklad notifikací. Vyzkoušíš ho následujícím příkazem.

```powershell
python main.py --input data/sample.log
```

Vlastní TXT export z nRF Connect ulož například jako `data/ride.txt`. Cestu s mezerami uzavři do uvozovek.

```powershell
python main.py --input data/ride.txt --window 5 --output output/ride
```

Další volby zobrazíš pomocí `python main.py --help`.

| Volba | Význam |
|---|---|
| `--demo` | Simulovaná data, která se používají také při spuštění bez vstupu |
| `--input CESTA` | Cesta k textovému logu, společně s `--demo` se nezadává |
| `--window N` | Velikost okna klouzavého průměru ve vzorcích, výchozí hodnota 5 |
| `--filter none` | Zpracování s původními hodnotami |
| `--filter moving-average` | Klouzavý průměr, výchozí filtr |
| `--export json`, `--export csv`, `--export both` | Volba exportu, výchozí hodnota `both` |
| `--output SLOŽKA` | Umístění výsledků, výchozí složka `output` |

## Výsledky

| Soubor | Obsah |
|---|---|
| `report.json` | Počet vzorků, délka záznamu, medián intervalu, statistiky a změny M |
| `samples.csv` | Čas v ms, původní a filtrované V/P a povel M |
| `summary.csv` | Minimum, maximum a průměr každého kanálu |
| `telemetry.svg` | Graf tří signálů, který otevřeš v prohlížeči |

Graf vznikne při každé analýze. Při dalším spuštění do stejné složky se vytvářené soubory přepíšou. Pro různé jízdy používej různé výstupní složky.

## Zpracování dat

Čtečka vybere řádky typu `I` se zprávou `Notification received from …` a payloadem ve tvaru `"V:0.1 P:7 M:18"`. Pomocné řádky typu `A` se stejnou zprávou přeskočí. Čas se počítá od prvního vzorku podle přijetí zprávy v telefonu. Velký pokles hodin slouží jako jednoduché rozpoznání půlnoci.

Klouzavý průměr používá posledních N vzorků včetně aktuálního. Na začátku řady pracuje s kratším oknem. Statistiky V a P se počítají z filtrovaných hodnot a každý vzorek má stejnou váhu. Povel M zůstává původní a každá změna oproti předchozímu vzorku tvoří jednu událost.

Jednotky V a P ověř podle dokumentace firmwaru. M v aplikaci označuje cílovou polohu motoru. Pro vyhodnocení skutečného pohybu odpružení je potřeba samostatné měření zdvihu.

## Soubory projektu

| Soubor | Úloha |
|---|---|
| `main.py` | Spuštění programu a nastavení analýzy |
| `data.py` | Vzorek telemetrie, čtení logu a generování ukázky |
| `filters.py` | Základní filtr a jeho potomek s klouzavým průměrem |
| `analysis.py` | Výpočet statistik, změn M a zápis JSON/CSV |
| `visualization.py` | Vykreslení grafu pomocí Matplotlib |
| `tests/test_telemetry.py` | Automatické testy |
| `data/sample.log` | Umělé vstupní notifikace pro vyzkoušení |

## Ověření aplikace

```powershell
python -m pytest tests -v
```

Při chybě chybějící knihovny znovu spusť instalační příkaz. Pokud program nenajde vstupní soubor, zkontroluj cestu a aktuální složku terminálu.
