"""Shared figure style: plain black, in the format of the student's CFP paper (finance/economics style).
Arial, left and bottom axes only, outward ticks, no gridlines, no in-plot title (the title goes in the
'Figure N.' caption with a 'Note.' below it), frameless legend, series told apart by marker, line style and
hatching rather than colour. AI-written (Claude).
Usage:  import plot_style as PS; PS.apply(); fig, ax = PS.figure(); ...; PS.save(fig, path)
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BLACK = "black"
WHITE = "white"
GREY = "0.55"          # only for light reference shading; everything else is black


def apply():
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "font.size": 11,
        "axes.edgecolor": BLACK, "axes.labelcolor": BLACK, "axes.linewidth": 0.9,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": False, "axes.titlesize": 11,
        "xtick.color": BLACK, "ytick.color": BLACK,
        "xtick.direction": "out", "ytick.direction": "out",
        "xtick.major.size": 4, "ytick.major.size": 4, "xtick.minor.size": 2, "ytick.minor.size": 2,
        "lines.color": BLACK, "lines.linewidth": 1.4, "lines.markersize": 6,
        "patch.edgecolor": BLACK, "hatch.color": BLACK, "hatch.linewidth": 0.7,
        "legend.frameon": False, "legend.fontsize": 10, "legend.handlelength": 2.4,
        "figure.facecolor": WHITE, "axes.facecolor": WHITE, "savefig.facecolor": WHITE,
        "savefig.dpi": 300, "savefig.bbox": "tight",
        "axes.prop_cycle": matplotlib.cycler(color=[BLACK]),
    })


def figure(width=7.5, height=3.4):
    """Wide, short panels like the CFP paper's."""
    apply()
    return plt.subplots(figsize=(width, height))


def save(fig, path):
    fig.savefig(path)
    if str(path).endswith(".png"):
        fig.savefig(str(path)[:-4] + ".pdf")
    plt.close(fig)
