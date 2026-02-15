"""
Configuration loader for ATS Scanner
Loads settings from config.yaml and .env files
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional
import yaml
from dotenv import load_dotenv
from loguru import logger


class Config:
    """
    Configuration manager for ATS Scanner.
    
    Loads configuration from:
    1. config.yaml (default settings)
    2. .env file (environment-specific overrides)
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration loader.
        
        Args:
            config_path: Path to config.yaml file. If None, uses default location.
        """
        # Load environment variables
        load_dotenv()
        
        # Determine project root
        self.project_root = Path(__file__).parent.parent
        
        # Load YAML configuration
        if config_path is None:
            config_path = self.project_root / "config.yaml"
        
        self.config_path = Path(config_path)
        self._config: Dict[str, Any] = self._load_yaml()
        
        # Override with environment variables
        self._apply_env_overrides()
        
        # Setup logging
        self._setup_logging()
    
    def _load_yaml(self) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            return config or {}
        except FileNotFoundError:
            logger.warning(f"Config file not found: {self.config_path}")
            return {}
        except yaml.YAMLError as e:
            logger.error(f"Error parsing config file: {e}")
            return {}
    
    def _apply_env_overrides(self) -> None:
        """Override config values with environment variables."""
        # Application settings
        if os.getenv('DEBUG_MODE'):
            self._config.setdefault('app', {})['debug'] = \
                os.getenv('DEBUG_MODE', 'false').lower() == 'true'
        
        # Tesseract path
        tesseract_path = os.getenv('TESSERACT_PATH')
        if tesseract_path:
            self._config.setdefault('parsing', {})['tesseract_path'] = \
                tesseract_path
        
        # Logging
        log_level = os.getenv('LOG_LEVEL')
        if log_level:
            self._config.setdefault('logging', {})['level'] = log_level
    
    def _setup_logging(self) -> None:
        """Configure logging based on settings."""
        log_config = self.get('logging', {})
        log_level = log_config.get('level', 'INFO')
        log_file = log_config.get('file', 'logs/ats_scanner.log')
        
        # Create logs directory if it doesn't exist
        log_path = self.project_root / log_file
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Configure loguru
        logger.remove()  # Remove default handler
        logger.add(
            log_path,
            level=log_level,
            format=log_config.get(
                'format',
                "{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
            ),
            rotation=log_config.get('rotation', '10 MB'),
            retention=log_config.get('retention', '1 week'),
        )
        logger.add(
            lambda msg: print(msg, end=''),
            level=log_level,
            format="<green>{time:HH:mm:ss}</green> | <level>{level}</level> | {message}",
            colorize=True
        )
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key.
        
        Supports nested keys using dot notation (e.g., 'app.name').
        
        Args:
            key: Configuration key (supports dot notation)
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value
    
    def get_path(self, key: str) -> Path:
        """
        Get configuration value as absolute path.
        
        Args:
            key: Configuration key
            
        Returns:
            Absolute path relative to project root
        """
        value = self.get(key)
        if value is None:
            raise ValueError(f"Configuration key not found: {key}")
        
        path = Path(value)
        if not path.is_absolute():
            path = self.project_root / path
        
        return path
    
    def ensure_directories(self) -> None:
        """Create necessary directories if they don't exist."""
        directories = [
            self.get('storage.upload_dir', 'data/uploads'),
            self.get('storage.sample_data_dir', 'data/sample_data'),
            self.get('storage.models_dir', 'models'),
            self.get('storage.logs_dir', 'logs'),
        ]
        
        for directory in directories:
            dir_path = self.project_root / directory
            dir_path.mkdir(parents=True, exist_ok=True)
            
            # Create .gitkeep for empty directories
            gitkeep = dir_path / '.gitkeep'
            if not any(dir_path.iterdir()):
                gitkeep.touch()
    
    @property
    def app_name(self) -> str:
        """Get application name."""
        return self.get('app.name', 'ATS Scanner')
    
    @property
    def app_version(self) -> str:
        """Get application version."""
        return self.get('app.version', '0.1.0')
    
    @property
    def debug(self) -> bool:
        """Check if debug mode is enabled."""
        return self.get('app.debug', False)


# Global configuration instance
config = Config()
