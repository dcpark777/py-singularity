"""Test module for lineage graph functionality."""

import pytest

from spark_core.lineage.graph import (
    LineageGraph, Node, Edge, NodeType, EdgeType
)


class TestNode:
    """Test Node class."""
    
    def test_node_creation(self):
        """Test node creation."""
        node = Node(
            id="test_node",
            name="Test Node",
            node_type=NodeType.DATA_SOURCE,
            metadata={"location": "/data"}
        )
        
        assert node.id == "test_node"
        assert node.name == "Test Node"
        assert node.node_type == NodeType.DATA_SOURCE
        assert node.metadata["location"] == "/data"
    
    def test_node_empty_id(self):
        """Test node creation with empty ID."""
        with pytest.raises(ValueError, match="Node ID cannot be empty"):
            Node(id="", name="Test", node_type=NodeType.DATA_SOURCE)
    
    def test_node_empty_name(self):
        """Test node creation with empty name."""
        with pytest.raises(ValueError, match="Node name cannot be empty"):
            Node(id="test", name="", node_type=NodeType.DATA_SOURCE)
    
    def test_add_property(self):
        """Test adding properties to node."""
        node = Node("test", "Test", NodeType.DATA_SOURCE)
        node.add_property("key", "value")
        
        assert node.get_property("key") == "value"
        assert node.get_property("nonexistent", "default") == "default"
    
    def test_to_dict(self):
        """Test converting node to dictionary."""
        node = Node("test", "Test", NodeType.DATA_SOURCE)
        node.add_property("key", "value")
        
        node_dict = node.to_dict()
        
        assert node_dict["id"] == "test"
        assert node_dict["name"] == "Test"
        assert node_dict["type"] == "data_source"
        assert node_dict["properties"]["key"] == "value"


class TestEdge:
    """Test Edge class."""
    
    def test_edge_creation(self):
        """Test edge creation."""
        edge = Edge(
            source_id="source",
            target_id="target",
            edge_type=EdgeType.DATA_FLOW
        )
        
        assert edge.source_id == "source"
        assert edge.target_id == "target"
        assert edge.edge_type == EdgeType.DATA_FLOW
    
    def test_edge_empty_source(self):
        """Test edge creation with empty source."""
        with pytest.raises(ValueError, match="Source ID cannot be empty"):
            Edge(source_id="", target_id="target", edge_type=EdgeType.DATA_FLOW)
    
    def test_edge_empty_target(self):
        """Test edge creation with empty target."""
        with pytest.raises(ValueError, match="Target ID cannot be empty"):
            Edge(source_id="source", target_id="", edge_type=EdgeType.DATA_FLOW)
    
    def test_edge_same_source_target(self):
        """Test edge creation with same source and target."""
        with pytest.raises(ValueError, match="Source and target IDs cannot be the same"):
            Edge(source_id="same", target_id="same", edge_type=EdgeType.DATA_FLOW)
    
    def test_to_dict(self):
        """Test converting edge to dictionary."""
        edge = Edge("source", "target", EdgeType.DATA_FLOW)
        edge.add_property("weight", 1.0)
        
        edge_dict = edge.to_dict()
        
        assert edge_dict["source"] == "source"
        assert edge_dict["target"] == "target"
        assert edge_dict["type"] == "data_flow"
        assert edge_dict["properties"]["weight"] == 1.0


