"""Effects: what an operation is given and what it returns: the `Execution` of its run, and its `Succeeded`, and the `Fault` it raises when the outside world fails it."""
from core._execution import Fault, Execution, Succeeded

__all__ = ["Fault", "Execution", "Succeeded"]
