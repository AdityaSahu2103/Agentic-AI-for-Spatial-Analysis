import streamlit as st
import pandas as pd
import numpy as np
import json
import yaml
import time
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import os
from pathlib import Path

# Import local modules
try:
    from config import (
        APP_CONFIG, UI_CONFIG, AGENT_CONFIG, GROQ_CONFIG, API_KEYS,
        WORKFLOW_TEMPLATES, EXAMPLE_QUERIES, ERROR_MESSAGES, HELP_TEXT
    )
    from agents import AdvancedPlannerAgent, AdvancedExecutorAgent, AdvancedValidatorAgent
    from utils import (
        create_workflow_export, generate_sample_data, validate_geospatial_data,
        format_workflow_status, render_metric_card, render_agent_status_card
    )
except ImportError as e:
    st.error(f"⚠️ Import error: {e}")
    st.info("Some advanced features may not be available. Basic functionality will still work.")

# Optional imports with fallbacks
try:
    from streamlit_option_menu import option_menu
    HAS_OPTION_MENU = True
except ImportError:
    HAS_OPTION_MENU = False
    st.warning("streamlit-option-menu not available. Using standard selectbox for navigation.")

try:
    import plotly.graph_objects as go
    import plotly.express as px
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

try:
    import folium
    from streamlit_folium import st_folium
    HAS_FOLIUM = True
except ImportError:
    HAS_FOLIUM = False

try:
    import pydeck as pdk
    HAS_PYDECK = True
except ImportError:
    HAS_PYDECK = False

# Configure page
try:
    app_config = APP_CONFIG
    ui_config = UI_CONFIG
except NameError:
    # Fallback configuration if config.py not available
    app_config = {
        "title": "GeoWorkflow AI Orchestrator",
        "icon": "🌍"
    }
    ui_config = {
        "theme": {
            "primary_color": "#2E86C1",
            "success_color": "#4CAF50",
            "warning_color": "#FF9800",
            "error_color": "#F44336"
        }
    }