class TestLineageGraph:
    """Test LineageGraph class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.graph = LineageGraph("test_graph")
    
    def test_graph_creation(self):
        """Test graph creation."""
        assert self.graph.name == "test_graph"
        assert len(self.graph) == 0
    
    def test_add_node(self):
        """Test adding nodes to graph."""
        node = Node("node1", "Node 1", NodeType.DATA_SOURCE)
        self.graph.add_node(node)
        
        assert len(self.graph) == 1
        assert "node1" in self.graph
        assert self.graph.get_node("node1") == node
    
    def test_add_duplicate_node(self):
        """Test adding duplicate node."""
        node1 = Node("node1", "Node 1", NodeType.DATA_SOURCE)
        node2 = Node("node1", "Node 2", NodeType.TRANSFORMATION)
        
        self.graph.add_node(node1)
        
        with pytest.raises(ValueError, match="Node with ID 'node1' already exists"):
            self.graph.add_node(node2)
    
    def test_add_edge(self):
        """Test adding edges to graph."""
        node1 = Node("node1", "Node 1", NodeType.DATA_SOURCE)
        node2 = Node("node2", "Node 2", NodeType.TRANSFORMATION)
        
        self.graph.add_node(node1)
        self.graph.add_node(node2)
        
        edge = Edge("node1", "node2", EdgeType.DATA_FLOW)
        self.graph.add_edge(edge)
        
        assert len(self.graph.get_edges()) == 1
        assert len(self.graph.get_children("node1")) == 1
        assert len(self.graph.get_parents("node2")) == 1
    
    def test_add_edge_nonexistent_source(self):
        """Test adding edge with nonexistent source."""
        node = Node("node1", "Node 1", NodeType.DATA_SOURCE)
        self.graph.add_node(node)
        
        edge = Edge("nonexistent", "node1", EdgeType.DATA_FLOW)
        
        with pytest.raises(ValueError, match="Source node 'nonexistent' does not exist"):
            self.graph.add_edge(edge)
    
    def test_add_edge_nonexistent_target(self):
        """Test adding edge with nonexistent target."""
        node = Node("node1", "Node 1", NodeType.DATA_SOURCE)
        self.graph.add_node(node)
        
        edge = Edge("node1", "nonexistent", EdgeType.DATA_FLOW)
        
        with pytest.raises(ValueError, match="Target node 'nonexistent' does not exist"):
            self.graph.add_edge(edge)
    
    def test_get_nodes_by_type(self):
        """Test getting nodes by type."""
        node1 = Node("node1", "Node 1", NodeType.DATA_SOURCE)
        node2 = Node("node2", "Node 2", NodeType.TRANSFORMATION)
        node3 = Node("node3", "Node 3", NodeType.DATA_SOURCE)
        
        self.graph.add_node(node1)
        self.graph.add_node(node2)
        self.graph.add_node(node3)
        
        data_sources = self.graph.get_nodes_by_type(NodeType.DATA_SOURCE)
        transformations = self.graph.get_nodes_by_type(NodeType.TRANSFORMATION)
        
        assert len(data_sources) == 2
        assert len(transformations) == 1
        assert node1 in data_sources
        assert node3 in data_sources
        assert node2 in transformations
    
    def test_get_edges_by_type(self):
        """Test getting edges by type."""
        node1 = Node("node1", "Node 1", NodeType.DATA_SOURCE)
        node2 = Node("node2", "Node 2", NodeType.TRANSFORMATION)
        node3 = Node("node3", "Node 3", NodeType.OUTPUT)
        
        self.graph.add_node(node1)
        self.graph.add_node(node2)
        self.graph.add_node(node3)
        
        edge1 = Edge("node1", "node2", EdgeType.DATA_FLOW)
        edge2 = Edge("node2", "node3", EdgeType.DATA_FLOW)
        edge3 = Edge("node1", "node3", EdgeType.DEPENDENCY)
        
        self.graph.add_edge(edge1)
        self.graph.add_edge(edge2)
        self.graph.add_edge(edge3)
        
        data_flow_edges = self.graph.get_edges_by_type(EdgeType.DATA_FLOW)
        dependency_edges = self.graph.get_edges_by_type(EdgeType.DEPENDENCY)
        
        assert len(data_flow_edges) == 2
        assert len(dependency_edges) == 1
    
    def test_has_cycle_no_cycle(self):
        """Test cycle detection with no cycles."""
        node1 = Node("node1", "Node 1", NodeType.DATA_SOURCE)
        node2 = Node("node2", "Node 2", NodeType.TRANSFORMATION)
        node3 = Node("node3", "Node 3", NodeType.OUTPUT)
        
        self.graph.add_node(node1)
        self.graph.add_node(node2)
        self.graph.add_node(node3)
        
        self.graph.add_edge(Edge("node1", "node2", EdgeType.DATA_FLOW))
        self.graph.add_edge(Edge("node2", "node3", EdgeType.DATA_FLOW))
        
        assert not self.graph.has_cycle()
    
    def test_has_cycle_with_cycle(self):
        """Test cycle detection with cycles."""
        node1 = Node("node1", "Node 1", NodeType.DATA_SOURCE)
        node2 = Node("node2", "Node 2", NodeType.TRANSFORMATION)
        
        self.graph.add_node(node1)
        self.graph.add_node(node2)
        
        self.graph.add_edge(Edge("node1", "node2", EdgeType.DATA_FLOW))
        self.graph.add_edge(Edge("node2", "node1", EdgeType.DATA_FLOW))
        
        assert self.graph.has_cycle()
    
    def test_topological_order(self):
        """Test topological ordering."""
        node1 = Node("node1", "Node 1", NodeType.DATA_SOURCE)
        node2 = Node("node2", "Node 2", NodeType.TRANSFORMATION)
        node3 = Node("node3", "Node 3", NodeType.OUTPUT)
        
        self.graph.add_node(node1)
        self.graph.add_node(node2)
        self.graph.add_node(node3)
        
        self.graph.add_edge(Edge("node1", "node2", EdgeType.DATA_FLOW))
        self.graph.add_edge(Edge("node2", "node3", EdgeType.DATA_FLOW))
        
        order = self.graph.get_topological_order()
        
        assert order[0] == "node1"
        assert order[1] == "node2"
        assert order[2] == "node3"
    
    def test_topological_order_with_cycle(self):
        """Test topological ordering with cycle."""
        node1 = Node("node1", "Node 1", NodeType.DATA_SOURCE)
        node2 = Node("node2", "Node 2", NodeType.TRANSFORMATION)
        
        self.graph.add_node(node1)
        self.graph.add_node(node2)
        
        self.graph.add_edge(Edge("node1", "node2", EdgeType.DATA_FLOW))
        self.graph.add_edge(Edge("node2", "node1", EdgeType.DATA_FLOW))
        
        with pytest.raises(ValueError, match="Cannot get topological order: graph contains cycles"):
            self.graph.get_topological_order()
    
    def test_to_dict(self):
        """Test converting graph to dictionary."""
        node = Node("node1", "Node 1", NodeType.DATA_SOURCE)
        self.graph.add_node(node)
        
        graph_dict = self.graph.to_dict()
        
        assert graph_dict["name"] == "test_graph"
        assert len(graph_dict["nodes"]) == 1
        assert len(graph_dict["edges"]) == 0
        assert graph_dict["nodes"][0]["id"] == "node1"
