"""
Configuration file for UAV Health Monitoring Platform
Move sensitive values to environment variables in production
"""
import os
from dataclasses import dataclass
from typing import List

@dataclass
class DatabaseConfig:
    """Database configuration"""
    path: str = "uav_platform.db"


@dataclass
class ModelConfig:
    """ML Model configuration"""
    model_path: str = "isolation_forest_model.joblib"
    data_path: str = "uav_motor_telemetry.csv"
    
    # Feature columns
    flight_col: str = "Flight_ID"
    time_col: str = "Time_Seconds"
    current_col: str = "Current_A"
    temp_col: str = "Temperature_C"
    
    # Thresholds
    temp_threshold: float = 70.0
    current_threshold: float = 14.0
    
    # Anomaly detection
    contamination: float = 0.1


@dataclass
class AuthConfig:
    """Authentication configuration"""
    # In production, use environment variables
    default_users: List[tuple] = None
    
    def __post_init__(self):
        if self.default_users is None:
            self.default_users = [
                ("admin@avionav.com", "admin123", "admin"),
                ("engineer@avionav.com", "engineer123", "maintenance_engineer"),
                ("operator@avionav.com", "operator123", "drone_operator")
            ]


@dataclass
class AppConfig:
    """Application configuration"""
    app_name: str = "UAV Avionics Health Monitor"
    layout: str = "wide"
    initial_sidebar_state: str = "expanded"
    
    # Database
    db: DatabaseConfig = DatabaseConfig()
    
    # Models
    model: ModelConfig = ModelConfig()
    
    # Authentication
    auth: AuthConfig = AuthConfig()


# Global config instance
config = AppConfig()
