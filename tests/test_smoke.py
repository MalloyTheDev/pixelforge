"""Foundation smoke tests.

Pre-M0 the package is a documented scaffold, so these assert only that the
skeleton imports cleanly and the one committed-to interface (``Generator``)
behaves as an abstract base class. Real contract/round-trip tests arrive in M1
(see ``docs/roadmap/M0-M1-checklist.md``).
"""

from __future__ import annotations

import importlib

import pytest

MODULES = [
    "pixelforge",
    "pixelforge.core",
    "pixelforge.core.palette",
    "pixelforge.core.sprite",
    "pixelforge.core.animation",
    "pixelforge.core.asset",
    "pixelforge.specs",
    "pixelforge.specs.models",
    "pixelforge.generation",
    "pixelforge.generation.base",
    "pixelforge.generation.stub",
    "pixelforge.validation",
    "pixelforge.validation.rules",
    "pixelforge.validation.repair",
    "pixelforge.export",
    "pixelforge.export.sheet",
    "pixelforge.export.aseprite",
    "pixelforge.export.neutral",
    "pixelforge.eval",
    "pixelforge.eval.metrics",
]


@pytest.mark.parametrize("module_name", MODULES)
def test_module_imports(module_name: str) -> None:
    importlib.import_module(module_name)


def test_version_present() -> None:
    import pixelforge

    assert isinstance(pixelforge.__version__, str)


def test_generator_is_abstract() -> None:
    from pixelforge.generation import Generator

    with pytest.raises(TypeError):
        Generator()  # type: ignore[abstract]


def test_stub_generator_not_yet_implemented() -> None:
    from pixelforge.generation.stub import StubGenerator

    with pytest.raises(NotImplementedError):
        StubGenerator().generate(spec={})


def test_animation_vocabulary_frozen() -> None:
    from pixelforge.specs.models import ANIMATION_VOCABULARY

    assert "idle" in ANIMATION_VOCABULARY
    assert isinstance(ANIMATION_VOCABULARY, tuple)
