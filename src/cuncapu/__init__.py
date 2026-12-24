"""CunCAPU — portable Vietnamese capitalization + punctuation restoration.

The ONNX model in models/ (cun-capu.onnx + vocab.json) is the product; this
package is an optional Python convenience wrapper. See README.md.
"""
from .features import (CASE_LABELS, PUNCT_LABELS, capu_syllables, nfc,
                       restore_from_labels)
from .infer import Restorer, TaggedSyllable

__version__ = "1.1.0"
__all__ = ["Restorer", "TaggedSyllable", "restore", "capu_syllables",
           "restore_from_labels", "PUNCT_LABELS", "CASE_LABELS", "nfc",
           "__version__"]

_restorer: Restorer | None = None
_restorer_key: tuple = (None, None)

def restore(text: str, model_path=None, model_dir=None, **kw) -> str:
    """Restore with a lazily-created, shared Restorer (re-created if the model path changes)."""
    global _restorer, _restorer_key
    if _restorer is None or (model_path, model_dir) != _restorer_key:
        _restorer = Restorer(model_path=model_path, model_dir=model_dir)
        _restorer_key = (model_path, model_dir)
    return _restorer.restore(text, **kw)
