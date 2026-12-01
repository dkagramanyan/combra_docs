# Crack growth (combra.graph)

```{eval-rst}
.. module:: combra.graph
.. currentmodule:: combra.graph
```

A crack grown downwards in straight segments through the phase map of a labelled
micrograph: binder, carbide-binder boundary, carbide and carbide-carbide boundary.
At every step the cheapest chain of segments over a look-ahead is found exactly and
its first segment kept. A segment costs its length times the mean energy of the
cells under it plus a penalty for leaning; a turn between segments costs a bending
stiffness; binder costs more where its layer is thicker. Grains can be given an easy
direction (for example from an orientation map) along which carbide is cheaper.
See {doc}`/examples/crack_growth`.

```python
from combra import graph
```

```{versionchanged} 0.40.0
The crack graph of contour vertices and its shortest energy paths are removed;
`combra.graph` holds only the segment model.
```

## Growing a crack

```{eval-rst}
.. autosummary::
   :toctree: generated/
   :nosignatures:

   phase_map
   CrackEnergies
   grow_crack
   crack_distance
```

## Fitting to a known crack

```{eval-rst}
.. autosummary::
   :toctree: generated/
   :nosignatures:

   fit_crack
```

## Plotting

```{eval-rst}
.. autosummary::
   :toctree: generated/
   :nosignatures:

   plot_crack
```