st.set_page_config(
    page_title=app_config["title"],
    page_icon=app_config["icon"],
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for enhanced UI
primary_color = ui_config["theme"]["primary_color"]
success_color = ui_config["theme"]["success_color"]
warning_color = ui_config["theme"]["warning_color"]
error_color = ui_config["theme"]["error_color"]

st.markdown(f"""
<style>
    .main-header {{
        font-size: 2.5rem;
        font-weight: bold;
        color: {primary_color};
        text-align: center;
        margin-bottom: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }}
    
    .agent-card {{
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin: 0.5rem 0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }}
    
    .planner-agent {{ background: linear-gradient(135deg, {primary_color} 0%, #1976D2 100%); }}
    .executor-agent {{ background: linear-gradient(135deg, {success_color} 0%, #2E7D32 100%); }}
    .validator-agent {{ background: linear-gradient(135deg, {warning_color} 0%, #F57C00 100%); }}
    
    .metric-card {{
        background: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid {primary_color};
    }}
    
    .error-card {{
        background: #ffebee;
        border: 1px solid {error_color};
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
    }}
    
    .success-card {{
        background: #e8f5e8;
        border: 1px solid {success_color};
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
    }}
    
    .cot-step {{
        border-left: 3px solid {primary_color};
        padding-left: 1rem;
        margin: 1rem 0;
        background: #f8f9fa;
        border-radius: 0 8px 8px 0;
    }}
</style>
""", unsafe_allow_html=True)

# Initialize session state
def initialize_session_state():
    """Initialize session state variables"""
    if 'cot_steps' not in st.session_state:
        # Add mock Chain-of-Thought steps for demo purposes
        st.session_state.cot_steps = [
            {
                'id': 1,
                'agent': 'planner',
                'step_name': 'DEM Acquisition',
                'description': 'Acquire Digital Elevation Model for Mumbai region at 10m resolution',
                'tool': 'gis_data_fetch',
                'parameters': {'resolution': '10m', 'crs': 'EPSG:4326', 'source': 'Bhoonidhi'},
                'timestamp': datetime.now() - timedelta(minutes=8),
                'status': 'validated'
            },
            {
                'id': 2,
                'agent': 'planner',
                'step_name': 'Slope Calculation',
                'description': 'Calculate terrain slope from DEM using Horn algorithm',
                'tool': 'gis_terrain_analysis',
                'parameters': {'algorithm': 'horn', 'output_units': 'degrees'},
                'timestamp': datetime.now() - timedelta(minutes=7),
                'status': 'validated'
            },
            {
                'id': 3,
                'agent': 'executor',
                'step_name': 'Flow Accumulation',
                'description': 'Generate flow accumulation map using D-infinity method',
                'tool': 'gis_hydro_modeling',
                'parameters': {'method': 'dinf', 'threshold': 1000},
                'timestamp': datetime.now() - timedelta(minutes=5),
                'status': 'validated'
            },
            {
                'id': 4,
                'agent': 'validator',
                'step_name': 'Parameter Validation',
                'description': 'Validating rainfall input parameters for 10-year return period',
                'tool': 'gis_data_validator',
                'parameters': {'data_type': 'rainfall', 'temporal_range': '10-year'},
                'timestamp': datetime.now() - timedelta(minutes=4),
                'status': 'revised',
                'validation_note': 'Missing required parameter: rainfall_intensity_unit'
            },
            {
                'id': 5,
                'agent': 'executor',
                'step_name': 'Risk Zone Mapping',
                'description': 'Generate flood risk zones based on flow accumulation and rainfall data',
                'tool': 'gis_risk_classifier',
                'parameters': {'classes': 3, 'method': 'natural_breaks', 'labels': ['Low', 'Medium', 'High']},
                'timestamp': datetime.now() - timedelta(minutes=2),
                'status': 'validated'
            },
            {
                'id': 6,
                'agent': 'executor',
                'step_name': 'Map Export',
                'description': 'Export flood risk map in GeoTIFF format with proper metadata',
                'tool': 'gis_exporter',
                'parameters': {'format': 'geotiff', 'compression': 'LZW', 'add_metadata': True},
                'timestamp': datetime.now() - timedelta(minutes=1),
                'status': 'planned'
            }
        ]
    if 'results' not in st.session_state:
        # Add mock results for demo purposes
        st.session_state.results = {
            'status': 'SUCCESS',
            'output_layers': ['flood_risk_map.tif', 'drainage_network.shp', 'risk_zones.geojson'],
            'statistics': {
                'high_risk_area': 18.5,
                'medium_risk_area': 32.1,
                'low_risk_area': 49.4
            },
            'execution_time': 42.3,
            'memory_used': '2.1 GB'
        }
    if 'workflow_json' not in st.session_state:
        # Add mock workflow JSON for demo purposes
        st.session_state.workflow_json = {
            'query': 'Create flood risk map for Mumbai using 10-year rainfall data',
            'timestamp': datetime.now().isoformat(),
            'steps': st.session_state.cot_steps if 'cot_steps' in st.session_state else [],
            'results': st.session_state.results if 'results' in st.session_state else {},
            'configuration': {
                'gpu_resources': 75,
                'data_source': 'Bhoonidhi (ISRO)'
            }
        }
    if 'query_history' not in st.session_state:
        # Add some sample query history for demo
        st.session_state.query_history = [
            "Create flood risk map for Mumbai using 10-year rainfall data",
            "Analyze vegetation health changes in Western Ghats over last 5 years",
            "Find suitable industrial sites within 5km of highways in Bangalore"
        ]
    if 'agent_metrics' not in st.session_state:
        st.session_state.agent_metrics = {
            'planner': {'accuracy': 92, 'avg_steps': 6.2, 'total_queries': 156},
            'executor': {'success_rate': 88, 'avg_runtime': 42, 'total_executions': 134},
            'validator': {'error_detection': 94, 'false_positives': 6, 'total_validations': 142}
        }
    if 'system_resources' not in st.session_state:
        st.session_state.system_resources = {
            'gpu_memory_used': 14.3,
            'gpu_memory_total': 16.0,
            'vram_utilization': 78,
            'cpu_usage': 45
        }
    # Add current query for demo purposes
    if 'current_query' not in st.session_state:
        st.session_state.current_query = "Create flood risk map for Mumbai using 10-year rainfall data"

# Fallback Mock AI Agent Classes (used if agents.py not available)
class SimplePlannerAgent:
    def __init__(self, llm="Mistral-7B"):
        self.llm = llm
        self.knowledge_base = {
            "flood_analysis": ["DEM acquisition", "Slope calculation", "Flow accumulation", "Risk mapping"],
            "site_selection": ["Buffer analysis", "Accessibility mapping", "Constraint overlay", "Suitability scoring"],
            "vegetation_analysis": ["NDVI calculation", "Classification", "Change detection", "Health assessment"]
        }
    
    def generate(self, prompt: str, rag_db: str = "qgis_docs", max_steps: int = 8) -> Dict:
        """Generate chain-of-thought planning steps"""
        steps = []
        
        # Simulate planning based on query type
        if "flood" in prompt.lower():
            workflow_type = "flood_analysis"
        elif "site" in prompt.lower() or "industrial" in prompt.lower():
            workflow_type = "site_selection"
        else:
            workflow_type = "vegetation_analysis"
        
        base_steps = self.knowledge_base.get(workflow_type, ["Data acquisition", "Processing", "Analysis", "Output"])
        
        for i, step_name in enumerate(base_steps[:max_steps]):
            steps.append({
                'id': i + 1,
                'agent': 'planner',
                'step_name': step_name,
                'description': f"Planning step: {step_name}",
                'tool': f"gis_tool_{i+1}",
                'parameters': {'resolution': '10m', 'crs': 'EPSG:4326'},
                'timestamp': datetime.now() + timedelta(seconds=i*2),
                'status': 'planned'
            })
        
        return {'steps': steps, 'workflow_type': workflow_type}

class SimpleExecutorAgent:
    def __init__(self, tools=None):
        self.tools = tools or []
        self.execution_log = []
    
    def run_workflow(self, cot: Dict) -> Dict:
        """Execute the planned workflow"""
        time.sleep(2)  # Simulate execution time
        
        results = {
            'status': 'SUCCESS',
            'output_layers': ['flood_risk_map.tif', 'drainage_network.shp', 'risk_zones.geojson'],
            'statistics': {
                'high_risk_area': 18.5,
                'medium_risk_area': 32.1,
                'low_risk_area': 49.4
            },
            'execution_time': 42.3,
            'memory_used': '2.1 GB'
        }
        
        return results

class SimpleValidatorAgent:
    def __init__(self):
        self.validation_rules = {
            'crs_check': True,
            'data_availability': True,
            'parameter_validation': True
        }
    
    def check_step(self, step: Dict) -> bool:
        """Validate a workflow step"""
        # Simulate validation (occasionally return False for demo)
        return np.random.random() > 0.15
    
    @property
    def feedback(self) -> str:
        """Generate feedback for failed validation"""
        feedbacks = [
            "CRS mismatch detected between layers",
            "Missing required parameter: buffer_distance",
            "Data source temporarily unavailable",
            "Invalid coordinate range specified"
        ]
        return np.random.choice(feedbacks)

# Initialize agents with fallback
@st.cache_resource
def initialize_agents():
    try:
        # Try to use advanced agents with Groq integration
        groq_model = GROQ_CONFIG.get("default_model", "llama3-8b-8192")
        planner = AdvancedPlannerAgent(llm_model=groq_model)
        executor = AdvancedExecutorAgent()
        validator = AdvancedValidatorAgent()
        
        # Check if Groq API key is available
        if API_KEYS.get("groq"):
            st.success("🚀 Advanced AI agents loaded with Groq API integration!")
        else:
            st.warning("⚠️ Groq API key not found. Add GROQ_API_KEY to your environment variables for enhanced AI features.")
            
    except (NameError, ImportError):
        # Fallback to simple agents
        planner = SimplePlannerAgent()
        executor = SimpleExecutorAgent()
        validator = SimpleValidatorAgent()
        st.info("📋 Using basic agent functionality. Install full dependencies for advanced features.")
    
    return planner, executor, validator

def create_sample_geodata():
    """Create sample geospatial data for visualization"""
    try:
        # Try to use the utility function if available
        return generate_sample_data(data_type="flood", n_points=100)
    except (NameError, ImportError):
        # Fallback implementation
        # Mumbai coordinates
        mumbai_center = [19.0760, 72.8777]
        
        # Generate sample flood risk data
        np.random.seed(42)
        n_points = 100
        
        # Create random points around Mumbai
        lat_offset = np.random.normal(0, 0.1, n_points)
        lon_offset = np.random.normal(0, 0.1, n_points)
        
        data = {
            'latitude': mumbai_center[0] + lat_offset,
            'longitude': mumbai_center[1] + lon_offset,
            'risk_level': np.random.choice(['Low', 'Medium', 'High'], n_points, p=[0.5, 0.3, 0.2]),
            'elevation': np.random.uniform(0, 100, n_points),
            'population': np.random.randint(100, 10000, n_points)
        }
        
        df = pd.DataFrame(data)
        df['risk_score'] = df['risk_level'].map({'Low': 1, 'Medium': 2, 'High': 3})
        
        return df

def render_query_interface():
    """Render the Query Interface tab"""
    st.markdown(f'<h2 class="main-header">{app_config["icon"]} {app_config["title"]}</h2>', unsafe_allow_html=True)
    
    # Get example queries from config or use fallback
    try:
        example_queries = [query["query"] for query in EXAMPLE_QUERIES]
    except (NameError, KeyError):
        example_queries = [
            "Create flood risk map for Mumbai using 10-year rainfall data",
            "Find suitable industrial sites within 5km of highways in Bangalore",
            "Analyze vegetation health changes in Western Ghats over last 5 years",
            "Generate landslide susceptibility map for Himalayan region",
            "Identify optimal locations for solar farms in Rajasthan"
        ]
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("🔍 Natural Language Query")
        
        # Query input
        selected_example = st.selectbox(
            "Choose an example or write your own:",
            ["Custom Query"] + example_queries,
            index=1
        )
        
        if selected_example == "Custom Query":
            user_query = st.text_area(
                "Enter your geospatial analysis request:",
                placeholder="Describe what you want to analyze...",
                height=100,
                help=HELP_TEXT.get("query_interface", "Enter your analysis request in natural language")
            )
        else:
            user_query = st.text_area(
                "Enter your geospatial analysis request:",
                value=selected_example,
                height=100,
                help=HELP_TEXT.get("query_interface", "Enter your analysis request in natural language")
            )
        
        # Configuration options
        col1a, col1b = st.columns(2)
        
        with col1a:
            dataset_source = st.selectbox(
                "📊 Data Source",
                ["Bhoonidhi (ISRO)", "OpenStreetMap", "USGS Earth Explorer", "Custom Upload"]
            )
            
        with col1b:
            gpu_resources = st.slider(
                "⚡ GPU Resources",
                min_value=0,
                max_value=100,
                value=75,
                help="Adjust computational resources"
            )
    
    with col2:
        st.subheader("📊 Quick Stats")
        
        # Display system metrics using utility function if available
        try:
            col2a, col2b = st.columns(2)
            
            with col2a:
                st.markdown(render_metric_card("Active Agents", "3", "↑1"), unsafe_allow_html=True)
                st.markdown(render_metric_card("GPU Memory", f"{st.session_state.system_resources['gpu_memory_used']}/{st.session_state.system_resources['gpu_memory_total']}GB"), unsafe_allow_html=True)
            
            with col2b:
                st.markdown(render_metric_card("Success Rate", "88%", "↑2%"), unsafe_allow_html=True)
                st.markdown(render_metric_card("Avg. Runtime", "42s", "↓5s"), unsafe_allow_html=True)
        except (NameError, KeyError):
            # Fallback to simple metrics
            col2a, col2b = st.columns(2)
            
            with col2a:
                st.metric("Active Agents", "3", "↑1")
                st.metric("GPU Memory", "14.3/16GB")
            
            with col2b:
                st.metric("Success Rate", "88%", "↑2%")
                st.metric("Avg. Runtime", "42s", "↓5s")
        
        # Query history
        st.subheader("📝 Recent Queries")
        if st.session_state.query_history:
            for i, query in enumerate(st.session_state.query_history[-3:]):
                with st.expander(f"Query {len(st.session_state.query_history)-i}"):
                    st.write(query)
        else:
            st.info("No recent queries")
    
    # Action buttons
    col_btn1, col_btn2, col_btn3 = st.columns([2, 1, 1])
    
    with col_btn1:
        if st.button("🚀 Execute Workflow", type="primary", use_container_width=True):
            if user_query:
                st.session_state.query_history.append(user_query)
                st.session_state.current_query = user_query
                execute_workflow(user_query)
            else:
                error_msg = ERROR_MESSAGES.get("no_query", "Please enter a query first!")
                st.error(error_msg)
    
    with col_btn2:
        if st.button("⏹️ Emergency Stop", use_container_width=True):
            st.warning("Workflow execution stopped!")
            st.session_state.cot_steps = []
    
    with col_btn3:
        if st.button("🔄 Clear All", use_container_width=True):
            st.session_state.cot_steps = []
            st.session_state.results = None
            st.rerun()

def execute_workflow(query: str):
    """Execute the complete AI workflow"""
    planner, executor, validator = initialize_agents()
    
    # Progress tracking
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Step 1: Planning
    status_text.text("🧠 Planning workflow...")
    progress_bar.progress(20)
    
    cot = planner.generate(
        prompt=f"GIS Workflow: {query}",
        rag_db="qgis_docs",
        max_steps=6
    )
    
    st.session_state.cot_steps = cot['steps']
    
    # Step 2: Validation
    status_text.text("🛡️ Validating steps...")
    progress_bar.progress(50)
    
    for step in st.session_state.cot_steps:
        if not validator.check_step(step):
            step['status'] = 'revised'
            step['validation_note'] = validator.feedback
        else:
            step['status'] = 'validated'
    
    # Step 3: Execution
    status_text.text("⚙️ Executing workflow...")
    progress_bar.progress(80)
    
    results = executor.run_workflow(cot)
    st.session_state.results = results
    
    # Step 4: Complete
    status_text.text("✅ Workflow completed!")
    progress_bar.progress(100)
    
    time.sleep(1)
    progress_bar.empty()
    status_text.empty()
    
    # Generate workflow JSON
    st.session_state.workflow_json = {
        'query': query,
        'timestamp': datetime.now().isoformat(),
        'steps': st.session_state.cot_steps,
        'results': results,
        'configuration': {
            'gpu_resources': 75,
            'data_source': 'Bhoonidhi (ISRO)'
        }
    }
    
    st.success("🎉 Workflow executed successfully!")
    st.balloons()

def render_reasoning_tracker():
    """Render the Chain-of-Thought Reasoning Tracker tab"""
    st.header("🧠 Chain-of-Thought Reasoning Tracker")
    
    if not st.session_state.cot_steps:
        st.info("🔍 No reasoning steps available. Execute a workflow first!")
        return
    
    # Timeline controls
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        step_index = st.slider(
            "🕐 Timeline Position",
            min_value=0,
            max_value=len(st.session_state.cot_steps) - 1,
            value=len(st.session_state.cot_steps) - 1,
            help="Replay the reasoning process"
        )
    
    with col2:
        if st.button("⏮️ First Step"):
            step_index = 0
    
    with col3:
        if st.button("⏭️ Last Step"):
            step_index = len(st.session_state.cot_steps) - 1
    
    # Display steps up to selected index
    for i, step in enumerate(st.session_state.cot_steps[:step_index + 1]):
        agent_type = step.get('agent', 'planner')
        
        # Agent-specific styling
        if agent_type == 'planner':
            agent_emoji = "🧠"
            agent_class = "planner-agent"
            agent_name = "PLANNER"
        elif agent_type == 'executor':
            agent_emoji = "⚙️"
            agent_class = "executor-agent"
            agent_name = "EXECUTOR"
        else:
            agent_emoji = "🛡️"
            agent_class = "validator-agent"
            agent_name = "VALIDATOR"
        
        # Create step container
        with st.container():
            st.markdown(f"""
            <div class="agent-card {agent_class}">
                <h4>{agent_emoji} {agent_name} - Step {step['id']}</h4>
                <p><strong>{step['step_name']}</strong></p>
                <p>{step['description']}</p>
                <small>Tool: {step['tool']} | Status: {step.get('status', 'planned').upper()}</small>
            </div>
            """, unsafe_allow_html=True)
            
            # Show validation notes if any
            if 'validation_note' in step:
                st.warning(f"⚠️ Validation Issue: {step['validation_note']}")
            
            # Add typing effect simulation
            if i == step_index:
                with st.spinner("Thinking..."):
                    time.sleep(0.5)
    
    # Export options
    st.subheader("📤 Export Options")
    col_exp1, col_exp2 = st.columns(2)
    
    with col_exp1:
        if st.button("📝 Export as Markdown"):
            markdown_content = generate_cot_markdown()
            st.download_button(
                "💾 Download Markdown",
                markdown_content,
                file_name=f"cot_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                mime="text/markdown"
            )
    
    with col_exp2:
        if st.button("📊 Export as JSON"):
            json_content = json.dumps(st.session_state.cot_steps, indent=2, default=str)
            st.download_button(
                "💾 Download JSON",
                json_content,
                file_name=f"cot_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )

def generate_cot_markdown():
    """Generate markdown report of Chain-of-Thought process"""
    markdown = f"""# Chain-of-Thought Reasoning Log

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Query:** {st.session_state.get('current_query', 'N/A')}

---

## Reasoning Steps

"""
    
    for step in st.session_state.cot_steps:
        agent_type = step.get('agent', 'planner').upper()
        markdown += f"""
### Step {step['id']}: {step['step_name']}

**Agent:** {agent_type}  
**Tool:** {step['tool']}  
**Status:** {step.get('status', 'planned').upper()}  
**Description:** {step['description']}

"""
        if 'validation_note' in step:
            markdown += f"**⚠️ Validation Issue:** {step['validation_note']}\n\n"
    
    return markdown

def render_geospatial_output():
    """Render the Geospatial Output tab"""
    st.header("🗺️ Geospatial Results & Visualization")
    
    # Always show visualization for demo purposes
    results = st.session_state.results if st.session_state.results else {
        'status': 'SUCCESS',
        'output_layers': ['flood_risk_map.tif', 'drainage_network.shp', 'risk_zones.geojson'],
        'statistics': {
            'high_risk_area': 18.5,
            'medium_risk_area': 32.1,
            'low_risk_area': 49.4
        },
        'execution_time': 42.3,
        'memory_used': '2.1 GB'
    }
    
    # Results summary
    st.subheader("📊 Analysis Summary")
    
    # Metrics cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "High Risk Area",
            f"{results['statistics']['high_risk_area']:.1f}%",
            delta="-2.3%"
        )
    
    with col2:
        st.metric(
            "Medium Risk Area", 
            f"{results['statistics']['medium_risk_area']:.1f}%",
            delta="1.2%"
        )
    
    with col3:
        st.metric(
            "Low Risk Area",
            f"{results['statistics']['low_risk_area']:.1f}%", 
            delta="1.1%"
        )
    
    with col4:
        st.metric(
            "Execution Time",
            f"{results['execution_time']:.1f}s",
            delta="-5.2s"
        )
    
    # Map visualization
    st.subheader("🌍 Interactive Map")
    
    # Create sample geodata
    gdf = create_sample_geodata()
    
    # Map type selector
    col_map1, col_map2, col_map3 = st.columns([2, 1, 1])
    
    with col_map1:
        map_type = st.selectbox(
            "🗺️ Base Map",
            ["Satellite", "OpenStreetMap", "Terrain"]
        )
    
    with col_map2:
        show_3d = st.checkbox("🏔️ 3D View", value=False)
    
    with col_map3:
        show_layers = st.multiselect(
            "📊 Layers",
            ["Risk Zones", "Elevation", "Population"],
            default=["Risk Zones"]
        )
    
    try:
        if show_3d and HAS_PYDECK:
            # 3D PyDeck visualization
            view_state = pdk.ViewState(
                latitude=19.0760,
                longitude=72.8777,
                zoom=10,
                pitch=45
            )
            
            layer = pdk.Layer(
                'ScatterplotLayer',
                data=gdf,
                get_position='[longitude, latitude]',
                get_color='[risk_score * 80, 255 - risk_score * 80, 100, 160]',
                get_radius='elevation * 10',
                elevation_scale=4,
                elevation_range=[0, 1000],
                pickable=True,
                extruded=True
            )
            
            r = pdk.Deck(
                layers=[layer],
                initial_view_state=view_state,
                tooltip={'text': 'Risk: {risk_level}\nElevation: {elevation}m\nPopulation: {population}'}
            )
            
            st.pydeck_chart(r)
        
        elif HAS_FOLIUM:
            # 2D Folium map
            m = folium.Map(
                location=[19.0760, 72.8777],
                zoom_start=10,
                tiles='OpenStreetMap' if map_type == 'OpenStreetMap' else 'CartoDB positron'
            )
            
            # Add risk zones
            if "Risk Zones" in show_layers:
                for idx, row in gdf.iterrows():
                    color = {'Low': 'green', 'Medium': 'orange', 'High': 'red'}[row['risk_level']]
                    folium.CircleMarker(
                        location=[row['latitude'], row['longitude']],
                        radius=5,
                        popup=f"Risk: {row['risk_level']}<br>Population: {row['population']}",
                        color=color,
                        fill=True,
                        fillOpacity=0.6
                    ).add_to(m)
            
            # Display map
            map_data = st_folium(m, width=700, height=500)
        else:
            st.warning("Map visualization requires folium or pydeck. Install with 'pip install folium streamlit-folium' or 'pip install pydeck'")
            
            # Show simple plot as fallback
            st.subheader("📊 Risk Distribution")
            risk_counts = gdf['risk_level'].value_counts()
            st.bar_chart(risk_counts)
    except Exception as e:
        st.error(f"Error loading map: {e}")
        st.info("Showing simplified visualization instead")
        
        # Show simple plot as fallback
        risk_counts = gdf['risk_level'].value_counts()
        st.bar_chart(risk_counts)
    
    # Additional visualization
    st.subheader("📊 Risk Analysis by Population Density")
    
    # Create an example plot showing risk vs population
    try:
        if HAS_PLOTLY:
            fig = px.scatter(
                gdf, 
                x="population", 
                y="elevation",
                color="risk_level",
                size="risk_score",
                color_discrete_map={
                    "Low": "green",
                    "Medium": "orange",
                    "High": "red"
                },
                title="Population vs Elevation by Risk Level",
                labels={
                    "population": "Population",
                    "elevation": "Elevation (m)",
                    "risk_level": "Risk Level"
                }
            )
            
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)
        else:
            # Fallback to simpler charts
            st.subheader("Elevation by Risk Level")
            chart_data = pd.DataFrame({
                'Elevation': gdf.groupby('risk_level')['elevation'].mean()
            })
            st.bar_chart(chart_data)
    except Exception as e:
        st.error(f"Error creating chart: {e}")
    
    # Export panel
    st.subheader("📤 Export Results")
    
    col_exp1, col_exp2, col_exp3 = st.columns(3)
    
    with col_exp1:
        if st.button("💾 Download GeoTIFF"):
            st.info("📁 flood_risk_map.tif prepared for download")
            st.download_button(
                "⬇️ Download GeoTIFF",
                "Mock GeoTIFF data - this would be binary data in a real app",
                file_name="flood_risk_map.tif",
                mime="image/tiff"
            )
    
    with col_exp2:
        if st.button("💾 Download GeoJSON"):
            geojson_data = gdf.to_json()
            st.download_button(
                "⬇️ Save GeoJSON",
                geojson_data,
                file_name="risk_analysis.geojson",
                mime="application/geo+json"
            )
    
    with col_exp3:
        if st.button("📄 Generate PDF Report"):
            st.info("📊 Generating comprehensive PDF report...")
            
            # Show mock PDF generation complete message
            with st.spinner("Generating report..."):
                time.sleep(2)
            st.success("✅ PDF Report generated successfully!")
            st.download_button(
                "⬇️ Download PDF Report",
                "Mock PDF data - this would be binary data in a real app",
                file_name="flood_risk_report.pdf",
                mime="application/pdf"
            )

