"""Import-only torch stub for E13 (no torch). Lets rcif.models import; any NN use raises.
Only the linear upstream model is used in table1_shortest_path, which never touches torch."""
float64 = "float64"
from torch import nn  # noqa
def _no(*a, **k):
    raise RuntimeError("torch stub: NN model not available in this environment")
as_tensor = manual_seed = ones = sum = _no
