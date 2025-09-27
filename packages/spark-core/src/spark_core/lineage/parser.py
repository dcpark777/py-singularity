"""Parser for Spark physical plan JSON files."""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

logger = logging.getLogger(__name__)


class PhysicalPlanParser:
    """Parser for Spark physical plan JSON files."""
    
    def __init__(self):
        """Initialize the parser."""
        self.logger = logger
    
    def parse_file(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Parse a Spark physical plan JSON file.
        
        Args:
            file_path: Path to the JSON file
            
        Returns:
            Parsed physical plan data
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            json.JSONDecodeError: If the file contains invalid JSON
            ValueError: If the file doesn't contain valid Spark plan data
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(f"Invalid JSON in file {file_path}: {e}")
        
        return self._validate_and_normalize(data)
    
    def parse_string(self, json_string: str) -> Dict[str, Any]:
        """Parse a Spark physical plan JSON string.
        
        Args:
            json_string: JSON string containing the physical plan
            
        Returns:
            Parsed physical plan data
            
        Raises:
            json.JSONDecodeError: If the string contains invalid JSON
            ValueError: If the string doesn't contain valid Spark plan data
        """
        try:
            data = json.loads(json_string)
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(f"Invalid JSON string: {e}")
        
        return self._validate_and_normalize(data)
    
    def _validate_and_normalize(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and normalize the parsed data.
        
        Args:
            data: Raw parsed data
            
        Returns:
            Validated and normalized data
            
        Raises:
            ValueError: If the data doesn't contain valid Spark plan structure
        """
        if not isinstance(data, dict):
            raise ValueError("Physical plan data must be a dictionary")
        
        # Check for common Spark plan structure indicators
        if "plan" not in data and "physicalPlan" not in data:
            # Try to find plan data in common locations
            plan_data = None
            for key in ["execution", "queryExecution", "logicalPlan", "optimizedPlan"]:
                if key in data and isinstance(data[key], dict):
                    plan_data = data[key]
                    break
            
            if plan_data is None:
                # Assume the entire data is the plan
                plan_data = data
        else:
            plan_data = data.get("plan", data.get("physicalPlan", data))
        
        return self._normalize_plan_structure(plan_data)
    
    def _normalize_plan_structure(self, plan_data: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize the plan structure to a consistent format.
        
        Args:
            plan_data: Raw plan data
            
        Returns:
            Normalized plan data
        """
        normalized = {
            "nodeType": plan_data.get("nodeName", plan_data.get("class", "Unknown")),
            "children": [],
            "metadata": {}
        }
        
        # Extract common metadata
        metadata_fields = [
            "output", "schema", "statistics", "metrics", "properties",
            "numPartitions", "partitioning", "ordering", "predicate"
        ]
        
        for field in metadata_fields:
            if field in plan_data:
                normalized["metadata"][field] = plan_data[field]
        
        # Extract children (recursive plans)
        children = plan_data.get("child", [])
        if isinstance(children, dict):
            children = [children]
        elif not isinstance(children, list):
            children = []
        
        for child in children:
            if isinstance(child, dict):
                normalized["children"].append(self._normalize_plan_structure(child))
        
        return normalized
    
    def extract_data_sources(self, plan_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract data sources from the physical plan.
        
        Args:
            plan_data: Normalized plan data
            
        Returns:
            List of data source information
        """
        data_sources = []
        
        def _extract_from_node(node: Dict[str, Any]) -> None:
            node_type = node.get("nodeType", "").lower()
            
            # Common data source node types
            if any(source_type in node_type for source_type in [
                "datasource", "file", "table", "hive", "jdbc", "kafka", "delta"
            ]):
                source_info = {
                    "type": node_type,
                    "metadata": node.get("metadata", {}),
                    "location": self._extract_location(node)
                }
                data_sources.append(source_info)
            
            # Recursively process children
            for child in node.get("children", []):
                _extract_from_node(child)
        
        _extract_from_node(plan_data)
        return data_sources
    
    def extract_operations(self, plan_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract operations from the physical plan.
        
        Args:
            plan_data: Normalized plan data
            
        Returns:
            List of operation information
        """
        operations = []
        
        def _extract_from_node(node: Dict[str, Any]) -> None:
            node_type = node.get("nodeType", "")
            
            operation_info = {
                "type": node_type,
                "metadata": node.get("metadata", {}),
                "children_count": len(node.get("children", []))
            }
            operations.append(operation_info)
            
            # Recursively process children
            for child in node.get("children", []):
                _extract_from_node(child)
        
        _extract_from_node(plan_data)
        return operations
    
    def _extract_location(self, node: Dict[str, Any]) -> Optional[str]:
        """Extract location information from a node.
        
        Args:
            node: Node data
            
        Returns:
            Location string if found, None otherwise
        """
        metadata = node.get("metadata", {})
        
        # Common location fields
        location_fields = ["location", "path", "table", "database", "uri"]
        
        for field in location_fields:
            if field in metadata:
                return str(metadata[field])
        
        return None
