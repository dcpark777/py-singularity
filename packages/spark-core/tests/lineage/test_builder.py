"""Test module for lineage graph builder functionality."""

import pytest
from unittest.mock import patch

from spark_core.lineage.builder import LineageGraphBuilder
from spark_core.lineage.graph import NodeType, EdgeType


class TestLineageGraphBuilder:
    """Test LineageGraphBuilder class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.builder = LineageGraphBuilder()
    
    def test_build_from_string(self):
        """Test building graph from JSON string."""
        json_data = {
            "nodeName": "Project",
            "child": {
                "nodeName": "DataSource",
                "metadata": {"location": "/data/table"}
            }
        }
        json_string = '{"nodeName": "Project", "child": {"nodeName": "DataSource", "metadata": {"location": "/data/table"}}}'
        
        graph = self.builder.build_from_string(json_string, "test_graph")
        
        assert graph.name == "test_graph"
        assert len(graph) == 2  # Project + DataSource
        assert len(graph.get_edges()) == 1
    
    def test_build_from_file(self):
        """Test building graph from file."""
        json_data = {
            "nodeName": "DataSource",
            "metadata": {"location": "/data/table"}
        }
        
        with patch("builtins.open", mock_open(read_data='{"nodeName": "DataSource", "metadata": {"location": "/data/table"}}')):
            with patch("pathlib.Path.exists", return_value=True):
                graph = self.builder.build_from_file("test.json", "test_graph")
                
                assert graph.name == "test_graph"
                assert len(graph) == 1
                assert len(graph.get_edges()) == 0
    
    def test_determine_node_type(self):
        """Test determining node types."""
        # Data source
        data_source_data = {"nodeType": "DataSource"}
        assert self.builder._determine_node_type(data_source_data) == NodeType.DATA_SOURCE
        
        # Join
        join_data = {"nodeType": "BroadcastHashJoin"}
        assert self.builder._determine_node_type(join_data) == NodeType.JOIN
        
        # Filter
        filter_data = {"nodeType": "Filter"}
        assert self.builder._determine_node_type(filter_data) == NodeType.FILTER
        
        # Aggregation
        agg_data = {"nodeType": "HashAggregate"}
        assert self.builder._determine_node_type(agg_data) == NodeType.AGGREGATION
        
        # Projection
        proj_data = {"nodeType": "Project"}
        assert self.builder._determine_node_type(proj_data) == NodeType.PROJECTION
        
        # Output
        output_data = {"nodeType": "Write"}
        assert self.builder._determine_node_type(output_data) == NodeType.OUTPUT
        
        # Unknown
        unknown_data = {"nodeType": "UnknownOperation"}
        assert self.builder._determine_node_type(unknown_data) == NodeType.TRANSFORMATION
    
    def test_generate_node_name(self):
        """Test generating node names."""
        # Data source with location
        data_source_data = {
            "nodeType": "DataSource",
            "metadata": {"location": "/data/table"}
        }
        name = self.builder._generate_node_name(data_source_data, NodeType.DATA_SOURCE)
        assert "Data Source: /data/table" in name
        
        # Join with type
        join_data = {
            "nodeType": "BroadcastHashJoin",
            "metadata": {"joinType": "inner"}
        }
        name = self.builder._generate_node_name(join_data, NodeType.JOIN)
        assert "Join (inner)" in name
        
        # Filter with predicate
        filter_data = {
            "nodeType": "Filter",
            "metadata": {"predicate": "age > 18"}
        }
        name = self.builder._generate_node_name(filter_data, NodeType.FILTER)
        assert "Filter: age > 18" in name
        
        # Aggregation with grouping keys
        agg_data = {
            "nodeType": "HashAggregate",
            "metadata": {"groupingKeys": ["department", "region"]}
        }
        name = self.builder._generate_node_name(agg_data, NodeType.AGGREGATION)
        assert "Group By: department, region" in name
    
    def test_add_node_properties(self):
        """Test adding properties to nodes."""
        from spark_core.lineage.graph import Node
        
        node = Node("test", "Test", NodeType.DATA_SOURCE)
        node_data = {
            "metadata": {
                "location": "/data/table",
                "output": [{"name": "id", "type": "int"}],
                "numPartitions": 4
            }
        }
        
        self.builder._add_node_properties(node, node_data)
        
        assert node.get_property("location") == "/data/table"
        assert node.get_property("partitions") == 4
        assert node.get_property("output_schema") == [{"name": "id", "type": "int"}]
    
    def test_has_path(self):
        """Test path detection between nodes."""
        from spark_core.lineage.graph import LineageGraph, Node, Edge
        
        graph = LineageGraph("test")
        
        node1 = Node("node1", "Node 1", NodeType.DATA_SOURCE)
        node2 = Node("node2", "Node 2", NodeType.TRANSFORMATION)
        node3 = Node("node3", "Node 3", NodeType.OUTPUT)
        
        graph.add_node(node1)
        graph.add_node(node2)
        graph.add_node(node3)
        
        graph.add_edge(Edge("node1", "node2", EdgeType.DATA_FLOW))
        graph.add_edge(Edge("node2", "node3", EdgeType.DATA_FLOW))
        
        assert self.builder._has_path(graph, "node1", "node3")
        assert not self.builder._has_path(graph, "node3", "node1")
        assert not self.builder._has_path(graph, "node1", "nonexistent")
    
    def test_remove_redundant_edges(self):
        """Test removing redundant edges."""
        from spark_core.lineage.graph import LineageGraph, Node, Edge
        
        graph = LineageGraph("test")
        
        node1 = Node("node1", "Node 1", NodeType.DATA_SOURCE)
        node2 = Node("node2", "Node 2", NodeType.TRANSFORMATION)
        
        graph.add_node(node1)
        graph.add_node(node2)
        
        # Add duplicate edges
        graph.add_edge(Edge("node1", "node2", EdgeType.DATA_FLOW))
        graph.add_edge(Edge("node1", "node2", EdgeType.DATA_FLOW))
        
        assert len(graph.get_edges()) == 2
        
        self.builder._remove_redundant_edges(graph)
        
        assert len(graph.get_edges()) == 1


def mock_open(read_data):
    """Mock open function for testing."""
    from unittest.mock import mock_open as _mock_open
    return _mock_open(read_data=read_data)
