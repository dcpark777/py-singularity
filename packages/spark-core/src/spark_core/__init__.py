"""spark-core: Core functionality for Spark applications."""

from .config import SparkConfig, create_spark_config, validate_spark_config
from .lineage import (
    PhysicalPlanParser,
    LineageGraph,
    Node,
    Edge,
    LineageVisualizer
)

__version__ = "0.1.0"
__all__ = [
    "SparkConfig", 
    "create_spark_config", 
    "validate_spark_config",
    "PhysicalPlanParser",
    "LineageGraph",
    "Node",
    "Edge", 
    "LineageVisualizer"
]
