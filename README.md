# GeoWorkflow AI Orchestrator

A comprehensive Streamlit application for AI-powered geospatial workflow automation, designed for ISRO's geospatial analysis needs.

Screenshots
![image](https://github.com/user-attachments/assets/684b4b8c-0fdf-4217-bbfa-9d28fd56428e)


## 🌟 Features

### Core Capabilities
- **Natural Language Queries**: Describe your geospatial analysis needs in plain English
- **AI Agent Orchestration**: Automated workflow planning, execution, and validation
- **Real-time Chain-of-Thought**: Visualize AI reasoning process step-by-step
- **Interactive Mapping**: Dynamic maps with multiple layers and 3D visualization
- **Workflow Export**: Export complete workflows as JSON, YAML, or Markdown

### AI Agents
- **🧠 Planner Agent**: Interprets queries and generates optimal workflows
- **⚙️ Executor Agent**: Executes GIS tools and manages data processing
- **🛡️ Validator Agent**: Ensures data quality and parameter validation

### Supported Analysis Types
- Flood risk assessment and inundation mapping
- Industrial site selection with multi-criteria analysis
- Vegetation health monitoring using satellite imagery
- Landslide susceptibility mapping
- Solar farm site optimization
- Custom geospatial workflows

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Windows 10/11 (PowerShell)
- 8GB RAM minimum (16GB recommended)
- Optional: NVIDIA GPU for advanced processing

### Installation

1. **Clone or download the project**
   ```powershell
   # If using git
   git clone <repository-url>
   cd Isro
   
   # Or download and extract the zip file
   ```

2. **Create virtual environment**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```powershell
   streamlit run main.py
   ```

5. **Open in browser**
   - The application will automatically open at `http://localhost:8501`
   - If not, manually navigate to the URL shown in the terminal

## 📱 Application Interface

### 1. Query Interface (Default Tab)
- **Natural Language Input**: Enter your analysis request
- **Example Queries**: Pre-built examples for common workflows
- **Data Source Selection**: Choose from Bhoonidhi, OSM, USGS, or custom data
- **Resource Configuration**: Adjust GPU and computational resources
- **Query History**: Access your previous analyses

### 2. Reasoning Tracker
- **Step-by-Step Visualization**: Watch AI agents plan your workflow
- **Agent Color Coding**: 
  - 🧠 Blue: Planner Agent
  - ⚙️ Green: Executor Agent  
  - 🛡️ Orange: Validator Agent
- **Timeline Control**: Replay the reasoning process
- **Export Options**: Download reasoning logs as Markdown or JSON

### 3. Geospatial Output
- **Interactive Maps**: Multiple base layers (Satellite, OSM, Terrain)
- **Layer Control**: Toggle risk zones, elevation, population layers
- **3D Visualization**: PyDeck-powered 3D terrain view
- **Results Summary**: Statistical analysis and metrics
- **Export Panel**: Download GeoTIFF, GeoJSON, and PDF reports

### 4. Workflow Inspector
- **JSON/YAML View**: Inspect generated workflow parameters
- **Parameter Editing**: Modify and re-run workflows
- **Documentation**: Hover tooltips for parameter explanations
- **Version Comparison**: Compare workflow modifications

### 5. System Diagnostics
- **Agent Performance**: Real-time monitoring of AI agent metrics
- **Resource Utilization**: GPU, memory, and CPU usage gauges
- **Error Analysis**: Frequency charts and issue tracking
- **Knowledge Base Stats**: RAG database information

## 🛠️ Example Workflows

### Flood Risk Analysis
```
Query: "Create flood risk map for Mumbai using 10-year rainfall data"

Workflow Steps:
1. Acquire DEM data from Bhoonidhi (10m resolution)
2. Calculate slope using Horn's algorithm  
3. Retrieve rainfall data from IMD portal
4. Generate flow accumulation surfaces
5. Create flood probability zones
6. Classify risk levels (Low/Medium/High)
```

### Industrial Site Selection
```
Query: "Find suitable industrial sites within 5km of highways in Bangalore"

Workflow Steps:
1. Download transportation networks
2. Create 5km buffer zones around highways
3. Apply zoning and environmental constraints
4. Calculate accessibility scores
5. Generate suitability index
6. Rank candidate locations
```

### Vegetation Health Assessment
```
Query: "Analyze vegetation health changes in Western Ghats over last 5 years"

Workflow Steps:
1. Acquire multi-temporal satellite imagery
2. Calculate NDVI for each time period
3. Apply atmospheric corrections
4. Detect vegetation change areas
5. Classify health status
6. Generate trend analysis report
```

## 🔧 Configuration

### Data Sources
- **Bhoonidhi**: ISRO's official geospatial data portal
- **OpenStreetMap**: Community-driven mapping data
- **USGS**: US Geological Survey datasets
- **Custom**: Upload your own datasets

### System Requirements
- **Minimum**: 8GB RAM, 4 CPU cores, 50GB storage
- **Recommended**: 16GB RAM, 8 CPU cores, 100GB storage
- **Optimal**: 32GB RAM, 16 CPU cores, 500GB SSD, NVIDIA RTX GPU

## 🎯 Advanced Features

### Error Handling & Recovery
- **Automatic CRS Fixes**: Resolves coordinate system mismatches
- **Data Gap Handling**: Alternative data source suggestions
- **Memory Optimization**: Automatic parameter adjustment for large datasets
- **Retry Mechanisms**: Robust execution with intelligent recovery

### Performance Monitoring
- **Real-time Metrics**: Agent performance and system resource tracking
- **Error Analytics**: Detailed error frequency and pattern analysis
- **Workflow Optimization**: Automatic performance improvements

### Export Capabilities
- **Multiple Formats**: GeoTIFF, GeoJSON, Shapefile, KML
- **Comprehensive Reports**: PDF reports with methodology and results
- **Workflow Sharing**: Export workflows for reuse and collaboration

## 🤝 Support & Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed
   ```powershell
   pip install --upgrade -r requirements.txt
   ```

2. **Memory Issues**: Reduce dataset size or use chunking
   - Lower resolution settings
   - Smaller area of interest
   - Enable data chunking in advanced settings

3. **GPU Not Detected**: Install CUDA if you have NVIDIA GPU
   ```powershell
   # Check GPU availability
   python -c "import torch; print(torch.cuda.is_available())"
   ```

### Performance Tips
- **Use SSD storage** for faster data access
- **Close other applications** to free up memory
- **Use smaller areas** for initial testing
- **Enable GPU acceleration** when available

## 📊 Sample Data

The application includes sample datasets for testing:
- Mumbai flood risk points
- Bangalore industrial site candidates  
- Western Ghats vegetation health data
- Synthetic elevation and population data

## 🔮 Future Enhancements

- **Real-time Satellite Integration**: Live satellite data feeds
- **Advanced ML Models**: Deep learning for pattern recognition
- **Collaborative Workflows**: Multi-user workflow sharing
- **Mobile Interface**: Responsive design for tablets and phones
- **API Integration**: REST API for programmatic access

## 📄 License

This project is developed for ISRO's geospatial analysis requirements.

## 🙋‍♂️ Contact

For support or feature requests, please contact the ISRO Geospatial Team.

---

**GeoWorkflow AI Orchestrator v1.0.0**  
*Empowering Geospatial Analysis with Artificial Intelligence*
