"""Lineage graph data structures."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set
from enum import Enum


class NodeType(Enum):
    """Types of nodes in the lineage graph."""
    DATA_SOURCE = "data_source"
    TRANSFORMATION = "transformation"
    OUTPUT = "output"
    JOIN = "join"
    FILTER = "filter"
    AGGREGATION = "aggregation"
    PROJECTION = "projection"
    UNKNOWN = "unknown"


class EdgeType(Enum):
    """Types of edges in the lineage graph."""
    DATA_FLOW = "data_flow"
    DEPENDENCY = "dependency"
    TRANSFORMATION = "transformation"


@dataclass
class Node:
    """Represents a node in the lineage graph."""
    
    id: str
    name: str
    node_type: NodeType
    metadata: Dict[str, Any] = field(default_factory=dict)
    properties: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate node after initialization."""
        if not self.id:
            raise ValueError("Node ID cannot be empty")
        if not self.name:
            raise ValueError("Node name cannot be empty")
    
    def add_property(self, key: str, value: Any) -> None:
        """Add a property to the node.
        
        Args:
            key: Property key
            value: Property value
        """
        self.properties[key] = value
    
    def get_property(self, key: str, default: Any = None) -> Any:
        """Get a property from the node.
        
        Args:
            key: Property key
            default: Default value if key not found
            
        Returns:
            Property value or default
        """
        return self.properties.get(key, default)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert node to dictionary representation.
        
        Returns:
            Dictionary representation of the node
        """
        return {
            "id": self.id,
            "name": self.name,
            "type": self.node_type.value,
            "metadata": self.metadata,
            "properties": self.properties
        }


@dataclass
class Edge:
    """Represents an edge in the lineage graph."""
    
    source_id: str
    target_id: str
    edge_type: EdgeType
    metadata: Dict[str, Any] = field(default_factory=dict)
    properties: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate edge after initialization."""
        if not self.source_id:
            raise ValueError("Source ID cannot be empty")
        if not self.target_id:
            raise ValueError("Target ID cannot be empty")
        if self.source_id == self.target_id:
            raise ValueError("Source and target IDs cannot be the same")
    
    def add_property(self, key: str, value: Any) -> None:
        """Add a property to the edge.
        
        Args:
            key: Property key
            value: Property value
        """
        self.properties[key] = value
    
    def get_property(self, key: str, default: Any = None) -> Any:
        """Get a property from the edge.
        
        Args:
            key: Property key
            default: Default value if key not found
            
        Returns:
            Property value or default
        """
        return self.properties.get(key, default)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert edge to dictionary representation.
        
        Returns:
            Dictionary representation of the edge
        """
        return {
            "source": self.source_id,
            "target": self.target_id,
            "type": self.edge_type.value,
            "metadata": self.metadata,
            "properties": self.properties
        }


class LineageGraph:
    """Represents a lineage graph with nodes and edges."""
    
    def __init__(self, name: str = "lineage_graph"):
        """Initialize the lineage graph.
        
        Args:
            name: Name of the graph
        """
        self.name = name
        self._nodes: Dict[str, Node] = {}
        self._edges: List[Edge] = []
        self._adjacency_list: Dict[str, Set[str]] = {}
    
    def add_node(self, node: Node) -> None:
        """Add a node to the graph.
        
        Args:
            node: Node to add
            
        Raises:
            ValueError: If node with same ID already exists
        """
        if node.id in self._nodes:
            raise ValueError(f"Node with ID '{node.id}' already exists")
        
        self._nodes[node.id] = node
        self._adjacency_list[node.id] = set()
    
    def add_edge(self, edge: Edge) -> None:
        """Add an edge to the graph.
        
        Args:
            edge: Edge to add
            
        Raises:
            ValueError: If source or target node doesn't exist
        """
        if edge.source_id not in self._nodes:
            raise ValueError(f"Source node '{edge.source_id}' does not exist")
        if edge.target_id not in self._nodes:
            raise ValueError(f"Target node '{edge.target_id}' does not exist")
        
        self._edges.append(edge)
        self._adjacency_list[edge.source_id].add(edge.target_id)
    
    def get_node(self, node_id: str) -> Optional[Node]:
        """Get a node by ID.
        
        Args:
            node_id: Node ID
            
        Returns:
            Node if found, None otherwise
        """
        return self._nodes.get(node_id)
    
    def get_nodes(self) -> List[Node]:
        """Get all nodes in the graph.
        
        Returns:
            List of all nodes
        """
        return list(self._nodes.values())
    
    def get_edges(self) -> List[Edge]:
        """Get all edges in the graph.
        
        Returns:
            List of all edges
        """
        return self._edges.copy()
    
    def get_children(self, node_id: str) -> List[Node]:
        """Get child nodes of a given node.
        
        Args:
            node_id: Parent node ID
            
        Returns:
            List of child nodes
        """
        if node_id not in self._adjacency_list:
            return []
        
        child_ids = self._adjacency_list[node_id]
        return [self._nodes[child_id] for child_id in child_ids if child_id in self._nodes]
    
    def get_parents(self, node_id: str) -> List[Node]:
        """Get parent nodes of a given node.
        
        Args:
            node_id: Child node ID
            
        Returns:
            List of parent nodes
        """
        parents = []
        for edge in self._edges:
            if edge.target_id == node_id:
                parent_node = self._nodes.get(edge.source_id)
                if parent_node:
                    parents.append(parent_node)
        return parents
    
    def get_nodes_by_type(self, node_type: NodeType) -> List[Node]:
        """Get all nodes of a specific type.
        
        Args:
            node_type: Type of nodes to retrieve
            
        Returns:
            List of nodes of the specified type
        """
        return [node for node in self._nodes.values() if node.node_type == node_type]
    
    def get_edges_by_type(self, edge_type: EdgeType) -> List[Edge]:
        """Get all edges of a specific type.
        
        Args:
            edge_type: Type of edges to retrieve
            
        Returns:
            List of edges of the specified type
        """
        return [edge for edge in self._edges if edge.edge_type == edge_type]
    
    def has_cycle(self) -> bool:
        """Check if the graph contains cycles.
        
        Returns:
            True if cycle exists, False otherwise
        """
        visited = set()
        rec_stack = set()
        
        def _has_cycle_util(node_id: str) -> bool:
            visited.add(node_id)
            rec_stack.add(node_id)
            
            for child_id in self._adjacency_list.get(node_id, set()):
                if child_id not in visited:
                    if _has_cycle_util(child_id):
                        return True
                elif child_id in rec_stack:
                    return True
            
            rec_stack.remove(node_id)
            return False
        
        for node_id in self._nodes:
            if node_id not in visited:
                if _has_cycle_util(node_id):
                    return True
        
        return False
    
    def get_topological_order(self) -> List[str]:
        """Get nodes in topological order.
        
        Returns:
            List of node IDs in topological order
            
        Raises:
            ValueError: If graph contains cycles
        """
        if self.has_cycle():
            raise ValueError("Cannot get topological order: graph contains cycles")
        
        visited = set()
        stack = []
        
        def _topological_sort_util(node_id: str) -> None:
            visited.add(node_id)
            for child_id in self._adjacency_list.get(node_id, set()):
                if child_id not in visited:
                    _topological_sort_util(child_id)
            stack.append(node_id)
        
        for node_id in self._nodes:
            if node_id not in visited:
                _topological_sort_util(node_id)
        
        return stack[::-1]  # Reverse to get correct order
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert graph to dictionary representation.
        
        Returns:
            Dictionary representation of the graph
        """
        return {
            "name": self.name,
            "nodes": [node.to_dict() for node in self._nodes.values()],
            "edges": [edge.to_dict() for edge in self._edges]
        }
    
    def __len__(self) -> int:
        """Get the number of nodes in the graph."""
        return len(self._nodes)
    
    def __contains__(self, node_id: str) -> bool:
        """Check if a node exists in the graph."""
        return node_id in self._nodes
