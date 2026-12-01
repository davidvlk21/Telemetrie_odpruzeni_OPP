# Analýza BLE telemetrie odpružení

Aplikace načte textový export z nRF Connect, vyhladí signály V a P, zaznamená změny cílové polohy motoru M a uloží výsledky do tabulek, reportu a grafu.

## Požadavky a spuštění

Potřebuješ Python 3.11 nebo novější a knihovnu Matplotlib pro vykreslení grafů. Soubor požadavků obsahuje také pytest pro ověření aplikace. Příkazy zadávej v terminálu ve složce projektu.

```powershell
python --version
python -m pip install -r requirements.txt
python main.py --help
```

Pokud používáš Windows Python Launcher, můžeš místo `python` zadat `py`.

## Vyzkoušení na simulovaných datech

```powershell
python main.py --demo --output output/demo
```

Program vypíše počet vzorků, délku záznamu, počet změn povelu motoru a statistiky jednotlivých kanálů. Výsledné soubory najdeš ve složce `output/demo`. Graf otevři v prohlížeči ze souboru `telemetry.svg`.

## Analýza vlastního záznamu

Ulož textový export z nRF Connect do složky `data`, například jako `ride.txt`, a spusť následující příkaz.

```powershell
python main.py --input data/ride.txt --filter moving-average --window 5 --output output/ride
```

Cestu s mezerami uzavři do uvozovek.

```powershell
python main.py --input "data/Log 2026-04-06 14_25_56.txt" --output output/ride
```

Vstupní log musí obsahovat notifikace s payloadem ve tvaru `"V:0.1 P:7 M:18"`. Aplikace čte řádky typu `I` se zprávou `Notification received from …`. Opakované zobrazení téže notifikace v pomocných řádcích typu `A` při načítání vynechává. Čas ve výsledcích začíná prvním vzorkem a vychází z času přijetí notifikace v telefonu.

## Parametry

| Parametr | Použití | Výchozí hodnota |
|---|---|---|
| `--input CESTA` | Načte TXT export z nRF Connect | Zadej buď `--input`, nebo `--demo` |
| `--demo` | Použije simulovaná data | Vypnuto |
| `--filter moving-average` | Vyhladí V a P klouzavým průměrem | `moving-average` |
| `--filter none` | Použije původní hodnoty | — |
| `--window N` | Počet vzorků v okně klouzavého průměru, alespoň 1 | `5` |
| `--export json` | Uloží JSON report | — |
| `--export csv` | Uloží CSV se vzorky a souhrnem | — |
| `--export both` | Uloží JSON i CSV | `both` |
| `--output SLOŽKA` | Určí cílovou složku výsledků | `output` |
| `--help` | Zobrazí nápovědu | — |

SVG graf se vytváří při každé analýze. Cílovou složku program vytvoří automaticky. Při dalším spuštění do stejné složky přepíše vytvářené soubory. Pro různé jízdy nebo nastavení filtru používej samostatné výstupní složky.

Příklad exportu původních hodnot do CSV.

```powershell
python main.py --input data/ride.txt --filter none --export csv --output output/raw
```

## Výstupní soubory

| Soubor | Obsah |
|---|---|
| `report.json` | Počet vzorků, délka záznamu, medián časových rozestupů, statistiky kanálů a seznam změn M |
| `summary.csv` | Minimum, maximum a aritmetický průměr pro každý kanál |
| `samples.csv` | Relativní čas v milisekundách, původní a filtrované V/P a povel M |
| `telemetry.svg` | Tři časové průběhy, které lze otevřít v prohlížeči |

Statistiky V a P vycházejí z hodnot po zvoleném filtrování. Klouzavý průměr používá posledních N vzorků včetně aktuálního. Na začátku řady pracuje s dostupnými vzorky. Velikost okna je zadána počtem vzorků a při nepravidelném vzorkování odpovídá různě dlouhým časovým úsekům.

M označuje cílovou polohu motoru. Každá změna oproti předchozímu vzorku se zaznamená jako změna povelu. Jednotky V a P ověř podle dokumentace firmwaru svého zařízení. Záznam umožňuje sledovat povely motoru. K vyhodnocení fyzického pohybu odpružení je potřeba samostatně měřený zdvih.

## Orientace ve složkách

- `main.py` slouží ke spuštění aplikace.
- `data/` obsahuje vstupní záznamy.
- `output/` je výchozí umístění výsledků.
- `telemetry/` obsahuje zdrojové moduly aplikace.
- `tests/` obsahuje automatické testy.

## Řešení potíží

Pokud terminál nerozpozná příkaz `python`, vyzkoušej `py` nebo ověř instalaci Pythonu. Při chybě `No module named matplotlib` spusť instalační příkaz uvedený výše. Při chybě chybějícího vstupního souboru zkontroluj cestu a aktuální složku terminálu. Pokud program nenajde telemetrii V/P/M, zkontroluj formát exportu podle části o vlastním záznamu.

## Ověření instalace

Automatické testy spustíš ve složce projektu.

```powershell
python -m pytest tests -v
```
