"""Test module for spark-core config functionality."""

import pytest
from spark_core.config import SparkConfig, create_spark_config, validate_spark_config


class TestSparkConfig:
    """Test SparkConfig class."""
    
    def test_init(self):
        """Test SparkConfig initialization."""
        config = SparkConfig("test-app", "local[2]")
        assert config.app_name == "test-app"
        assert config.master == "local[2]"
        assert config.config == {}
    
    def test_init_default_master(self):
        """Test SparkConfig initialization with default master."""
        config = SparkConfig("test-app")
        assert config.app_name == "test-app"
        assert config.master == "local[*]"
    
    def test_set_config(self):
        """Test setting configuration."""
        config = SparkConfig("test-app")
        config.set_config("spark.sql.adaptive.enabled", "true")
        assert config.config["spark.sql.adaptive.enabled"] == "true"
    
    def test_get_config(self):
        """Test getting configuration."""
        config = SparkConfig("test-app")
        config.set_config("spark.sql.adaptive.enabled", "true")
        assert config.get_config("spark.sql.adaptive.enabled") == "true"
    
    def test_get_config_default(self):
        """Test getting configuration with default value."""
        config = SparkConfig("test-app")
        assert config.get_config("nonexistent.key", "default") == "default"
        assert config.get_config("nonexistent.key") is None


class TestCreateSparkConfig:
    """Test create_spark_config function."""
    
    def test_create_basic_config(self):
        """Test creating basic configuration."""
        config = create_spark_config("test-app")
        assert config.app_name == "test-app"
        assert config.master == "local[*]"
        assert config.config == {}
    
    def test_create_config_with_params(self):
        """Test creating configuration with additional parameters."""
        config = create_spark_config(
            "test-app",
            spark_sql_adaptive_enabled="true",
            spark_executor_memory="4g"
        )
        assert config.app_name == "test-app"
        assert config.config["spark_sql_adaptive_enabled"] == "true"
        assert config.config["spark_executor_memory"] == "4g"


class TestValidateSparkConfig:
    """Test validate_spark_config function."""
    
    def test_validate_valid_config(self):
        """Test validating a valid configuration."""
        config = SparkConfig("test-app", "local[*]")
        errors = validate_spark_config(config)
        assert errors == []
    
    def test_validate_empty_app_name(self):
        """Test validating configuration with empty app name."""
        config = SparkConfig("", "local[*]")
        errors = validate_spark_config(config)
        assert "App name cannot be empty" in errors
    
    def test_validate_empty_master(self):
        """Test validating configuration with empty master."""
        config = SparkConfig("test-app", "")
        errors = validate_spark_config(config)
        assert "Master URL cannot be empty" in errors
    
    def test_validate_multiple_errors(self):
        """Test validating configuration with multiple errors."""
        config = SparkConfig("", "")
        errors = validate_spark_config(config)
        assert len(errors) == 2
        assert "App name cannot be empty" in errors
        assert "Master URL cannot be empty" in errors
