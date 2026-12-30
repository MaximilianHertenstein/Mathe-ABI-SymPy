"""Zeichnen mit gleichem Maßstab und gleicher Schrittweite auf allen Achsen."""
import matplotlib.pyplot as plt
import numpy as np
import sympy
from matplotlib.ticker import MaxNLocator, MultipleLocator
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from sympy.stats import density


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


def fill(x_werte, y_werte, xlabel="x", ylabel="y"):
    """Vieleck aus seinen Eckpunkten."""
    ax = plt.figure().add_subplot(xlabel=xlabel, ylabel=ylabel)
    ax.fill(x_werte, y_werte)
    _gleiche_achsen(ax)
    plt.show()


def saeulen(X, markiert=()):
    """Wahrscheinlichkeiten einer Zufallsgröße in Prozent, ausgewählte Werte farbig."""
    ax = plt.figure().add_subplot(xlabel="k", ylabel="P(X = k) in %")
    for k, p in density(X).dict.items():
        ax.bar(int(k), 100 * float(p), color="C1" if k in markiert else "C0")
    _gleiche_achsen(ax)
    plt.show()


def _raumbild(*namen):
    ax = plt.figure(figsize=(6.4, 6.4)).add_subplot(projection="3d")
    ax.set(xlabel=namen[0], ylabel=namen[1], zlabel=namen[2])
    ax.view_init(elev=22, azim=35)
    # unsichtbarer Text am Rand, sonst wird die Beschriftung der senkrechten Achse abgeschnitten
    ax.figure.text(0, 0.5, ".", alpha=0)
    return ax


def raum(*figuren):
    """Strecken (2 Punkte) und Flächen (ab 3 Punkten) im Raum."""
    ax = _raumbild("x₁", "x₂", "x₃")
    for i, punkte in enumerate(figuren):
        ecken = [[float(wert) for wert in punkt] for punkt in punkte]
        ax.plot(*zip(*ecken, ecken[0]), color=f"C{i % 3}")
        if len(ecken) > 2:
            ax.add_collection3d(Poly3DCollection([ecken], color=f"C{i % 3}", alpha=0.4))
    _gleiche_achsen(ax, 6)
    plt.show()


def drehkoerper(term, bereich):
    """Körper, der entsteht, wenn der Graph um die x-Achse rotiert."""
    x, von, bis = bereich
    ax = _raumbild("x", "y", "z")
    x_werte, winkel = np.meshgrid(np.linspace(float(von), float(bis), 60), np.linspace(0, 2 * np.pi, 60))
    radius = sympy.lambdify(x, term, "numpy")(x_werte)
    ax.plot_surface(x_werte, radius * np.cos(winkel), radius * np.sin(winkel), color="C0", alpha=0.6)
    _gleiche_achsen(ax, 6)
    plt.show()
