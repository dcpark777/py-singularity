"""Test module for py-singularity."""

import pytest
from py_singularity import __version__


def test_version():
    """Test that version is defined."""
    assert __version__ == "0.1.0"


def test_import():
    """Test that the package can be imported."""
    import py_singularity
    assert py_singularity.__version__ == "0.1.0"
