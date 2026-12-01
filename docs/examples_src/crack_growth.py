"""
Crack growth on a label map
===========================

Grow a crack through a labelled WC-Co micrograph in straight segments and compare
it with the real crack of the same image.

The model reads only the label map: which pixels are binder, carbide, a
carbide-binder boundary or a carbide-carbide boundary. It does not see the image.
"""

# %%
# The labels and the phase map
# ----------------------------
#
# :func:`combra.data.load_crack_labels` holds the hand label map of the bundled
# cracked micrograph (one number per carbide grain, the binder drawn over them,
# and the area outside the labels) and the crack traced by hand.
# :func:`combra.graph.phase_map` turns the labels into one phase per pixel:
#
# ===== ================================
# value phase
# ===== ================================
# ``0`` binder (Co)
# ``1`` carbide-binder boundary (WC-Co)
# ``2`` inside a carbide grain (WC)
# ``3`` carbide-carbide boundary (WC-WC)
# ===== ================================
#
# The map is cut at the last row of the crack, where the grown crack stops.

import numpy as np
import plotly.io as pio

from combra import data, graph

image = data.load_crack()[0][1]
labels = data.load_crack_labels()
crack = labels.crack
phase = graph.phase_map(labels.grains, cobalt=labels.cobalt, outside=labels.outside)
phase = phase[: int(crack[-1, 1]) + 1]
print(phase.shape, np.bincount(phase.ravel()))

# %%
# Growing the crack
# -----------------
#
# :func:`combra.graph.grow_crack` starts at the first point of the real crack and
# grows downwards in straight segments of 40 px, each leaning up to 76° from
# straight down. At every step it finds the cheapest chain of segments over the
# next 80 px, keeps the first segment and repeats.
#
# A segment of length :math:`L` at angle :math:`\psi` to straight down costs
# :math:`L\,[\bar e + w_{dir}(1-\cos\psi)]`, with :math:`\bar e` the mean energy of
# the cells under it. A binder cell costs :math:`e_{Co} + w_h h / 20` px, where
# :math:`h` is the thickness of the binder layer there. A turn of
# :math:`\Delta\theta` between two segments costs
# :math:`\kappa\,\Delta\theta^2 / \bar L`.
#
# The energies below were fitted to this crack (largest phase energy = 100):

energies = graph.CrackEnergies(
    cobalt=8.599,
    wc_co=2.716,
    carbide=24.962,
    wc_wc=8.721,
    direction=0.289,
    thickness=100.0,
    stiffness=3976.602,
)
path = graph.grow_crack(phase, crack[0], energies)
print(round(graph.crack_distance(path, crack, image.shape), 1))

fig = graph.plot_crack(image, crack, path)
pio.show(fig)

# %%
# The grown crack is on average 19.6 px from the real one. The same fit to the
# real crack shifted sideways by 60, 100 or 150 px, which runs through the same
# microstructure but was never there, ends 29.0 to 49.5 px from it, so the model
# follows something real in the labels. Fitted on the upper half of the crack
# alone, the energies do not carry over to the lower half: check a fit on more
# than one crack before using it for prediction.
#
# The model misses two bends where the crack cuts through a grain: inside a grain
# the label map is the same everywhere, so nothing makes the crack turn there.
#
# An easy direction per grain
# ---------------------------
#
# A carbide grain splits more easily along some crystal planes. With
# ``easy_directions`` a grain gets one direction, in degrees from straight down
# (negative = leaning left on the way down), along which its carbide costs
# ``1 - easy`` of the usual energy. The directions are inputs, for example from an
# orientation (EBSD) map.
#
# There is no orientation map of this image. The six directions below were fitted
# to the crack itself, one per grain it cuts, so this run shows what such data
# could explain, not a prediction: the shifted cracks given the same freedom come
# almost as close.

directions = {1: -15.0, 3: -15.0, 7: -30.0, 26: 0.0, 52: 0.0, 105: -45.0}
energies = graph.CrackEnergies(
    cobalt=7.794,
    wc_co=100.0,
    carbide=51.136,
    wc_wc=1.015,
    direction=3.114,
    thickness=29.463,
    stiffness=342.982,
    easy=0.95,
)
path = graph.grow_crack(
    phase,
    crack[0],
    energies,
    segment=20,
    grains=labels.grains,
    easy_directions=directions,
)
print(round(graph.crack_distance(path, crack, image.shape), 1))

fig = graph.plot_crack(image, crack, path)
pio.show(fig)

# %%
# Fitting the energies
# --------------------
#
# :func:`combra.graph.fit_crack` searches the energies for a given crack: random
# starting sets, then rounds that perturb the best ones. A run takes minutes on a
# GPU, so it is not executed here:
#
# .. code-block:: python
#
#     fit = graph.fit_crack(phase, crack, n_random=512, n_refine=16)
#     fit.energies, fit.distance
#
# The search is random and can end in a poor optimum; pass an earlier fit with
# ``initial=[...]`` and compare the distances.
