from pathlib import Path

from .analysis import AnalysisReport


def save_plot(report: AnalysisReport, directory: Path) -> None:
    """Vytvoří samostatný SVG graf, který lze otevřít v prohlížeči."""
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 640" role="img">',
        '<title>Časový průběh BLE telemetrie</title>',
        '<rect width="960" height="640" fill="white"/>',
        '<g font-family="sans-serif" font-size="14" fill="#223044">',
        '<text x="75" y="30" font-size="22">Časový průběh BLE telemetrie</text>',
        '<text x="75" y="53">Šedá – původní V/P · modrá – zpracované V/P a povel M</text>',
    ]
    duration_ms = report.times_ms[-1] - report.times_ms[0]
    x_values = [80 + 825 * (t - report.times_ms[0]) / (duration_ms or 1)
                for t in report.times_ms]

    for index, channel in enumerate(report.channels):
        top = 88 + index * 170
        low = min(min(channel.raw), min(channel.processed))
        high = max(max(channel.raw), max(channel.processed))
        if low == high:
            low -= 1
            high += 1
        for fraction in (0, 0.5, 1):
            y = top + 125 * (1 - fraction)
            value = low + fraction * (high - low)
            svg.append(f'<line x1="80" x2="905" y1="{y}" y2="{y}" stroke="#dbe2ea"/>')
            svg.append(f'<text x="72" y="{y + 4}" text-anchor="end">{value:.4g}</text>')
        svg.append(f'<text x="80" y="{top - 8}">{channel.name}</text>')
        for values, color in ((channel.raw, "#a0aab8"), (channel.processed, "#1463ae")):
            coordinates = [top + 125 * (high - value) / (high - low) for value in values]
            path = [f"M {x_values[0]:.2f} {coordinates[0]:.2f}"]
            for x, y in zip(x_values[1:], coordinates[1:]):
                if channel.name == "M":
                    path.append(f"H {x:.2f} V {y:.2f}")
                else:
                    path.append(f"L {x:.2f} {y:.2f}")
            svg.append(f'<path d="{" ".join(path)}" fill="none" stroke="{color}" stroke-width="2"/>')
            if len(values) == 1:
                svg.append(f'<circle cx="{x_values[0]}" cy="{coordinates[0]}" r="3" fill="{color}"/>')

    for fraction in (0, 0.25, 0.5, 0.75, 1) if duration_ms else (0,):
        x = 80 + fraction * 825
        svg.append(f'<text x="{x}" y="575" text-anchor="middle">{fraction * duration_ms / 1000:g}</text>')
    svg.append('<text x="492" y="610" text-anchor="middle">Čas od prvního vzorku [s]</text>')
    svg.append("</g></svg>")
    (directory / "telemetry.svg").write_text("\n".join(svg), encoding="utf-8")
