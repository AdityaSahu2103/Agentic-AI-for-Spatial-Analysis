"""
Configuration settings for GeoWorkflow AI Orchestrator
"""

import os
from typing import Dict, List, Any
from pathlib import Path

# Application Configuration
APP_CONFIG = {
    "title": "GeoWorkflow AI Orchestrator",
    "description": "Advanced AI-powered geospatial workflow automation platform",
    "version": "1.0.0",
    "author": "ISRO Geospatial Team",
    "icon": "🌍"
}

# UI Configuration
UI_CONFIG = {
    "theme": {
        "primary_color": "#2E86C1",
        "secondary_color": "#85C1E9", 
        "success_color": "#4CAF50",
        "warning_color": "#FF9800",
        "error_color": "#F44336",
        "info_color": "#2196F3"
    },
    "layout": {
        "sidebar_width": 300,
        "main_content_padding": "2rem",
        "card_border_radius": "8px"
    },
    "fonts": {
        "primary": "Arial, sans-serif",
        "monospace": "Courier New, monospace"
    }
}

# Agent Configuration
AGENT_CONFIG = {
    "planner": {
        "model": "llama3-8b-8192",  # Groq model
        "max_steps": 8,
        "temperature": 0.7,
        "timeout": 30  # seconds
    },
    "executor": {
        "model": "mixtral-8x7b-32768",  # Groq model for complex execution
        "max_retries": 3,
        "timeout": 300,  # seconds
        "parallel_execution": True,
        "resource_monitoring": True
    },
    "validator": {
        "strict_mode": False,
        "auto_fix": True,
        "confidence_threshold": 0.8
    }
}

# Data Sources Configuration
DATA_SOURCES = {
    "bhoonidhi": {
        "name": "Bhoonidhi (ISRO)",
        "base_url": "https://bhoonidhi.nrsc.gov.in",
        "api_key_required": True,
        "supported_formats": ["GeoTIFF", "Shapefile", "KML"]
    },
    "osm": {
        "name": "OpenStreetMap",
        "base_url": "https://overpass-api.de/api",
        "api_key_required": False,
        "supported_formats": ["GeoJSON", "XML"]
    },
    "usgs": {
        "name": "USGS Earth Explorer",
        "base_url": "https://earthexplorer.usgs.gov",
        "api_key_required": True,
        "supported_formats": ["GeoTIFF", "HDF", "NetCDF"]
    }
}

# Workflow Templates
WORKFLOW_TEMPLATES = {
    "flood_analysis": {
        "name": "Flood Risk Analysis",
        "description": "Comprehensive flood risk assessment using DEM and rainfall data",
        "required_inputs": ["DEM", "Rainfall_Data", "Drainage_Network"],
        "estimated_time": "5-15 minutes",
        "complexity": "Medium",
        "outputs": ["Risk_Map", "Flood_Zones", "Statistics"]
    },
    "site_selection": {
        "name": "Industrial Site Selection",
        "description": "Multi-criteria analysis for optimal site selection",
        "required_inputs": ["Land_Use", "Transportation", "Infrastructure"],
        "estimated_time": "3-10 minutes",
        "complexity": "Low",
        "outputs": ["Suitability_Map", "Ranked_Sites", "Analysis_Report"]
    },
    "vegetation_analysis": {
        "name": "Vegetation Health Assessment",
        "description": "NDVI-based vegetation health monitoring and analysis",
        "required_inputs": ["Satellite_Imagery", "Ground_Truth_Data"],
        "estimated_time": "10-30 minutes",
        "complexity": "High",
        "outputs": ["NDVI_Map", "Health_Classification", "Change_Detection"]
    },
    "landslide_assessment": {
        "name": "Landslide Susceptibility Mapping",
        "description": "Slope stability analysis for landslide risk assessment",
        "required_inputs": ["DEM", "Geology", "Precipitation"],
        "estimated_time": "8-20 minutes",
        "complexity": "High",
        "outputs": ["Susceptibility_Map", "Risk_Zones", "Slope_Analysis"]
    }
}

# GIS Tools Configuration
GIS_TOOLS = {
    "whitebox": {
        "tools": [
            "flow_accumulation",
            "slope",
            "aspect", 
            "watershed",
            "stream_network"
        ],
        "installation_required": True,
        "documentation_url": "https://www.whiteboxgeo.com/manual/"
    },
    "gdal": {
        "tools": [
            "gdalwarp",
            "gdal_translate",
            "gdaldem",
            "gdal_calc",
            "gdal_merge"
        ],
        "installation_required": True,
        "documentation_url": "https://gdal.org/programs/"
    },
    "qgis": {
        "tools": [
            "buffer",
            "clip",
            "intersection",
            "union",
            "rasterize"
        ],
        "installation_required": False,
        "documentation_url": "https://docs.qgis.org/3.34/en/docs/user_manual/"
    },
    "grass": {
        "tools": [
            "r.mapcalc",
            "r.watershed",
            "v.buffer",
            "r.statistics",
            "i.vi"
        ],
        "installation_required": True,
        "documentation_url": "https://grass.osgeo.org/grass82/manuals/"
    }
}

