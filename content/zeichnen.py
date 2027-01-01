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


def _einzelbild(fig):
    fig.canvas.draw()
    return Einzelbild.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB").quantize(64)


def _zeige_film(bilder, dauer):
    datei = io.BytesIO()
    bilder[0].save(datei, "GIF", save_all=True, append_images=bilder[1:], duration=dauer, loop=0)
    display(Image(datei.getvalue(), format="gif"))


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
            bilder.append(_einzelbild(fig))
            dauer.append(80)
        dauer[-1] = 800   # kurze Pause vor dem nächsten Parameter
    dauer[-1] = 2000      # am Ende längere Pause, dann von vorn
    plt.close(fig)
    _zeige_film(bilder, dauer)


def scheiben(term, bereich, anzahlen):
    """Rotationskörper aus immer mehr Scheiben; jede hat den Radius von ihrem rechten Rand."""
    x, von, bis = bereich
    radius = sympy.lambdify(x, term, "numpy")
    groesster = max(abs(float(radius(wert))) for wert in np.linspace(float(von), float(bis), 200))
    winkel = np.linspace(0, 2 * np.pi, 49)
    bilder = []
    for n in anzahlen:
        raender = np.linspace(float(von), float(bis), n + 1)
        radien = np.array([abs(float(radius(rand))) for rand in raender[1:]])
        # Treppe: an jedem Rand springt der Radius, am Anfang und Ende wird der Körper geschlossen
        laengs = np.repeat(raender, 2)
        quer = np.concatenate([[0], np.repeat(radien, 2), [0]])
        fig = plt.figure(figsize=(6.4, 4.2), dpi=100)
        ax = fig.add_axes((0, -0.02, 1, 1.02), projection="3d", xlabel="x", zlabel="y",
                          xlim=(von, bis), ylim=(-groesster, groesster), zlim=(-groesster, groesster))
        ax.view_init(elev=18, azim=-125)
        ax.plot_surface(np.outer(laengs, np.ones_like(winkel)), np.outer(quer, np.cos(winkel)),
                        np.outer(quer, np.sin(winkel)), color="#7d9bf5", rstride=1, cstride=1, linewidth=0, antialiased=False)
        _gleiche_achsen(ax, 6)
        volumen = np.pi * sum(radien**2) * float(bis - von) / n
        fig.text(0.5, 0.93, f"{n} Scheiben, Volumen {volumen:.2f}", ha="center", fontsize=13)
        bilder.append(_einzelbild(fig))
        plt.close(fig)
    _zeige_film(bilder, [900] * (len(bilder) - 1) + [3000])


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
