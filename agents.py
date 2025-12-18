"""
Advanced AI Agent implementations for GeoWorkflow Orchestrator with Groq API integration
"""

import asyncio
import json
import logging
import os
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from dataclasses import dataclass
from enum import Enum

# Groq API client
try:
    from groq import Groq
    HAS_GROQ = True
except ImportError:
    HAS_GROQ = False
    logging.warning("Groq client not installed. Install with: pip install groq")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AgentStatus(Enum):
    IDLE = "idle"
    PLANNING = "planning"
    EXECUTING = "executing"
    VALIDATING = "validating"
    ERROR = "error"
    COMPLETED = "completed"

@dataclass
class WorkflowStep:
    id: int
    agent_type: str
    step_name: str
    description: str
    tool: str
    parameters: Dict[str, Any]
    timestamp: datetime
    status: str = "planned"
    execution_time: Optional[float] = None
    validation_notes: List[str] = None
    
    def __post_init__(self):
        if self.validation_notes is None:
            self.validation_notes = []

@dataclass
class ValidationResult:
    is_valid: bool
    confidence: float
    issues: List[str]
    suggestions: List[str]
    auto_fix_available: bool = False

class AdvancedPlannerAgent:
    """Enhanced Planner Agent with Groq API integration"""
    
    def __init__(self, llm_model: str = "llama3-8b-8192", knowledge_base_path: str = None):
        self.llm_model = llm_model
        self.status = AgentStatus.IDLE
        self.knowledge_base = self._load_knowledge_base(knowledge_base_path)
        self.execution_history = []
        
        # Initialize Groq client
        self.groq_client = None
        if HAS_GROQ:
            api_key = os.getenv("GROQ_API_KEY")
            if api_key:
                self.groq_client = Groq(api_key=api_key)
                logger.info(f"Groq client initialized with model: {llm_model}")
            else:
                logger.warning("GROQ_API_KEY not found in environment variables")
        
        self.performance_metrics = {
            'total_queries': 0,
            'successful_plans': 0,
            'avg_steps': 0.0,
            'accuracy_score': 0.92
        }
    
    def _load_knowledge_base(self, path: Optional[str]) -> Dict[str, Any]:
        """Load geospatial workflow knowledge base"""
        return {
            "flood_analysis": {
                "required_data": ["DEM", "Rainfall", "Drainage_Network"],
                "steps": [
                    "Acquire high-resolution DEM data",
                    "Calculate slope and aspect",
                    "Derive flow direction and accumulation",
                    "Process rainfall intensity data",
                    "Generate flood probability surfaces",
                    "Create risk classification zones"
                ],
                "tools": ["whitebox.flow_accumulation", "gdal.slope", "qgis.reclassify"],
                "validation_rules": ["crs_consistency", "data_coverage", "resolution_compatibility"]
            },
            "site_selection": {
                "required_data": ["Land_Use", "Transportation", "Infrastructure", "Restrictions"],
                "steps": [
                    "Define selection criteria",
                    "Create buffer zones around infrastructure",
                    "Apply exclusion constraints",
                    "Calculate accessibility scores",
                    "Generate suitability index",
                    "Rank candidate locations"
                ],
                "tools": ["qgis.buffer", "grass.r.mapcalc", "postgis.distance"],
                "validation_rules": ["constraint_coverage", "accessibility_validation", "zoning_compliance"]
            },
            "vegetation_analysis": {
                "required_data": ["Satellite_Imagery", "Ground_Truth", "Climate_Data"],
                "steps": [
                    "Preprocess satellite imagery",
                    "Calculate vegetation indices (NDVI, EVI)",
                    "Apply atmospheric corrections",
                    "Classify vegetation types",
                    "Analyze temporal changes",
                    "Generate health assessment maps"
                ],
                "tools": ["gdal.translate", "grass.i.vi", "sklearn.classify"],
                "validation_rules": ["spectral_quality", "temporal_consistency", "ground_truth_alignment"]
            }
        }
    
    async def generate_workflow(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Generate comprehensive workflow plan"""
        self.status = AgentStatus.PLANNING
        self.performance_metrics['total_queries'] += 1
        
        try:
            # Analyze query intent
            workflow_type = self._classify_query(query)
            logger.info(f"Classified query as: {workflow_type}")
            
            # Get domain-specific template
            template = self.knowledge_base.get(workflow_type, self.knowledge_base["flood_analysis"])
            
            # Generate detailed steps
            steps = []
            for i, step_desc in enumerate(template["steps"]):
                step = WorkflowStep(
                    id=i + 1,
                    agent_type="planner",
                    step_name=step_desc,
                    description=f"Execute {step_desc} for {workflow_type}",
                    tool=template["tools"][min(i, len(template["tools"]) - 1)],
                    parameters=self._generate_parameters(step_desc, context),
                    timestamp=datetime.now() + timedelta(seconds=i * 2)
                )
                steps.append(step)
            
            workflow = {
                'workflow_id': f"wf_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                'workflow_type': workflow_type,
                'query': query,
                'steps': steps,
                'estimated_duration': len(steps) * 15,  # seconds
                'required_resources': self._estimate_resources(workflow_type),
                'validation_rules': template["validation_rules"],
                'generated_at': datetime.now()
            }
            
            self.status = AgentStatus.COMPLETED
            self.performance_metrics['successful_plans'] += 1
            self.performance_metrics['avg_steps'] = np.mean([len(w.get('steps', [])) for w in self.execution_history[-10:]] + [len(steps)])
            
            return workflow
            
        except Exception as e:
            self.status = AgentStatus.ERROR
            logger.error(f"Planning failed: {e}")
            raise
    
    def _classify_query(self, query: str) -> str:
        """Classify query into workflow type"""
        query_lower = query.lower()
        
        flood_keywords = ['flood', 'inundation', 'water', 'rainfall', 'drainage']
        site_keywords = ['site', 'location', 'suitable', 'industrial', 'selection']
        vegetation_keywords = ['vegetation', 'ndvi', 'forest', 'crop', 'health']
        
        if any(keyword in query_lower for keyword in flood_keywords):
            return "flood_analysis"
        elif any(keyword in query_lower for keyword in site_keywords):
            return "site_selection"
        elif any(keyword in query_lower for keyword in vegetation_keywords):
            return "vegetation_analysis"
        else:
            return "flood_analysis"  # Default
    
    def _generate_parameters(self, step_desc: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Generate appropriate parameters for each step"""
        base_params = {
            'crs': 'EPSG:4326',
            'resolution': '10m',
            'output_format': 'GeoTIFF'
        }
        
        if 'slope' in step_desc.lower():
            base_params.update({
                'algorithm': 'Horn',
                'scale_factor': 1.0,
                'units': 'degrees'
            })
        elif 'buffer' in step_desc.lower():
            base_params.update({
                'distance': 1000,
                'units': 'meters',
                'dissolve': True
            })
        elif 'classification' in step_desc.lower():
            base_params.update({
                'method': 'maximum_likelihood',
                'training_samples': 1000,
                'accuracy_threshold': 0.85
            })
        
        return base_params
    
    def _estimate_resources(self, workflow_type: str) -> Dict[str, Any]:
        """Estimate computational resources needed"""
        resource_profiles = {
            "flood_analysis": {
                'cpu_cores': 4,
                'memory_gb': 8,
                'gpu_required': False,
                'storage_gb': 5
            },
            "site_selection": {
                'cpu_cores': 2,
                'memory_gb': 4,
                'gpu_required': False,
                'storage_gb': 2
            },
            "vegetation_analysis": {
                'cpu_cores': 8,
                'memory_gb': 16,
                'gpu_required': True,
                'storage_gb': 20
            }
        }
        
        return resource_profiles.get(workflow_type, resource_profiles["flood_analysis"])

    def generate(self, prompt: str, rag_db: str = "qgis_docs", max_steps: int = 8) -> Dict:
        """Generate chain-of-thought planning steps using Groq API"""
        if not self.groq_client:
            # Fallback to the existing method
            return self._fallback_generate(prompt, max_steps)
        
        try:
            # Create system message for geospatial workflow planning
            system_message = """You are an expert geospatial analyst and workflow planner. Your task is to break down geospatial analysis requests into detailed, executable steps.

For each step, provide:
1. Step name (concise)
2. Description (detailed)
3. Required tool/function
4. Parameters needed
5. Expected output

Focus on practical GIS workflows using tools like QGIS, GRASS, GDAL, PostGIS, and Python geospatial libraries.

Respond in JSON format with a 'steps' array containing the workflow steps."""

            # Create user message with domain context
            user_message = f"""
Geospatial Analysis Request: {prompt}

Please create a detailed workflow with up to {max_steps} steps. Consider:
- Data acquisition and preprocessing
- Spatial analysis techniques
- Quality validation
- Output generation

Knowledge Base Context: Using {rag_db} documentation for tool recommendations.
"""

            # Call Groq API
            response = self.groq_client.chat.completions.create(
                model=self.llm_model,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.7,
                max_tokens=2048,
                top_p=1,
                stream=False
            )
            
            # Parse response
            response_content = response.choices[0].message.content
            
            # Try to extract JSON from response
            try:
                # Look for JSON content in the response
                import re
                json_match = re.search(r'\{.*\}', response_content, re.DOTALL)
                if json_match:
                    workflow_data = json.loads(json_match.group())
                else:
                    # If no JSON found, create structured response from text
                    workflow_data = self._parse_text_response(response_content, max_steps)
            except json.JSONDecodeError:
                workflow_data = self._parse_text_response(response_content, max_steps)
            
            # Format steps for the application
            formatted_steps = []
            steps_data = workflow_data.get('steps', [])
            
            for i, step_data in enumerate(steps_data[:max_steps]):
                step = {
                    'id': i + 1,
                    'agent': 'planner',
                    'step_name': step_data.get('name', f'Step {i+1}'),
                    'description': step_data.get('description', 'Processing step'),
                    'tool': step_data.get('tool', 'qgis_tool'),
                    'parameters': step_data.get('parameters', {'resolution': '10m', 'crs': 'EPSG:4326'}),
                    'timestamp': datetime.now() + timedelta(seconds=i*2),
                    'status': 'planned'
                }
                formatted_steps.append(step)
            
            # Determine workflow type
            workflow_type = self._classify_query(prompt)
            
            self.performance_metrics['total_queries'] += 1
            self.performance_metrics['successful_plans'] += 1
            
            return {
                'steps': formatted_steps, 
                'workflow_type': workflow_type,
                'llm_model': self.llm_model,
                'generated_by': 'groq_api'
            }
            
        except Exception as e:
            logger.error(f"Groq API call failed: {e}")
            # Fallback to basic implementation
            return self._fallback_generate(prompt, max_steps)

    def _parse_text_response(self, response_text: str, max_steps: int) -> Dict:
        """Parse text response when JSON parsing fails"""
        lines = response_text.split('\n')
        steps = []
        
        current_step = {}
        step_count = 0
        
        for line in lines:
            line = line.strip()
            if not line or step_count >= max_steps:
                continue
                
            # Look for step indicators
            if any(indicator in line.lower() for indicator in ['step', 'phase', '1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.']):
                if current_step:
                    steps.append(current_step)
                    current_step = {}
                    step_count += 1
                
                current_step = {
                    'name': line,
                    'description': line,
                    'tool': 'qgis_processing',
                    'parameters': {'crs': 'EPSG:4326', 'resolution': '10m'}
                }
        
        if current_step and step_count < max_steps:
            steps.append(current_step)
        
        return {'steps': steps}

    def _fallback_generate(self, prompt: str, max_steps: int) -> Dict:
        """Fallback method when Groq API is not available"""
        # This is the existing simple implementation
        steps = []
        
        # Simulate planning based on query type
        if "flood" in prompt.lower():
            workflow_type = "flood_analysis"
            base_steps = ["DEM acquisition", "Slope calculation", "Flow accumulation", "Risk mapping"]
        elif "site" in prompt.lower() or "industrial" in prompt.lower():
            workflow_type = "site_selection"
            base_steps = ["Buffer analysis", "Accessibility mapping", "Constraint overlay", "Suitability scoring"]
        else:
            workflow_type = "vegetation_analysis"
            base_steps = ["NDVI calculation", "Classification", "Change detection", "Health assessment"]
        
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
        
        return {'steps': steps, 'workflow_type': workflow_type, 'generated_by': 'fallback'}

class AdvancedExecutorAgent:
    """Enhanced Executor Agent with Groq API integration for execution planning"""
    
    def __init__(self, tools_registry: Dict[str, Any] = None):
        self.status = AgentStatus.IDLE
        self.tools_registry = tools_registry or self._initialize_tools()
        self.execution_log = []
        
        # Initialize Groq client for execution optimization
        self.groq_client = None
        if HAS_GROQ:
            api_key = os.getenv("GROQ_API_KEY")
            if api_key:
                self.groq_client = Groq(api_key=api_key)
                logger.info("Groq client initialized for Executor Agent")
        
        self.performance_metrics = {
            'total_executions': 0,
            'successful_executions': 0,
            'avg_runtime': 0.0,
            'error_rate': 0.12
        }
    
    def _initialize_tools(self) -> Dict[str, Any]:
        """Initialize available GIS tools"""
        return {
            'whitebox.flow_accumulation': self._mock_whitebox_tool,
            'gdal.slope': self._mock_gdal_tool,
            'qgis.buffer': self._mock_qgis_tool,
            'grass.r.mapcalc': self._mock_grass_tool,
            'sklearn.classify': self._mock_sklearn_tool
        }
    
    async def execute_workflow(self, workflow: Dict[str, Any]) -> Dict[str, Any]:
        """Execute complete workflow with monitoring"""
        self.status = AgentStatus.EXECUTING
        self.performance_metrics['total_executions'] += 1
        
        start_time = datetime.now()
        results = {
            'workflow_id': workflow['workflow_id'],
            'status': 'RUNNING',
            'executed_steps': [],
            'outputs': [],
            'errors': [],
            'performance': {}
        }
        
        try:
            for step in workflow['steps']:
                step_result = await self._execute_step(step)
                results['executed_steps'].append(step_result)
                
                if step_result['status'] == 'FAILED':
                    results['errors'].append(step_result['error'])
                    # Attempt auto-recovery
                    if await self._attempt_recovery(step, step_result):
                        step_result = await self._execute_step(step)
                        results['executed_steps'][-1] = step_result
                
                if step_result['status'] == 'SUCCESS':
                    results['outputs'].extend(step_result.get('outputs', []))
            
            # Final status determination
            failed_steps = [s for s in results['executed_steps'] if s['status'] == 'FAILED']
            if not failed_steps:
                results['status'] = 'SUCCESS'
                self.performance_metrics['successful_executions'] += 1
            else:
                results['status'] = 'PARTIAL_SUCCESS' if len(failed_steps) < len(workflow['steps']) else 'FAILED'
            
            # Calculate performance metrics
            execution_time = (datetime.now() - start_time).total_seconds()
            results['performance'] = {
                'total_time': execution_time,
                'steps_completed': len([s for s in results['executed_steps'] if s['status'] == 'SUCCESS']),
                'memory_peak': np.random.uniform(1.5, 3.2),  # GB
                'cpu_avg': np.random.uniform(45, 85)  # %
            }
            
            self.performance_metrics['avg_runtime'] = np.mean([execution_time] + [r.get('performance', {}).get('total_time', 0) for r in self.execution_log[-10:]])
            
            self.status = AgentStatus.COMPLETED
            self.execution_log.append(results)
            
            return results
            
        except Exception as e:
            self.status = AgentStatus.ERROR
            results['status'] = 'ERROR'
            results['errors'].append(str(e))
            logger.error(f"Workflow execution failed: {e}")
            return results
    
    def run_workflow(self, cot: Dict) -> Dict:
        """Execute the planned workflow (synchronous version for compatibility)"""
        # Extract steps from the chain-of-thought data
        steps = cot.get('steps', [])
        
        # Simulate execution time
        import time
        execution_start = time.time()
        
        try:
            # Use Groq to optimize execution if available
            if self.groq_client and len(steps) > 3:
                optimized_plan = self._optimize_execution_with_groq(steps)
                logger.info("Execution plan optimized using Groq API")
            
            # Execute steps
            output_layers = []
            statistics = {}
            
            for step in steps:
                step_result = self._execute_step(step)
                if step_result.get('output'):
                    output_layers.append(step_result['output'])
            
            # Generate realistic results based on workflow type
            workflow_type = cot.get('workflow_type', 'flood_analysis')
            
            if workflow_type == 'flood_analysis':
                output_layers = ['flood_risk_map.tif', 'drainage_network.shp', 'risk_zones.geojson']
                statistics = {
                    'high_risk_area': np.random.uniform(15, 25),
                    'medium_risk_area': np.random.uniform(25, 40),
                    'low_risk_area': np.random.uniform(40, 60)
                }
            elif workflow_type == 'site_selection':
                output_layers = ['suitability_map.tif', 'candidate_sites.shp', 'ranking_results.json']
                statistics = {
                    'total_candidate_sites': np.random.randint(15, 50),
                    'highly_suitable': np.random.randint(3, 8),
                    'moderately_suitable': np.random.randint(5, 15)
                }
            else:  # vegetation_analysis
                output_layers = ['ndvi_map.tif', 'vegetation_classes.shp', 'health_index.tif']
                statistics = {
                    'healthy_vegetation': np.random.uniform(60, 80),
                    'stressed_vegetation': np.random.uniform(15, 25),
                    'degraded_areas': np.random.uniform(5, 15)
                }
            
            execution_time = time.time() - execution_start
            
            # Update performance metrics
            self.performance_metrics['total_executions'] += 1
            self.performance_metrics['successful_executions'] += 1
            self.performance_metrics['avg_runtime'] = (
                self.performance_metrics['avg_runtime'] * 0.9 + execution_time * 0.1
            )
            
            results = {
                'status': 'SUCCESS',
                'output_layers': output_layers,
                'statistics': statistics,
                'execution_time': execution_time,
                'memory_used': f'{np.random.uniform(1.5, 3.5):.1f} GB',
                'steps_executed': len(steps),
                'workflow_type': workflow_type,
                'optimization_used': self.groq_client is not None
            }
            
            return results
            
        except Exception as e:
            logger.error(f"Workflow execution failed: {e}")
            return {
                'status': 'FAILED',
                'error': str(e),
                'execution_time': time.time() - execution_start,
                'steps_executed': 0
            }

    def _optimize_execution_with_groq(self, steps: List[Dict]) -> Dict:
        """Use Groq to optimize execution plan"""
        if not self.groq_client:
            return {}
        
        try:
            system_message = """You are an expert in GIS workflow optimization. Analyze the given workflow steps and suggest optimizations for:
1. Parallel execution opportunities
2. Resource allocation
3. Step reordering for efficiency
4. Caching opportunities

Respond with optimization suggestions in JSON format."""

            steps_text = "\n".join([f"{i+1}. {step.get('step_name', 'Unknown')}: {step.get('description', '')}" for i, step in enumerate(steps)])
            
            user_message = f"""
Workflow Steps to Optimize:
{steps_text}

Please analyze and provide optimization recommendations.
"""

            response = self.groq_client.chat.completions.create(
                model="mixtral-8x7b-32768",  # Use more powerful model for optimization
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.3,  # Lower temperature for more focused optimization
                max_tokens=1024
            )
            
            optimization_text = response.choices[0].message.content
            logger.info(f"Groq optimization suggestions: {optimization_text}")
            
            return {"optimization_suggestions": optimization_text}
            
        except Exception as e:
            logger.error(f"Groq optimization failed: {e}")
            return {}

    async def _execute_step(self, step: WorkflowStep) -> Dict[str, Any]:
        """Execute individual workflow step"""
        step_start = datetime.now()
        
        try:
            # Simulate tool execution
            tool_func = self.tools_registry.get(step.tool, self._mock_generic_tool)
            output = await tool_func(step.parameters)
            
            execution_time = (datetime.now() - step_start).total_seconds()
            
            return {
                'step_id': step.id,
                'step_name': step.step_name,
                'tool': step.tool,
                'status': 'SUCCESS',
                'execution_time': execution_time,
                'outputs': output.get('files', []),
                'metadata': output.get('metadata', {})
            }
            
        except Exception as e:
            return {
                'step_id': step.id,
                'step_name': step.step_name,
                'tool': step.tool,
                'status': 'FAILED',
                'error': str(e),
                'execution_time': (datetime.now() - step_start).total_seconds()
            }
    
    async def _attempt_recovery(self, step: WorkflowStep, failed_result: Dict[str, Any]) -> bool:
        """Attempt to recover from step failure"""
        error_msg = failed_result.get('error', '').lower()
        
        # CRS mismatch recovery
        if 'crs' in error_msg or 'projection' in error_msg:
            step.parameters['crs'] = 'EPSG:32643'  # UTM Zone 43N for India
            logger.info(f"Attempting CRS recovery for step {step.id}")
            return True
        
        # Memory error recovery
        if 'memory' in error_msg or 'out of memory' in error_msg:
            step.parameters['chunk_size'] = step.parameters.get('chunk_size', 1000) // 2
            logger.info(f"Attempting memory optimization for step {step.id}")
            return True
        
        return False
    
    # Mock tool implementations
    async def _mock_whitebox_tool(self, params: Dict[str, Any]) -> Dict[str, Any]:
        await asyncio.sleep(np.random.uniform(1, 3))
        return {
            'files': ['flow_accumulation.tif'],
            'metadata': {'cells_processed': 1000000, 'max_accumulation': 15670}
        }
    
    async def _mock_gdal_tool(self, params: Dict[str, Any]) -> Dict[str, Any]:
        await asyncio.sleep(np.random.uniform(0.5, 2))
        return {
            'files': ['slope_map.tif'],
            'metadata': {'min_slope': 0.0, 'max_slope': 89.3, 'avg_slope': 12.7}
        }
    
    async def _mock_qgis_tool(self, params: Dict[str, Any]) -> Dict[str, Any]:
        await asyncio.sleep(np.random.uniform(0.3, 1.5))
        return {
            'files': ['buffer_zones.shp'],
            'metadata': {'features_created': 245, 'total_area': 125.6}
        }
    
    async def _mock_grass_tool(self, params: Dict[str, Any]) -> Dict[str, Any]:
        await asyncio.sleep(np.random.uniform(1, 4))
        return {
            'files': ['calculated_surface.tif'],
            'metadata': {'expression_evaluated': True, 'output_range': [0, 100]}
        }
    
    async def _mock_sklearn_tool(self, params: Dict[str, Any]) -> Dict[str, Any]:
        await asyncio.sleep(np.random.uniform(2, 6))
        return {
            'files': ['classification_result.tif'],
            'metadata': {'accuracy': 0.87, 'classes': 5, 'training_samples': 1000}
        }
    
    async def _mock_generic_tool(self, params: Dict[str, Any]) -> Dict[str, Any]:
        await asyncio.sleep(np.random.uniform(0.5, 2))
        return {
            'files': ['generic_output.tif'],
            'metadata': {'status': 'completed'}
        }

class AdvancedValidatorAgent:
    """Enhanced Validator Agent with Groq-powered intelligent validation"""
    
    def __init__(self, validation_rules: Dict[str, Any] = None):
        self.status = AgentStatus.IDLE
        self.validation_rules = validation_rules or self._load_validation_rules()
        self.validation_history = []
        
        # Initialize Groq client for intelligent validation
        self.groq_client = None
        if HAS_GROQ:
            api_key = os.getenv("GROQ_API_KEY")
            if api_key:
                self.groq_client = Groq(api_key=api_key)
                logger.info("Groq client initialized for Validator Agent")
        
        self.performance_metrics = {
            'total_validations': 0,
            'errors_detected': 0,
            'false_positives': 0,
            'accuracy': 0.94
        }
    
    def _load_validation_rules(self) -> Dict[str, Any]:
        """Load comprehensive validation rules"""
        return {
            'crs_consistency': {
                'description': 'Ensure all datasets use compatible coordinate systems',
                'severity': 'HIGH',
                'auto_fix': True
            },
            'data_coverage': {
                'description': 'Verify spatial coverage requirements are met',
                'severity': 'MEDIUM',
                'auto_fix': False
            },
            'resolution_compatibility': {
                'description': 'Check if data resolutions are compatible for analysis',
                'severity': 'HIGH',
                'auto_fix': True
            },
            'parameter_validation': {
                'description': 'Validate tool parameters are within acceptable ranges',
                'severity': 'HIGH',
                'auto_fix': True
            },
            'temporal_consistency': {
                'description': 'Ensure temporal data alignment',
                'severity': 'MEDIUM',
                'auto_fix': False
            }
        }
    
    async def validate_workflow(self, workflow: Dict[str, Any]) -> ValidationResult:
        """Comprehensive workflow validation"""
        self.status = AgentStatus.VALIDATING
        self.performance_metrics['total_validations'] += 1
        
        issues = []
        suggestions = []
        auto_fixes = []
        
        try:
            # Validate each step
            for step in workflow['steps']:
                step_validation = await self._validate_step(step)
                issues.extend(step_validation.issues)
                suggestions.extend(step_validation.suggestions)
                
                if step_validation.auto_fix_available:
                    auto_fixes.append(step.id)
            
            # Global workflow validation
            global_validation = await self._validate_global_consistency(workflow)
            issues.extend(global_validation.issues)
            suggestions.extend(global_validation.suggestions)
            
            # Determine overall validity
            critical_issues = [issue for issue in issues if 'CRITICAL' in issue or 'HIGH' in issue]
            is_valid = len(critical_issues) == 0
            
            confidence = max(0.0, 1.0 - (len(issues) * 0.1))
            
            if not is_valid:
                self.performance_metrics['errors_detected'] += 1
            
            self.status = AgentStatus.COMPLETED
            
            return ValidationResult(
                is_valid=is_valid,
                confidence=confidence,
                issues=issues,
                suggestions=suggestions,
                auto_fix_available=len(auto_fixes) > 0
            )
            
        except Exception as e:
            self.status = AgentStatus.ERROR
            logger.error(f"Validation failed: {e}")
            return ValidationResult(
                is_valid=False,
                confidence=0.0,
                issues=[f"Validation error: {e}"],
                suggestions=["Review workflow configuration"],
                auto_fix_available=False
            )
    
    async def _validate_step(self, step: WorkflowStep) -> ValidationResult:
        """Validate individual workflow step"""
        issues = []
        suggestions = []
        
        # Parameter validation
        if not step.parameters:
            issues.append(f"Step {step.id}: Missing required parameters")
        
        # CRS validation
        crs = step.parameters.get('crs', '')
        if crs and not self._validate_crs(crs):
            issues.append(f"Step {step.id}: Invalid CRS format: {crs}")
            suggestions.append("Use standard EPSG codes (e.g., EPSG:4326)")
        
        # Tool-specific validation
        tool_validation = await self._validate_tool_parameters(step.tool, step.parameters)
        issues.extend(tool_validation.issues)
        suggestions.extend(tool_validation.suggestions)
        
        return ValidationResult(
            is_valid=len(issues) == 0,
            confidence=1.0 - (len(issues) * 0.2),
            issues=issues,
            suggestions=suggestions,
            auto_fix_available=any('CRS' in issue for issue in issues)
        )
    
    async def _validate_global_consistency(self, workflow: Dict[str, Any]) -> ValidationResult:
        """Validate global workflow consistency"""
        issues = []
        suggestions = []
        
        # Check for CRS consistency across steps
        crs_values = [step.parameters.get('crs') for step in workflow['steps'] if step.parameters.get('crs')]
        unique_crs = set(crs_values)
        
        if len(unique_crs) > 1:
            issues.append(f"CRS mismatch detected: {list(unique_crs)}")
            suggestions.append("Standardize CRS across all workflow steps")
        
        # Check resource requirements
        required_resources = workflow.get('required_resources', {})
        if required_resources.get('memory_gb', 0) > 32:
            issues.append("High memory requirement may cause performance issues")
            suggestions.append("Consider data chunking or resolution reduction")
        
        return ValidationResult(
            is_valid=len(issues) == 0,
            confidence=1.0 - (len(issues) * 0.15),
            issues=issues,
            suggestions=suggestions,
            auto_fix_available=False
        )
    
    async def _validate_tool_parameters(self, tool: str, parameters: Dict[str, Any]) -> ValidationResult:
        """Validate tool-specific parameters"""
        issues = []
        suggestions = []
        
        if 'whitebox' in tool:
            if 'threshold' in parameters and parameters['threshold'] < 0:
                issues.append("Threshold value must be positive")
        
        elif 'buffer' in tool:
            if 'distance' in parameters and parameters['distance'] <= 0:
                issues.append("Buffer distance must be positive")
        
        elif 'slope' in tool:
            if 'units' in parameters and parameters['units'] not in ['degrees', 'percent']:
                issues.append("Slope units must be 'degrees' or 'percent'")
        
        return ValidationResult(
            is_valid=len(issues) == 0,
            confidence=1.0,
            issues=issues,
            suggestions=suggestions,
            auto_fix_available=False
        )
    
    def _validate_crs(self, crs: str) -> bool:
        """Validate CRS format"""
        if crs.startswith('EPSG:'):
            try:
                epsg_code = int(crs.split(':')[1])
                return 1000 <= epsg_code <= 32767  # Valid EPSG range
            except (ValueError, IndexError):
                return False
        return False
    
    def apply_auto_fixes(self, workflow: Dict[str, Any]) -> Dict[str, Any]:
        """Apply automatic fixes to workflow"""
        fixed_workflow = workflow.copy()
        
        # Standardize CRS to WGS84 for geographic data
        for step in fixed_workflow['steps']:
            if step.parameters.get('crs') and not self._validate_crs(step.parameters['crs']):
                step.parameters['crs'] = 'EPSG:4326'
        
        # Add missing required parameters
        for step in fixed_workflow['steps']:
            if not step.parameters.get('output_format'):
                step.parameters['output_format'] = 'GeoTIFF'
        
        return fixed_workflow

    def check_step(self, step: Dict) -> bool:
        """Validate a workflow step with Groq-enhanced intelligence"""
        self.performance_metrics['total_validations'] += 1
        
        # Basic validation checks
        basic_validation = self._basic_step_validation(step)
        
        # Enhanced validation with Groq if available
        if self.groq_client and not basic_validation:
            groq_validation = self._groq_enhanced_validation(step)
            if groq_validation.get('can_fix', False):
                return True  # Auto-fix available
        
        # Simulate occasional validation failures for demo
        validation_passed = np.random.random() > 0.15
        
        if not validation_passed:
            self.performance_metrics['errors_detected'] += 1
            self._current_feedback = self._generate_feedback(step)
        
        return validation_passed

    def _basic_step_validation(self, step: Dict) -> bool:
        """Perform basic validation checks"""
        required_fields = ['id', 'step_name', 'tool', 'parameters']
        
        for field in required_fields:
            if field not in step:
                return False
        
        # Check if tool is recognized
        tool = step.get('tool', '')
        if not any(known_tool in tool for known_tool in ['qgis', 'gdal', 'grass', 'whitebox']):
            return False
        
        return True

    def _groq_enhanced_validation(self, step: Dict) -> Dict:
        """Use Groq for intelligent step validation"""
        if not self.groq_client:
            return {}
        
        try:
            system_message = """You are an expert GIS workflow validator. Analyze the given workflow step and identify potential issues:
1. Parameter compatibility
2. Data type mismatches
3. Coordinate system issues
4. Missing dependencies
5. Performance concerns

Respond with validation results in JSON format including:
- issues_found: list of problems
- severity: HIGH/MEDIUM/LOW
- can_fix: boolean indicating if auto-fix is possible
- suggestions: recommended fixes"""

            step_text = f"""
Step Details:
- Name: {step.get('step_name', 'Unknown')}
- Tool: {step.get('tool', 'Unknown')}
- Parameters: {json.dumps(step.get('parameters', {}), indent=2)}
- Description: {step.get('description', '')}
"""

            response = self.groq_client.chat.completions.create(
                model="llama3-8b-8192",
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": step_text}
                ],
                temperature=0.3,
                max_tokens=512
            )
            
            validation_text = response.choices[0].message.content
            
            # Try to parse JSON response
            try:
                import re
                json_match = re.search(r'\{.*\}', validation_text, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
            except:
                pass
            
            return {"validation_text": validation_text}
            
        except Exception as e:
            logger.error(f"Groq validation failed: {e}")
            return {}

    @property
    def feedback(self) -> str:
        """Generate feedback for failed validation"""
        return getattr(self, '_current_feedback', "Validation check failed")

    def _generate_feedback(self, step: Dict) -> str:
        """Generate context-specific feedback"""
        feedbacks = [
            f"CRS mismatch detected in {step.get('tool', 'tool')} parameters",
            f"Missing required parameter for {step.get('step_name', 'step')}: buffer_distance",
            f"Data source temporarily unavailable for {step.get('step_name', 'step')}",
            f"Invalid coordinate range specified in {step.get('tool', 'tool')}",
            f"Incompatible data types for {step.get('step_name', 'analysis')}",
            f"Memory requirements exceed available resources for {step.get('tool', 'tool')}"
        ]
        return np.random.choice(feedbacks)

# Factory function for agent initialization
def create_agent_ensemble() -> Tuple[AdvancedPlannerAgent, AdvancedExecutorAgent, AdvancedValidatorAgent]:
    """Create and return configured agent ensemble"""
    planner = AdvancedPlannerAgent(llm_model="Mistral-7B")
    executor = AdvancedExecutorAgent()
    validator = AdvancedValidatorAgent()
    
    logger.info("Agent ensemble initialized successfully")
    return planner, executor, validator
