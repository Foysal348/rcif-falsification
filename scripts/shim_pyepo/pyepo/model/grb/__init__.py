"""Shim of pyepo.model.grb.shortestPathModel (pyepo 1.1.1): builds the identical Gurobi model
(_get_grid_arcs and _getModel copied verbatim); exposes only ._model, which is all rcif uses."""
from collections import defaultdict
import gurobipy as gp
from gurobipy import GRB


def _get_grid_arcs(grid):
    arcs = []
    for i in range(grid[0]):
        for j in range(grid[1] - 1):
            v = i * grid[1] + j
            arcs.append((v, v + 1))
        if i == grid[0] - 1:
            continue
        for j in range(grid[1]):
            v = i * grid[1] + j
            arcs.append((v, v + grid[1]))
    return arcs


class shortestPathModel:
    def __init__(self, grid):
        self.grid = grid
        self.arcs = _get_grid_arcs(grid)
        self._model, self.x = self._getModel()
        self._model.update()

    def _getModel(self):
        m = gp.Model("shortest path")
        x = m.addVars(self.arcs, name="x")
        m.modelSense = GRB.MINIMIZE
        out_arcs = defaultdict(list)
        in_arcs = defaultdict(list)
        for e in self.arcs:
            out_arcs[e[0]].append(e)
            in_arcs[e[1]].append(e)
        for i in range(self.grid[0]):
            for j in range(self.grid[1]):
                v = i * self.grid[1] + j
                expr = gp.quicksum(x[e] for e in in_arcs[v]) - gp.quicksum(x[e] for e in out_arcs[v])
                if i == 0 and j == 0:
                    m.addConstr(expr == -1)
                elif i == self.grid[0] - 1 and j == self.grid[1] - 1:
                    m.addConstr(expr == 1)
                else:
                    m.addConstr(expr == 0)
        return m, x
