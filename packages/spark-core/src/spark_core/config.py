"""Core Spark utilities and functionality."""

from typing import Any, Dict, List, Optional


class SparkConfig:
    """Configuration class for Spark applications."""
    
    def __init__(self, app_name: str, master: str = "local[*]"):
        """Initialize Spark configuration.
        
        Args:
            app_name: Name of the Spark application
            master: Spark master URL (default: local[*])
        """
        self.app_name = app_name
        self.master = master
        self.config: Dict[str, Any] = {}
    
    def set_config(self, key: str, value: Any) -> None:
        """Set a Spark configuration property.
        
        Args:
            key: Configuration key
            value: Configuration value
        """
        self.config[key] = value
    
    def get_config(self, key: str, default: Optional[Any] = None) -> Any:
        """Get a Spark configuration property.
        
        Args:
            key: Configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        return self.config.get(key, default)


def create_spark_config(app_name: str, **kwargs: Any) -> SparkConfig:
    """Create a Spark configuration with the given parameters.
    
    Args:
        app_name: Name of the Spark application
        **kwargs: Additional configuration parameters
        
    Returns:
        Configured SparkConfig instance
    """
    config = SparkConfig(app_name)
    for key, value in kwargs.items():
        config.set_config(key, value)
    return config


def validate_spark_config(config: SparkConfig) -> List[str]:
    """Validate a Spark configuration.
    
    Args:
        config: SparkConfig instance to validate
        
    Returns:
        List of validation errors (empty if valid)
    """
    errors = []
    
    if not config.app_name:
        errors.append("App name cannot be empty")
    
    if not config.master:
        errors.append("Master URL cannot be empty")
    
    return errors
