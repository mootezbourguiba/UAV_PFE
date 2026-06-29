# UAV Avionics Health Monitoring Platform

An intelligent avionics health monitoring and predictive maintenance platform for UAV systems.

## Features

- **Real-time Anomaly Detection**: Uses Isolation Forest algorithm to detect abnormal motor behavior
- **Predictive Maintenance**: Remaining Useful Life (RUL) prediction using Prophet and Linear Regression
- **Role-based Access Control**: Three user roles (Admin, Maintenance Engineer, Drone Operator)
- **Interactive Dashboard**: Real-time telemetry visualization with Plotly
- **User Management**: Admin can create, edit, disable, and delete users

## Installation

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the application:
```bash
streamlit run app.py
```

## Default Credentials

- **Admin**: admin@avionav.com / admin123
- **Maintenance Engineer**: engineer@avionav.com / engineer123
- **Drone Operator**: operator@avionav.com / operator123

## Project Structure

```
UAV_Health_Monitor/
├── app.py                      # Main Streamlit application
├── view_db.py                  # Database viewer utility
├── isolation_forest_model.joblib  # Pre-trained anomaly detection model
├── uav_motor_telemetry.csv     # Sample telemetry data
├── uav_platform.db             # SQLite database
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Architecture Components

- **Data Ingestion**: CSV file loading with automatic delimiter detection
- **Preprocessing**: Column name cleaning and feature selection
- **Anomaly Detection**: Isolation Forest model for detecting motor degradation
- **Predictive Maintenance**: Time series forecasting for RUL estimation
- **Authentication**: SHA256 password hashing with role-based access
- **Visualization**: Interactive Plotly charts for telemetry and predictions

## Security Notes

⚠️ **Important**: The default passwords are hardcoded for demonstration purposes. In production:
- Move credentials to environment variables
- Use a proper secrets manager
- Implement password complexity requirements
- Add rate limiting for authentication
- Use HTTPS for all communications

## Future Enhancements

- [ ] Add model explainability (SHAP/LIME)
- [ ] Implement REST API with FastAPI
- [ ] Create React-based frontend
- [ ] Add real-time data streaming
- [ ] Implement proper logging
- [ ] Add unit tests
- [ ] Docker containerization
- [ ] CI/CD pipeline