# System Requirements
SYSTEM_REQUIREMENTS = {
    "minimum": {
        "ram": "8 GB",
        "storage": "50 GB",
        "cpu_cores": 4,
        "gpu": "Optional"
    },
    "recommended": {
        "ram": "16 GB",
        "storage": "100 GB", 
        "cpu_cores": 8,
        "gpu": "NVIDIA GTX 1660 or better"
    },
    "optimal": {
        "ram": "32 GB",
        "storage": "500 GB SSD",
        "cpu_cores": 16,
        "gpu": "NVIDIA RTX 3080 or better"
    }
}

# Example Queries for Quick Start
EXAMPLE_QUERIES = [
    {
        "title": "Mumbai Flood Risk Analysis",
        "query": "Create flood risk map for Mumbai using 10-year rainfall data",
        "category": "flood_analysis",
        "complexity": "Medium",
        "estimated_time": "8-12 minutes"
    },
    {
        "title": "Bangalore Industrial Sites",
        "query": "Find suitable industrial sites within 5km of highways in Bangalore",
        "category": "site_selection",
        "complexity": "Low",
        "estimated_time": "5-8 minutes"
    },
    {
        "title": "Western Ghats Vegetation",
        "query": "Analyze vegetation health changes in Western Ghats over last 5 years",
        "category": "vegetation_analysis", 
        "complexity": "High",
        "estimated_time": "15-25 minutes"
    },
    {
        "title": "Himalayan Landslide Risk",
        "query": "Generate landslide susceptibility map for Himalayan region",
        "category": "landslide_assessment",
        "complexity": "High",
        "estimated_time": "12-20 minutes"
    },
    {
        "title": "Rajasthan Solar Site Analysis",
        "query": "Identify optimal locations for solar farms in Rajasthan",
        "category": "site_selection",
        "complexity": "Medium",
        "estimated_time": "8-15 minutes"
    }
]

# Error Messages and Help Text
ERROR_MESSAGES = {
    "no_query": "Please enter a geospatial analysis query to proceed.",
    "invalid_crs": "Invalid coordinate reference system. Please use standard EPSG codes.",
    "data_not_found": "Required data source is temporarily unavailable. Please try again later.",
    "execution_timeout": "Workflow execution exceeded time limit. Consider simplifying the analysis.",
    "insufficient_resources": "Insufficient system resources for this analysis. Try reducing the area or resolution.",
    "validation_failed": "Workflow validation failed. Please review the parameters and try again."
}

HELP_TEXT = {
    "query_interface": "Enter your geospatial analysis request in natural language. The AI will automatically plan and execute the workflow.",
    "reasoning_tracker": "View the step-by-step reasoning process of the AI agents as they plan and execute your workflow.",
    "geospatial_output": "Explore the results of your analysis with interactive maps and downloadable datasets.",
    "workflow_inspector": "Examine and modify the generated workflow parameters and configuration.",
    "system_diagnostics": "Monitor system performance and agent health in real-time."
}

# File Paths
PATHS = {
    "data_dir": Path("data"),
    "output_dir": Path("outputs"),
    "logs_dir": Path("logs"),
    "cache_dir": Path("cache"),
    "templates_dir": Path("templates")
}

# Ensure directories exist
for path in PATHS.values():
    path.mkdir(exist_ok=True)

# Groq API Configuration
GROQ_CONFIG = {
    "api_key": os.getenv("GROQ_API_KEY"),  # Set this in your environment
    "base_url": "https://api.groq.com/openai/v1",
    "available_models": {
        "fast": "llama3-8b-8192",
        "balanced": "mixtral-8x7b-32768", 
        "powerful": "llama3-70b-8192"
    },
    "default_model": "llama3-8b-8192",
    "max_tokens": 4096,
    "temperature": 0.7,
    "timeout": 30
}

# API Keys and Authentication
API_KEYS = {
    "groq": os.getenv("GROQ_API_KEY"),
    "bhoonidhi": os.getenv("BHOONIDHI_API_KEY"),
    "usgs": os.getenv("USGS_API_KEY"),
    "openai": os.getenv("OPENAI_API_KEY")  # Fallback option
}

# Export configuration for easy import
__all__ = [
    'APP_CONFIG',
    'UI_CONFIG', 
    'AGENT_CONFIG',
    'GROQ_CONFIG',
    'API_KEYS',
    'DATA_SOURCES',
    'WORKFLOW_TEMPLATES',
    'GIS_TOOLS',
    'SYSTEM_REQUIREMENTS',
    'EXAMPLE_QUERIES',
    'ERROR_MESSAGES',
    'HELP_TEXT',
    'PATHS'
]
