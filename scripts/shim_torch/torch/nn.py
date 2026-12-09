class Module:
    def __init__(self, *a, **k):
        raise RuntimeError("torch stub: NN model not available")
def _no(*a, **k):
    raise RuntimeError("torch stub")
Linear = Tanh = Sequential = _no
