This folder contains code copied verbatim from PyEPO 1.1.1, specifically `pyepo.data.shortestpath.genData` and the model construction of `pyepo.model.grb.shortestPathModel`.

PyEPO was written by Bo Tang and is released under the MIT License (https://github.com/khalil-research/PyEPO).

The copy exists only because PyEPO's package import requires torch, which the gurobipy-13 environment does not have. On seed 5, running with the real PyEPO 1.1.1 package gives results identical to running with this shim.
