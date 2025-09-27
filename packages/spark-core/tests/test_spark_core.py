"""Test module for spark-core package."""

import pytest
from spark_core import __version__


def test_version():
    """Test that version is defined."""
    assert __version__ == "0.1.0"


def test_import():
    """Test that the package can be imported."""
    import spark_core
    assert spark_core.__version__ == "0.1.0"
