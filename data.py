import random


class TelemetrySample:
    """Jeden vzorek s časem od začátku záznamu."""

    def __init__(self, time_ms, v, p, m):
        self.time_ms = time_ms
        self.v = v
        self.p = p
        self.m = m


class NrfLogReader:
    """Načte notifikace ze souboru nRF Connect."""
    def __init__(self, path):
        self.path = path

    def load(self):
        samples = []
        first_time = None
        previous_time = None
        day_offset = 0

        with open(self.path, encoding="utf-8-sig") as log:
            for line_number, line in enumerate(log, 1):
                # nRF vypisuje stejnou zprávu také na řádku A.
                parts = line.split("\t", 2)
                if len(parts) != 3 or parts[0] != "I":
                    continue
                if not parts[2].startswith("Notification received from "):
                    continue
                if '"V:' not in parts[2]:
                    continue

                try:
                    hours, minutes, seconds = parts[1].split(":")
                    seconds, milliseconds = seconds.split(".")
                    hours = int(hours)
                    minutes = int(minutes)
                    seconds = int(seconds)
                    milliseconds = int(milliseconds)
                    if not (0 <= hours < 24 and 0 <= minutes < 60
                            and 0 <= seconds < 60 and 0 <= milliseconds < 1000):
                        raise ValueError("Neplatný čas")
                    clock = ((hours * 60 + minutes) * 60 + seconds) * 1000 + milliseconds

                    payload_parts = parts[2].split('"V:', 1)[1].split('"', 1)
                    if len(payload_parts) != 2:
                        raise ValueError("Neukončená zpráva")
                    payload = payload_parts[0]
                    v_text, p_text, m_text = payload.split()
                    if not p_text.startswith("P:") or not m_text.startswith("M:"):
                        raise ValueError("Neplatná pole V/P/M")
                    v = float(v_text)
                    p = float(p_text[2:])
                    m = int(m_text[2:])
                    # Float může přijmout také speciální hodnoty NaN a nekonečno.
                    for value in (v, p):
                        if str(value) in ("nan", "inf", "-inf"):
                            raise ValueError("Hodnota musí být konečné číslo")
                except ValueError as error:
                    raise ValueError(f"Neplatná telemetrie na řádku {line_number}") from error

                if previous_time is not None and clock < previous_time:
                    # Velký pokles času považujeme za přechod přes půlnoc.
                    if previous_time - clock <= 43_200_000:
                        raise ValueError(f"Čas jde zpět na řádku {line_number}")
                    day_offset += 86_400_000
                previous_time = clock
                absolute_time = clock + day_offset
                if first_time is None:
                    first_time = absolute_time
                samples.append(TelemetrySample(absolute_time - first_time, v, p, m))

        if not samples:
            raise ValueError(f"V souboru {self.path} nebyla nalezena telemetrie V/P/M")
        return samples


class MockDataGenerator:
    """Poskytuje stejnou metodu load pro vyzkoušení bez logu."""
    def load(self):
        samples = []
        for index in range(120):
            v = random.uniform(0, 5)
            p = random.randint(-10, 30)
            m = random.randint(1, 18)
            samples.append(TelemetrySample(index * 500, v, p, m))
        return samples
