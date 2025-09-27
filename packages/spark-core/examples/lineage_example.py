#!/usr/bin/env python3
"""Example script demonstrating spark-core lineage functionality."""

import json
from spark_core.lineage import PhysicalPlanParser, LineageGraphBuilder, LineageVisualizer


def create_sample_spark_plan():
    """Create a sample Spark physical plan for demonstration."""
    return {
        "nodeName": "Project",
        "metadata": {
            "output": [{"name": "id", "type": "int"}, {"name": "name", "type": "string"}]
        },
        "child": {
            "nodeName": "Filter",
            "metadata": {
                "predicate": "age > 18"
            },
            "child": {
                "nodeName": "BroadcastHashJoin",
                "metadata": {
                    "joinType": "inner",
                    "joinCondition": "user.id = order.user_id"
                },
                "children": [
                    {
                        "nodeName": "DataSource",
                        "metadata": {
                            "location": "/data/users",
                            "format": "parquet"
                        }
                    },
                    {
                        "nodeName": "DataSource", 
                        "metadata": {
                            "location": "/data/orders",
                            "format": "parquet"
                        }
                    }
                ]
            }
        }
    }


def main():
    """Main function demonstrating lineage functionality."""
    print("🚀 Spark Core Lineage Example")
    print("=" * 50)
    
    # Create sample data
    sample_plan = create_sample_spark_plan()
    json_string = json.dumps(sample_plan, indent=2)
    
    print("\n📄 Sample Spark Physical Plan:")
    print(json_string)
    
    # Parse the plan
    print("\n🔍 Parsing Physical Plan...")
    parser = PhysicalPlanParser()
    parsed_plan = parser.parse_string(json_string)
    
    print(f"✅ Parsed plan with root node: {parsed_plan['nodeType']}")
    
    # Extract data sources
    data_sources = parser.extract_data_sources(parsed_plan)
    print(f"\n📊 Found {len(data_sources)} data sources:")
    for i, source in enumerate(data_sources, 1):
        print(f"  {i}. {source['type']} at {source['location']}")
    
    # Extract operations
    operations = parser.extract_operations(parsed_plan)
    print(f"\n⚙️  Found {len(operations)} operations:")
    for i, op in enumerate(operations, 1):
        print(f"  {i}. {op['type']}")
    
    # Build lineage graph
    print("\n🕸️  Building Lineage Graph...")
    builder = LineageGraphBuilder()
    graph = builder.build_from_string(json_string, "sample_lineage")
    
    print(f"✅ Built graph '{graph.name}' with {len(graph)} nodes and {len(graph.get_edges())} edges")
    
    # Show graph structure
    print("\n📈 Graph Structure:")
    for node in graph.get_nodes():
        children = graph.get_children(node.id)
        print(f"  {node.name} ({node.node_type.value}) -> {len(children)} children")
    
    # Generate visualizations
    print("\n🎨 Generating Visualizations...")
    visualizer = LineageVisualizer()
    
    # DOT format
    dot_content = visualizer.to_dot(graph)
    print("✅ Generated DOT format (for Graphviz)")
    
    # Mermaid format
    mermaid_content = visualizer.to_mermaid(graph)
    print("✅ Generated Mermaid format")
    
    # JSON format
    json_content = visualizer.to_json(graph)
    print("✅ Generated JSON format")
    
    # HTML format
    html_content = visualizer.to_html(graph)
    print("✅ Generated interactive HTML format")
    
    print("\n🎯 Example Usage:")
    print("""
# Parse a Spark physical plan JSON file
from spark_core.lineage import PhysicalPlanParser, LineageGraphBuilder, LineageVisualizer

parser = PhysicalPlanParser()
builder = LineageGraphBuilder()
visualizer = LineageVisualizer()

# Parse and build graph
plan_data = parser.parse_file("spark_plan.json")
graph = builder.build_from_file("spark_plan.json", "my_lineage")

# Generate visualizations
visualizer.to_dot(graph, "lineage.dot")      # For Graphviz
visualizer.to_mermaid(graph, "lineage.mmd")  # For Mermaid
visualizer.to_html(graph, "lineage.html")    # Interactive HTML
visualizer.to_json(graph, "lineage.json")    # JSON export
    """)


if __name__ == "__main__":
    main()