def render_workflow_inspector():
    """Render the Workflow Inspector tab"""
    st.header("🔍 Workflow Inspector")
    
    # Always show workflow data for demo
    workflow_data = st.session_state.workflow_json
    if not workflow_data:
        # Create mock workflow data if none exists
        workflow_data = {
            'query': 'Create flood risk map for Mumbai using 10-year rainfall data',
            'timestamp': datetime.now().isoformat(),
            'steps': st.session_state.cot_steps if 'cot_steps' in st.session_state and st.session_state.cot_steps else [],
            'results': {
                'status': 'SUCCESS',
                'output_layers': ['flood_risk_map.tif', 'drainage_network.shp', 'risk_zones.geojson'],
                'statistics': {
                    'high_risk_area': 18.5,
                    'medium_risk_area': 32.1,
                    'low_risk_area': 49.4
                }
            },
            'configuration': {
                'gpu_resources': 75,
                'data_source': 'Bhoonidhi (ISRO)',
                'parameters': {
                    'resolution': '10m',
                    'crs': 'EPSG:4326',
                    'rainfall_return_period': '10-year',
                    'flow_accumulation_threshold': 1000
                }
            }
        }
        st.session_state.workflow_json = workflow_data
    
    # Display options
    col1, col2 = st.columns([1, 1])
    
    with col1:
        view_format = st.radio(
            "📄 Display Format",
            ["JSON", "YAML"],
            horizontal=True
        )
    
    with col2:
        edit_mode = st.checkbox("✏️ Enable Parameter Editing")
    
    # Display workflow data
    if view_format == "JSON":
        if edit_mode:
            # Editable JSON
            st.subheader("✏️ Editable Workflow JSON")
            edited_json = st.text_area(
                "Modify parameters:",
                value=json.dumps(workflow_data, indent=2, default=str),
                height=400
            )
            
            col_edit1, col_edit2 = st.columns(2)
            
            with col_edit1:
                if st.button("✅ Validate Changes"):
                    try:
                        json.loads(edited_json)
                        st.success("✅ Valid JSON format")
                    except json.JSONDecodeError as e:
                        st.error(f"❌ Invalid JSON: {e}")
            
            with col_edit2:
                if st.button("🔄 Re-run with Modifications"):
                    try:
                        modified_workflow = json.loads(edited_json)
                        st.session_state.workflow_json = modified_workflow
                        st.success("🔄 Workflow updated! Re-execute to apply changes.")
                    except Exception as e:
                        st.error(f"❌ Error updating workflow: {e}")
        
        else:
            # Read-only JSON with syntax highlighting
            st.json(workflow_data)
    
    else:
        # YAML format
        yaml_content = yaml.dump(workflow_data, default_flow_style=False, sort_keys=False)
        st.code(yaml_content, language='yaml')
    
    # Parameter documentation
    st.subheader("📚 Parameter Documentation")
    
    with st.expander("🔧 Tool Parameters", expanded=False):
        st.markdown("""
        **Common GIS Parameters:**
        - `resolution`: Spatial resolution in meters (e.g., '10m', '30m')
        - `crs`: Coordinate Reference System (e.g., 'EPSG:4326', 'EPSG:32643')
        - `buffer_distance`: Buffer distance in map units
        - `threshold`: Analysis threshold value
        - `method`: Algorithm method ('D8', 'D-infinity', etc.)
        """)
    
    with st.expander("🌍 Data Sources", expanded=False):
        st.markdown("""
        **Available Data Sources:**
        - **Bhoonidhi**: ISRO's geospatial data portal
        - **OpenStreetMap**: Community-driven mapping data
        - **USGS**: US Geological Survey datasets
        - **Custom**: User-uploaded datasets
        """)
    
    # Workflow comparison
    st.subheader("⚖️ Version Comparison")
    
    if st.checkbox("🔄 Compare with Previous Version"):
        col_comp1, col_comp2 = st.columns(2)
        
        with col_comp1:
            st.write("**Current Version**")
            st.json({
                "steps": 6, 
                "status": "active",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "model": "Groq LLaMA3-8B"
            })
        
        with col_comp2:
            st.write("**Previous Version**")
            st.json({
                "steps": 5, 
                "status": "completed",
                "timestamp": (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S"),
                "model": "GPT-4"
            })

def render_system_diagnostics():
    """Render the System Diagnostics tab"""
    st.header("🔧 System Diagnostics & Performance")
    
    # Agent Performance Matrix
    st.subheader("🤖 Agent Performance Matrix")
    
    metrics = st.session_state.agent_metrics
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 🧠 Planner Agent")
        st.metric("Accuracy", f"{metrics['planner']['accuracy']}%", "↑2%")
        st.metric("Avg. Steps", f"{metrics['planner']['avg_steps']}", "↓0.3")
        st.metric("Total Queries", f"{metrics['planner']['total_queries']}")
    
    with col2:
        st.markdown("### ⚙️ Executor Agent")
        st.metric("Success Rate", f"{metrics['executor']['success_rate']}%", "↑1%")
        st.metric("Avg. Runtime", f"{metrics['executor']['avg_runtime']}s", "↓5s")
        st.metric("Total Executions", f"{metrics['executor']['total_executions']}")
    
    with col3:
        st.markdown("### 🛡️ Validator Agent")
        st.metric("Error Detection", f"{metrics['validator']['error_detection']}%", "↑3%")
        st.metric("False Positives", f"{metrics['validator']['false_positives']}%", "↓1%")
        st.metric("Total Validations", f"{metrics['validator']['total_validations']}")
    
    # Resource Utilization
    st.subheader("📊 Resource Utilization")
    
    resources = st.session_state.system_resources
    
    col_res1, col_res2 = st.columns(2)
    
    with col_res1:
        # GPU Memory gauge
        fig_gpu = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = resources['gpu_memory_used'],
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "GPU Memory (GB)"},
            delta = {'reference': 12.0},
            gauge = {
                'axis': {'range': [None, resources['gpu_memory_total']]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 8], 'color': "lightgray"},
                    {'range': [8, 12], 'color': "yellow"},
                    {'range': [12, 16], 'color': "red"}],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 15
                }
            }
        ))
        fig_gpu.update_layout(height=300)
        st.plotly_chart(fig_gpu, use_container_width=True)
    
    with col_res2:
        # VRAM Utilization
        fig_vram = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = resources['vram_utilization'],
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "VRAM Utilization (%)"},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkgreen"},
                'steps': [
                    {'range': [0, 50], 'color': "lightgray"},
                    {'range': [50, 80], 'color': "yellow"},
                    {'range': [80, 100], 'color': "red"}],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        fig_vram.update_layout(height=300)
        st.plotly_chart(fig_vram, use_container_width=True)
    
    # Error Analysis
    st.subheader("🚨 Error Frequency Analysis")
    
    error_data = {
        'Error Type': ['CRS Mismatch', 'Data Gaps', 'Parameter Errors', 'Network Issues', 'Memory Overflow'],
        'Frequency': [42, 28, 18, 8, 4],
        'Severity': ['High', 'Medium', 'High', 'Low', 'Critical']
    }
    
    error_df = pd.DataFrame(error_data)
    
    fig_errors = px.bar(
        error_df, 
        x='Error Type', 
        y='Frequency',
        color='Severity',
        color_discrete_map={
            'Low': '#4CAF50',
            'Medium': '#FF9800', 
            'High': '#F44336',
            'Critical': '#9C27B0'
        },
        title="Error Distribution (Last 30 Days)"
    )
    
    st.plotly_chart(fig_errors, use_container_width=True)
    
    # RAG Knowledge Base Stats
    st.subheader("📚 RAG Knowledge Base Statistics")
    
    col_rag1, col_rag2, col_rag3, col_rag4 = st.columns(4)
    
    with col_rag1:
        st.metric("QGIS Tools", "142", "↑12")
    
    with col_rag2:
        st.metric("GRASS Functions", "68", "↑5")
    
    with col_rag3:
        st.metric("Validated Workflows", "23", "↑3")
    
    with col_rag4:
        st.metric("Knowledge Updates", "156", "↑23")
    
    # System Health Alerts
    st.subheader("⚠️ System Health Alerts")
    
    alerts = [
        {"type": "warning", "message": "GPU temperature approaching threshold (82°C)", "time": "2 min ago"},
        {"type": "info", "message": "Knowledge base updated with new QGIS tools", "time": "15 min ago"},
        {"type": "success", "message": "All agents operating within normal parameters", "time": "1 hour ago"}
    ]
    
    for alert in alerts:
        if alert["type"] == "warning":
            st.warning(f"⚠️ {alert['message']} - {alert['time']}")
        elif alert["type"] == "info":
            st.info(f"ℹ️ {alert['message']} - {alert['time']}")
        else:
            st.success(f"✅ {alert['message']} - {alert['time']}")

