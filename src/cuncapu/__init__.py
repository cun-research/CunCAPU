"""CunCAPU: Vietnamese capitalization and punctuation restoration.

All work is done in Rust (`cuncapu._core`, source in rust/); this file only gives it a Python face.
The model is found in this order: model_path / model_dir, $CUNCAPU_MODEL_DIR, $CUNCAPU_MODEL_PATH, the model in
this package, ./models/cuncapu, ./models.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from . import _core
from ._core import CASE_LABELS, PUNCT_LABELS, __version__, nfc

__all__ = ["Restorer", "TaggedSyllable", "restore", "PUNCT_LABELS", "CASE_LABELS", "nfc", "__version__"]
_MODELS = Path(__file__).parent / "models"
_StrPath = str | os.PathLike[str]


@dataclass(frozen=True)
class TaggedSyllable:
    syllable: str  # lowercase
    punct: str     # mark behind it, one of PUNCT_LABELS
    case: str      # one of CASE_LABELS


class Restorer:
    """One model in memory. Threads may share it. threads: for restore_batch; 0 = all of the processor."""

    def __init__(self, model_path: _StrPath | None = None, model_dir: _StrPath | None = None, threads: int = 0):
        self._model: _core.Model | None = _core.Model(model_path, model_dir, _MODELS)
        self.threads = threads

    def _use(self) -> _core.Model:
        if self._model is None:
            raise ValueError("this Restorer is closed")
        return self._model

    def restore(self, text: str, mode: str = "restore", capitalize_first: bool | None = None,
                ensure_final_period: bool = False, join_lines: bool | None = None) -> str:
        """The text with marks and capitals; nothing else changes. URLs, e-mail addresses and code are copied.

        mode: "restore"; "preserve" only adds marks and capitals; "stream" is "preserve" for a piece of text that
            may start and end inside a sentence: no mark at the end, no capital at the start.
        capitalize_first: capital letter at the start (default: yes, not in stream mode).
        ensure_final_period: a line that ends without . ? ! gets a period (not in stream mode).
        join_lines: None: the model sees the line breaks and decides for each one if a sentence ends there (not in
            stream mode: there every line is read alone). True: a line break is a space. False: every line alone.
        """
        return self._use().restore([text], mode, capitalize_first, ensure_final_period, join_lines, 1)[0]

    def restore_batch(self, texts: list[str], mode: str = "restore", capitalize_first: bool | None = None,
                      ensure_final_period: bool = False, join_lines: bool | None = None) -> list[str]:
        return self._use().restore(list(texts), mode, capitalize_first, ensure_final_period, join_lines, self.threads)

    def tag(self, text: str) -> list[TaggedSyllable]:
        """The labels of the model for every syllable outside of code, URLs and e-mail addresses."""
        return [TaggedSyllable(*t) for t in self._use().tag(text)]

    def model_info(self) -> dict:
        return self._use().info()

    def close(self) -> None:
        self._model = None

    def __enter__(self) -> Restorer:
        return self

    def __exit__(self, *exc) -> None:
        self.close()


_shared: tuple[tuple, Restorer] | None = None


def restore(text: str, model_path: _StrPath | None = None, model_dir: _StrPath | None = None, **options) -> str:
    """Restorer.restore with a model that is loaded once."""
    global _shared
    if _shared is None or _shared[0] != (model_path, model_dir):
        _shared = (model_path, model_dir), Restorer(model_path, model_dir)
    return _shared[1].restore(text, **options)
