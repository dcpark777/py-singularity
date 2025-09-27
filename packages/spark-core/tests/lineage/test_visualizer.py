"""Test module for lineage visualizer functionality."""

import pytest
from pathlib import Path
from unittest.mock import patch

from spark_core.lineage.visualizer import LineageVisualizer
from spark_core.lineage.graph import LineageGraph, Node, Edge, NodeType, EdgeType


class TestLineageVisualizer:
    """Test LineageVisualizer class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.visualizer = LineageVisualizer()
        self.graph = self._create_test_graph()
    
    def _create_test_graph(self) -> LineageGraph:
        """Create a test graph for visualization tests."""
        graph = LineageGraph("test_graph")
        
        # Add nodes
        node1 = Node("node1", "Data Source", NodeType.DATA_SOURCE)
        node2 = Node("node2", "Filter Operation", NodeType.FILTER)
        node3 = Node("node3", "Output Table", NodeType.OUTPUT)
        
        graph.add_node(node1)
        graph.add_node(node2)
        graph.add_node(node3)
        
        # Add edges
        edge1 = Edge("node1", "node2", EdgeType.DATA_FLOW)
        edge2 = Edge("node2", "node3", EdgeType.DATA_FLOW)
        
        graph.add_edge(edge1)
        graph.add_edge(edge2)
        
        return graph
    
    def test_to_dot(self):
        """Test converting graph to DOT format."""
        dot_content = self.visualizer.to_dot(self.graph)
        
        assert 'digraph "test_graph"' in dot_content
        assert 'rankdir=TB' in dot_content
        assert '"node1"' in dot_content
        assert '"node2"' in dot_content
        assert '"node3"' in dot_content
        assert '"node1" -> "node2"' in dot_content
        assert '"node2" -> "node3"' in dot_content
    
    def test_to_dot_with_file(self):
        """Test converting graph to DOT format and saving to file."""
        with patch("pathlib.Path.write_text") as mock_write:
            dot_content = self.visualizer.to_dot(self.graph, "test.dot")
            
            assert 'digraph "test_graph"' in dot_content
            mock_write.assert_called_once()
    
    def test_to_json(self):
        """Test converting graph to JSON format."""
        json_content = self.visualizer.to_json(self.graph)
        
        assert '"name": "test_graph"' in json_content
        assert '"nodes"' in json_content
        assert '"edges"' in json_content
    
    def test_to_json_with_file(self):
        """Test converting graph to JSON format and saving to file."""
        with patch("pathlib.Path.write_text") as mock_write:
            json_content = self.visualizer.to_json(self.graph, "test.json")
            
            assert '"name": "test_graph"' in json_content
            mock_write.assert_called_once()
    
    def test_to_mermaid(self):
        """Test converting graph to Mermaid format."""
        mermaid_content = self.visualizer.to_mermaid(self.graph)
        
        assert 'graph TD' in mermaid_content
        assert 'node1[Data Source]' in mermaid_content
        assert 'node2[Filter Operation]' in mermaid_content
        assert 'node3[Output Table]' in mermaid_content
        assert 'node1 --> node2' in mermaid_content
        assert 'node2 --> node3' in mermaid_content
    
    def test_to_mermaid_with_file(self):
        """Test converting graph to Mermaid format and saving to file."""
        with patch("pathlib.Path.write_text") as mock_write:
            mermaid_content = self.visualizer.to_mermaid(self.graph, "test.mmd")
            
            assert 'graph TD' in mermaid_content
            mock_write.assert_called_once()
    
    def test_to_html(self):
        """Test converting graph to HTML format."""
        html_content = self.visualizer.to_html(self.graph)
        
        assert '<!DOCTYPE html>' in html_content
        assert '<title>Lineage Graph: test_graph</title>' in html_content
        assert 'd3.js' in html_content
        assert 'test_graph' in html_content
    
    def test_to_html_with_file(self):
        """Test converting graph to HTML format and saving to file."""
        with patch("pathlib.Path.write_text") as mock_write:
            html_content = self.visualizer.to_html(self.graph, "test.html")
            
            assert '<!DOCTYPE html>' in html_content
            mock_write.assert_called_once()
    
    def test_get_node_color(self):
        """Test getting node colors for different types."""
        assert self.visualizer._get_node_color(NodeType.DATA_SOURCE) == 'lightblue'
        assert self.visualizer._get_node_color(NodeType.TRANSFORMATION) == 'lightgreen'
        assert self.visualizer._get_node_color(NodeType.OUTPUT) == 'lightcoral'
        assert self.visualizer._get_node_color(NodeType.JOIN) == 'lightyellow'
        assert self.visualizer._get_node_color(NodeType.FILTER) == 'lightpink'
        assert self.visualizer._get_node_color(NodeType.AGGREGATION) == 'lightgray'
        assert self.visualizer._get_node_color(NodeType.PROJECTION) == 'lightcyan'
        assert self.visualizer._get_node_color(NodeType.UNKNOWN) == 'white'
    
    def test_get_edge_style(self):
        """Test getting edge styles for different types."""
        assert self.visualizer._get_edge_style(EdgeType.DATA_FLOW) == 'color=black'
        assert self.visualizer._get_edge_style(EdgeType.DEPENDENCY) == 'color=gray, style=dashed'
        assert self.visualizer._get_edge_style(EdgeType.TRANSFORMATION) == 'color=blue'
    
    def test_get_mermaid_edge_style(self):
        """Test getting Mermaid edge styles for different types."""
        assert self.visualizer._get_mermaid_edge_style(EdgeType.DATA_FLOW) == '-->'
        assert self.visualizer._get_mermaid_edge_style(EdgeType.DEPENDENCY) == '-.->'
        assert self.visualizer._get_mermaid_edge_style(EdgeType.TRANSFORMATION) == '==>'
    
    def test_escape_label(self):
        """Test escaping labels for DOT format."""
        assert self.visualizer._escape_label('Test "quoted" label') == 'Test \\"quoted\\" label'
        assert self.visualizer._escape_label('Test\nnewline') == 'Test\\nnewline'
    
    def test_escape_mermaid_label(self):
        """Test escaping labels for Mermaid format."""
        assert self.visualizer._escape_mermaid_label('Test "quoted" label') == 'Test &quot;quoted&quot; label'
        assert self.visualizer._escape_mermaid_label('Test\nnewline') == 'Test<br/>newline'