def main():
    """Main application function"""
    initialize_session_state()
    
    # Sidebar navigation
    with st.sidebar:
        st.image("https://via.placeholder.com/150x50/2E86C1/FFFFFF?text=ISRO", width=150)
        
        selected = option_menu(
            menu_title="Navigation",
            options=["Query Interface", "Reasoning Tracker", "Geospatial Output", "Workflow Inspector", "System Diagnostics"],
            icons=["search", "brain", "globe", "file-code", "gear"],
            menu_icon="list",
            default_index=0,
            orientation="vertical"
        )
        
        # Quick actions
        st.markdown("---")
        st.subheader("🚀 Quick Actions")
        
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.rerun()
        
        if st.button("📊 Export All", use_container_width=True):
            st.info("📁 Preparing comprehensive export...")
        
        if st.button("🌙 Dark Mode", use_container_width=True):
            st.info("🎨 Theme toggle coming soon...")
        
        # System status
        st.markdown("---")
        st.subheader("🖥️ System Status")
        st.success("🟢 All systems operational")
        st.info("🔧 GPU: Optimal")
        st.info("🌐 Network: Connected")
        
        # API Status
        st.subheader("🔑 API Status")
        try:
            groq_status = "✅ Connected" if API_KEYS.get("groq") else "❌ Not configured"
            st.info(f"Groq API: {groq_status}")
            
            if API_KEYS.get("groq"):
                st.info(f"Model: {GROQ_CONFIG.get('default_model', 'llama3-8b-8192')}")
            else:
                st.warning("Set GROQ_API_KEY environment variable")
        except (NameError, KeyError):
            st.info("API configuration not available")

    # Main content area
    if selected == "Query Interface":
        render_query_interface()
    elif selected == "Reasoning Tracker":
        render_reasoning_tracker()
    elif selected == "Geospatial Output":
        render_geospatial_output()
    elif selected == "Workflow Inspector":
        render_workflow_inspector()
    elif selected == "System Diagnostics":
        render_system_diagnostics()

if __name__ == "__main__":
    main()