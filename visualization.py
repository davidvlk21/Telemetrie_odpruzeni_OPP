import matplotlib
matplotlib.use("Agg")  # Graf se ukládá do souboru i bez otevřeného okna.
import matplotlib.pyplot as plt


def save_plot(report, directory):
    """Vykreslení pomocí subplots, plot a savefig jako ve cvičení."""
    times = []
    for time in report["times_ms"]:
        times.append((time - report["times_ms"][0]) / 1000)

    figure, axes = plt.subplots(3, 1, figsize=(10, 7), sharex=True)
    for index, (name, channel) in enumerate(report["channels"].items()):
        axis = axes[index]
        if name == "M":
            axis.step(times, channel["raw"], where="post", label="Povel motoru", marker=".")
        else:
            axis.plot(times, channel["raw"], color="gray", label="Původní")
            axis.plot(times, channel["processed"], label="Filtrované", marker=".")
        axis.set_ylabel(name)
        axis.grid(True)
        axis.legend()

    axes[0].set_title("Časový průběh BLE telemetrie")
    axes[-1].set_xlabel("Čas od prvního vzorku [s]")
    figure.tight_layout()
    try:
        figure.savefig(directory / "telemetry.svg")
    finally:
        plt.close(figure)
