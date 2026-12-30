"""Zeichnen mit gleichem Maßstab und gleicher Schrittweite auf allen Achsen."""
import io

import matplotlib.pyplot as plt
import numpy as np
import sympy
from IPython.display import Image, display
from matplotlib.ticker import MaxNLocator, MultipleLocator
from matplotlib_inline.backend_inline import set_matplotlib_formats
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from PIL import Image as Einzelbild

set_matplotlib_formats("retina")   # scharfe Bilder auf modernen Bildschirmen


def _gleiche_achsen(ax, hoechstens=10):
    ax.set_aspect("equal")
    laenge = max(abs(b - a) for a, b in (achse.get_view_interval() for achse in ax._axis_map.values()))
    # Schrittweite 1, 2 oder 5 (mal Zehnerpotenz)
    schritt = MaxNLocator(hoechstens, steps=[1, 2, 5, 10]).tick_values(0, laenge)[1]
    for achse in ax._axis_map.values():
        achse.set_major_locator(MultipleLocator(schritt))


def plot(*graphen, xlabel="x", ylabel="y", **optionen):
    """Wie plot von SymPy, aber mit gleichen Achsen."""
    bild = sympy.plot(*graphen, show=False, axis_center=(0, 0),
                      xlabel=xlabel, ylabel=ylabel, **optionen)
    bild.process_series()
    _gleiche_achsen(bild.ax)
    plt.show()


def film(*angaben, ylim, xlabel="x", ylabel="y"):
    """Wie plot, aber die Bereiche nach dem x-Bereich gehören zu Parametern, die nacheinander laufen."""
    terme = [angabe for angabe in angaben if not isinstance(angabe, tuple)]
    (x, x_von, x_bis), *parameter = [angabe for angabe in angaben if isinstance(angabe, tuple)]
    fig = plt.figure(figsize=(6.4, 6 * float((ylim[1] - ylim[0]) / (x_bis - x_von)) + 0.9), dpi=100)
    ax = fig.add_subplot(xlabel=xlabel, ylabel=ylabel, xlim=(x_von, x_bis), ylim=ylim)
    ax.spines[["left", "bottom"]].set_position("zero")
    _gleiche_achsen(ax)
    x_werte = np.linspace(float(x_von), float(x_bis), 400)
    namen = [name for name, _, _ in parameter]
    werte = [float(von) for _, von, _ in parameter]
    kurven = [(sympy.lambdify([x, *namen], term, "numpy"), ax.plot([], [])[0]) for term in terme]
    bilder, dauer = [], []
    for i, (_, von, bis) in enumerate(parameter):
        for werte[i] in np.linspace(float(von), float(bis), 40):
            for rechne, linie in kurven:
                linie.set_data(x_werte, np.broadcast_to(rechne(x_werte, *werte), x_werte.shape))
            ax.set_title("     ".join(f"{name} = {wert:.2f}" for name, wert in zip(namen, werte)))
            if not bilder:
                fig.tight_layout()
            fig.canvas.draw()
            bilder.append(Einzelbild.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB").quantize(64))
            dauer.append(80)
        dauer[-1] = 800   # kurze Pause vor dem nächsten Parameter
    dauer[-1] = 2000      # am Ende längere Pause, dann von vorn
    plt.close(fig)
    datei = io.BytesIO()
    bilder[0].save(datei, "GIF", save_all=True, append_images=bilder[1:], duration=dauer, loop=0)
    display(Image(datei.getvalue(), format="gif"))


def figur(*figuren):
    """Strecken (2 Punkte) und Flächen (ab 3 Punkten), in der Ebene oder im Raum."""
    raeumlich = len(figuren[0][0]) == 3
    fig = plt.figure(figsize=(6, 5.4) if raeumlich else None)
    if raeumlich:
        ax = fig.add_axes((0.05, 0, 0.95, 1), projection="3d", zlabel="x₃")
        ax.view_init(elev=22, azim=35)
        # unsichtbarer Text am Rand, sonst wird die Beschriftung der senkrechten Achse abgeschnitten
        fig.text(0, 0.5, ".", alpha=0)
    else:
        ax = fig.add_subplot()
    ax.set(xlabel="x₁", ylabel="x₂")
    for i, punkte in enumerate(figuren):
        ecken = [[float(wert) for wert in punkt] for punkt in punkte]
        farbe = f"C{i % 3}"
        ax.plot(*zip(*ecken, ecken[0]), color=farbe)
        if len(ecken) > 2 and raeumlich:
            ax.add_collection3d(Poly3DCollection([ecken], color=farbe, alpha=0.4))
        elif len(ecken) > 2:
            ax.fill(*zip(*ecken), color=farbe, alpha=0.4)
    _gleiche_achsen(ax, 6 if raeumlich else 10)
    plt.show()
