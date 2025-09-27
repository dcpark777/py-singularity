# spark-core

Core functionality for Spark applications with advanced lineage analysis capabilities.

## Description

This package provides core utilities and functionality for building Spark-based data processing applications, including:

- **Spark Configuration Management**: Easy configuration setup and validation
- **Data Lineage Analysis**: Parse Spark physical plans and generate lineage graphs
- **Visualization Tools**: Export lineage graphs to multiple formats (DOT, Mermaid, HTML, JSON)

## Installation

```bash
# From the monorepo root
uv add spark-core
```

## Usage

### Spark Configuration

```python
from spark_core import SparkConfig, create_spark_config, validate_spark_config

# Create a configuration
config = create_spark_config(
    "my-spark-app",
    spark_sql_adaptive_enabled="true",
    spark_executor_memory="4g"
)

# Validate the configuration
errors = validate_spark_config(config)
if not errors:
    print("Configuration is valid!")
```

### Data Lineage Analysis

```python
from spark_core.lineage import (
    PhysicalPlanParser, 
    LineageGraphBuilder, 
    LineageVisualizer
)

# Parse Spark physical plan JSON
parser = PhysicalPlanParser()
plan_data = parser.parse_file("spark_plan.json")

# Extract data sources and operations
data_sources = parser.extract_data_sources(plan_data)
operations = parser.extract_operations(plan_data)

# Build lineage graph
builder = LineageGraphBuilder()
graph = builder.build_from_file("spark_plan.json", "my_lineage")

# Generate visualizations
visualizer = LineageVisualizer()
visualizer.to_dot(graph, "lineage.dot")      # For Graphviz
visualizer.to_mermaid(graph, "lineage.mmd")  # For Mermaid
visualizer.to_html(graph, "lineage.html")    # Interactive HTML
visualizer.to_json(graph, "lineage.json")    # JSON export
```

### Complete Example

```python
import json
from spark_core.lineage import PhysicalPlanParser, LineageGraphBuilder, LineageVisualizer

# Sample Spark physical plan
plan = {
    "nodeName": "Project",
    "child": {
        "nodeName": "Filter",
        "child": {
            "nodeName": "DataSource",
            "metadata": {"location": "/data/table"}
        }
    }
}

# Parse and build graph
parser = PhysicalPlanParser()
builder = LineageGraphBuilder()
visualizer = LineageVisualizer()

plan_data = parser.parse_string(json.dumps(plan))
graph = builder.build_from_string(json.dumps(plan), "sample")

# Generate interactive HTML visualization
html_content = visualizer.to_html(graph, "lineage.html")
print("Generated interactive lineage visualization!")
```

## Features

### Lineage Analysis
- Parse Spark physical plan JSON files
- Extract data sources, operations, and transformations
- Build comprehensive lineage graphs
- Support for complex nested plan structures

### Visualization Formats
- **DOT**: For Graphviz rendering
- **Mermaid**: For documentation and diagrams
- **HTML**: Interactive D3.js visualizations
- **JSON**: Machine-readable format

### Graph Analysis
- Cycle detection
- Topological ordering
- Node and edge type classification
- Dependency analysis

## Development

This package is part of the py-singularity monorepo. See the main README for development setup instructions.

### Running Tests

```bash
cd packages/spark-core
uv run pytest
```

### Example Script

Run the example script to see lineage functionality in action:

```bash
cd packages/spark-core
uv run python examples/lineage_example.py
```

## License

MIT License
