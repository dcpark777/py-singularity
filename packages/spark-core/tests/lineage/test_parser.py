"""Test module for lineage parser functionality."""

import json
import pytest
from pathlib import Path
from unittest.mock import mock_open, patch

from spark_core.lineage.parser import PhysicalPlanParser


class TestPhysicalPlanParser:
    """Test PhysicalPlanParser class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.parser = PhysicalPlanParser()
    
    def test_parse_string_valid_json(self):
        """Test parsing valid JSON string."""
        json_data = {
            "nodeName": "Project",
            "child": {
                "nodeName": "Filter",
                "child": {
                    "nodeName": "DataSource",
                    "metadata": {"location": "/path/to/data"}
                }
            }
        }
        json_string = json.dumps(json_data)
        
        result = self.parser.parse_string(json_string)
        
        assert result["nodeType"] == "Project"
        assert len(result["children"]) == 1
        assert result["children"][0]["nodeType"] == "Filter"
    
    def test_parse_string_invalid_json(self):
        """Test parsing invalid JSON string."""
        invalid_json = "{ invalid json }"
        
        with pytest.raises(json.JSONDecodeError):
            self.parser.parse_string(invalid_json)
    
    def test_parse_file_not_found(self):
        """Test parsing non-existent file."""
        with pytest.raises(FileNotFoundError):
            self.parser.parse_file("nonexistent.json")
    
    def test_parse_file_valid(self):
        """Test parsing valid file."""
        json_data = {
            "nodeName": "DataSource",
            "metadata": {"location": "/data/table"}
        }
        
        with patch("builtins.open", mock_open(read_data=json.dumps(json_data))):
            with patch("pathlib.Path.exists", return_value=True):
                result = self.parser.parse_file("test.json")
                
                assert result["nodeType"] == "DataSource"
                assert result["metadata"]["location"] == "/data/table"
    
    def test_extract_data_sources(self):
        """Test extracting data sources from plan."""
        plan_data = {
            "nodeType": "Project",
            "children": [
                {
                    "nodeType": "DataSource",
                    "metadata": {"location": "/data/table1"}
                },
                {
                    "nodeType": "Filter",
                    "children": [
                        {
                            "nodeType": "FileScan",
                            "metadata": {"path": "/data/file.csv"}
                        }
                    ]
                }
            ]
        }
        
        data_sources = self.parser.extract_data_sources(plan_data)
        
        assert len(data_sources) == 2
        assert data_sources[0]["type"] == "datasource"
        assert data_sources[0]["location"] == "/data/table1"
        assert data_sources[1]["type"] == "filescan"
        assert data_sources[1]["location"] == "/data/file.csv"
    
    def test_extract_operations(self):
        """Test extracting operations from plan."""
        plan_data = {
            "nodeType": "Project",
            "children": [
                {
                    "nodeType": "Filter",
                    "metadata": {"predicate": "age > 18"}
                },
                {
                    "nodeType": "Aggregate",
                    "metadata": {"groupingKeys": ["department"]}
                }
            ]
        }
        
        operations = self.parser.extract_operations(plan_data)
        
        assert len(operations) == 3  # Project + Filter + Aggregate
        assert operations[0]["type"] == "Project"
        assert operations[1]["type"] == "Filter"
        assert operations[2]["type"] == "Aggregate"
    
    def test_extract_location(self):
        """Test extracting location from node."""
        node_data = {
            "metadata": {
                "location": "/data/table",
                "path": "/data/file.csv"
            }
        }
        
        location = self.parser._extract_location(node_data)
        assert location == "/data/table"
    
    def test_extract_location_no_location(self):
        """Test extracting location when none exists."""
        node_data = {"metadata": {}}
        
        location = self.parser._extract_location(node_data)
        assert location is None
    
    def test_validate_and_normalize_invalid_data(self):
        """Test validation with invalid data."""
        with pytest.raises(ValueError):
            self.parser._validate_and_normalize("not a dict")
    
    def test_validate_and_normalize_valid_data(self):
        """Test validation with valid data."""
        data = {
            "nodeName": "TestNode",
            "child": {
                "nodeName": "ChildNode"
            }
        }
        
        result = self.parser._validate_and_normalize(data)
        
        assert result["nodeType"] == "TestNode"
        assert len(result["children"]) == 1
        assert result["children"][0]["nodeType"] == "ChildNode"
