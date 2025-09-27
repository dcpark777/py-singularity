"""Graph generation logic for creating lineage graphs from Spark physical plans."""

import logging
from typing import Any, Dict, List, Optional, Set
from uuid import uuid4

from .parser import PhysicalPlanParser
from .graph import LineageGraph, Node, Edge, NodeType, EdgeType

logger = logging.getLogger(__name__)


class LineageGraphBuilder:
    """Builder for creating lineage graphs from Spark physical plans."""
    
    def __init__(self):
        """Initialize the graph builder."""
        self.parser = PhysicalPlanParser()
        self.logger = logger
    
    def build_from_file(self, file_path: str, graph_name: Optional[str] = None) -> LineageGraph:
        """Build a lineage graph from a Spark physical plan JSON file.
        
        Args:
            file_path: Path to the JSON file
            graph_name: Optional name for the graph
            
        Returns:
            Constructed lineage graph
        """
        plan_data = self.parser.parse_file(file_path)
        return self._build_graph(plan_data, graph_name or f"graph_{uuid4().hex[:8]}")
    
    def build_from_string(self, json_string: str, graph_name: Optional[str] = None) -> LineageGraph:
        """Build a lineage graph from a Spark physical plan JSON string.
        
        Args:
            json_string: JSON string containing the physical plan
            graph_name: Optional name for the graph
            
        Returns:
            Constructed lineage graph
        """
        plan_data = self.parser.parse_string(json_string)
        return self._build_graph(plan_data, graph_name or f"graph_{uuid4().hex[:8]}")
    
    def _build_graph(self, plan_data: Dict[str, Any], graph_name: str) -> LineageGraph:
        """Build a lineage graph from parsed plan data.
        
        Args:
            plan_data: Parsed physical plan data
            graph_name: Name for the graph
            
        Returns:
            Constructed lineage graph
        """
        graph = LineageGraph(graph_name)
        node_counter = 0
        
        def _process_node(node_data: Dict[str, Any], parent_id: Optional[str] = None) -> str:
            """Process a node and its children recursively.
            
            Args:
                node_data: Node data from the plan
                parent_id: ID of the parent node
                
            Returns:
                ID of the processed node
            """
            nonlocal node_counter
            node_counter += 1
            
            node_id = f"node_{node_counter}"
            node_type = self._determine_node_type(node_data)
            node_name = self._generate_node_name(node_data, node_type)
            
            # Create node
            node = Node(
                id=node_id,
                name=node_name,
                node_type=node_type,
                metadata=node_data.get("metadata", {})
            )
            
            # Add node-specific properties
            self._add_node_properties(node, node_data)
            
            graph.add_node(node)
            
            # Add edge from parent if exists
            if parent_id:
                edge = Edge(
                    source_id=parent_id,
                    target_id=node_id,
                    edge_type=EdgeType.DATA_FLOW
                )
                graph.add_edge(edge)
            
            # Process children
            for child_data in node_data.get("children", []):
                child_id = _process_node(child_data, node_id)
            
            return node_id
        
        # Start processing from root
        _process_node(plan_data)
        
        # Post-process the graph
        self._post_process_graph(graph)
        
        return graph
    
    def _determine_node_type(self, node_data: Dict[str, Any]) -> NodeType:
        """Determine the type of a node based on its data.
        
        Args:
            node_data: Node data from the plan
            
        Returns:
            Determined node type
        """
        node_type_str = node_data.get("nodeType", "").lower()
        
        # Data source patterns
        if any(pattern in node_type_str for pattern in [
            "datasource", "filescan", "tablescan", "hivescan", 
            "jdbcscan", "kafkascan", "deltascan"
        ]):
            return NodeType.DATA_SOURCE
        
        # Join patterns
        if any(pattern in node_data for pattern in ["join", "broadcasthashjoin", "sortmergejoin"]):
            return NodeType.JOIN
        
        # Filter patterns
        if any(pattern in node_type_str for pattern in ["filter", "where"]):
            return NodeType.FILTER
        
        # Aggregation patterns
        if any(pattern in node_type_str for pattern in [
            "aggregate", "hashaggregate", "sortaggregate", "groupby"
        ]):
            return NodeType.AGGREGATION
        
        # Projection patterns
        if any(pattern in node_type_str for pattern in [
            "project", "select", "columnar"
        ]):
            return NodeType.PROJECTION
        
        # Output patterns
        if any(pattern in node_type_str for pattern in [
            "write", "save", "insert", "output"
        ]):
            return NodeType.OUTPUT
        
        # Default to transformation
        return NodeType.TRANSFORMATION
    
    def _generate_node_name(self, node_data: Dict[str, Any], node_type: NodeType) -> str:
        """Generate a human-readable name for a node.
        
        Args:
            node_data: Node data from the plan
            node_type: Type of the node
            
        Returns:
            Generated node name
        """
        node_type_str = node_data.get("nodeType", "Unknown")
        metadata = node_data.get("metadata", {})
        
        if node_type == NodeType.DATA_SOURCE:
            # Try to extract table/file name
            location = self.parser._extract_location(node_data)
            if location:
                return f"Data Source: {location}"
            return f"Data Source: {node_type_str}"
        
        elif node_type == NodeType.JOIN:
            join_type = metadata.get("joinType", "inner")
            return f"Join ({join_type})"
        
        elif node_type == NodeType.FILTER:
            predicate = metadata.get("predicate", "")
            if predicate:
                return f"Filter: {predicate[:50]}..."
            return "Filter"
        
        elif node_type == NodeType.AGGREGATION:
            grouping_keys = metadata.get("groupingKeys", [])
            if grouping_keys:
                return f"Group By: {', '.join(grouping_keys[:3])}"
            return "Aggregation"
        
        elif node_type == NodeType.OUTPUT:
            output_format = metadata.get("format", "unknown")
            return f"Output ({output_format})"
        
        else:
            return node_type_str
    
    def _add_node_properties(self, node: Node, node_data: Dict[str, Any]) -> None:
        """Add specific properties to a node based on its type and data.
        
        Args:
            node: Node to add properties to
            node_data: Original node data
        """
        metadata = node_data.get("metadata", {})
        
        # Add common properties
        if "output" in metadata:
            node.add_property("output_schema", metadata["output"])
        
        if "statistics" in metadata:
            node.add_property("statistics", metadata["statistics"])
        
        if "numPartitions" in metadata:
            node.add_property("partitions", metadata["numPartitions"])
        
        # Type-specific properties
        if node.node_type == NodeType.DATA_SOURCE:
            location = self.parser._extract_location(node_data)
            if location:
                node.add_property("location", location)
        
        elif node.node_type == NodeType.JOIN:
            if "joinType" in metadata:
                node.add_property("join_type", metadata["joinType"])
            if "joinCondition" in metadata:
                node.add_property("join_condition", metadata["joinCondition"])
        
        elif node.node_type == NodeType.FILTER:
            if "predicate" in metadata:
                node.add_property("predicate", metadata["predicate"])
        
        elif node.node_type == NodeType.AGGREGATION:
            if "groupingKeys" in metadata:
                node.add_property("grouping_keys", metadata["groupingKeys"])
            if "aggregateExpressions" in metadata:
                node.add_property("aggregate_expressions", metadata["aggregateExpressions"])
    
    def _post_process_graph(self, graph: LineageGraph) -> None:
        """Post-process the graph to add additional relationships and optimizations.
        
        Args:
            graph: Graph to post-process
        """
        # Add dependency edges for non-adjacent nodes that have data dependencies
        self._add_dependency_edges(graph)
        
        # Optimize graph structure
        self._optimize_graph(graph)
    
    def _add_dependency_edges(self, graph: LineageGraph) -> None:
        """Add dependency edges for nodes that have indirect dependencies.
        
        Args:
            graph: Graph to add dependency edges to
        """
        # This is a simplified implementation
        # In a real scenario, you might analyze column dependencies, 
        # data lineage, etc.
        
        for node in graph.get_nodes():
            if node.node_type == NodeType.DATA_SOURCE:
                # Find nodes that might depend on this data source
                for other_node in graph.get_nodes():
                    if (other_node.id != node.id and 
                        other_node.node_type in [NodeType.TRANSFORMATION, NodeType.JOIN]):
                        # Check if there's already a path between them
                        if not self._has_path(graph, node.id, other_node.id):
                            # Add dependency edge
                            edge = Edge(
                                source_id=node.id,
                                target_id=other_node.id,
                                edge_type=EdgeType.DEPENDENCY
                            )
                            try:
                                graph.add_edge(edge)
                            except ValueError:
                                # Edge already exists or invalid
                                pass
    
    def _has_path(self, graph: LineageGraph, source_id: str, target_id: str) -> bool:
        """Check if there's a path between two nodes.
        
        Args:
            graph: Graph to check
            source_id: Source node ID
            target_id: Target node ID
            
        Returns:
            True if path exists, False otherwise
        """
        visited = set()
        
        def _dfs(node_id: str) -> bool:
            if node_id == target_id:
                return True
            
            visited.add(node_id)
            for child_id in graph._adjacency_list.get(node_id, set()):
                if child_id not in visited:
                    if _dfs(child_id):
                        return True
            
            return False
        
        return _dfs(source_id)
    
    def _optimize_graph(self, graph: LineageGraph) -> None:
        """Optimize the graph structure.
        
        Args:
            graph: Graph to optimize
        """
        # Remove redundant edges
        self._remove_redundant_edges(graph)
        
        # Merge similar nodes if needed
        self._merge_similar_nodes(graph)
    
    def _remove_redundant_edges(self, graph: LineageGraph) -> None:
        """Remove redundant edges from the graph.
        
        Args:
            graph: Graph to remove redundant edges from
        """
        # Simple implementation: remove duplicate edges
        seen_edges = set()
        edges_to_remove = []
        
        for edge in graph.get_edges():
            edge_key = (edge.source_id, edge.target_id, edge.edge_type)
            if edge_key in seen_edges:
                edges_to_remove.append(edge)
            else:
                seen_edges.add(edge_key)
        
        # Remove redundant edges
        for edge in edges_to_remove:
            graph._edges.remove(edge)
            graph._adjacency_list[edge.source_id].discard(edge.target_id)
    
    def _merge_similar_nodes(self, graph: LineageGraph) -> None:
        """Merge similar nodes in the graph.
        
        Args:
            graph: Graph to merge similar nodes in
        """
        # This is a placeholder for more sophisticated merging logic
        # In practice, you might merge nodes that represent the same
        # logical operation or data source
        pass
