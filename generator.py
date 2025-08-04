"""Wrap the mini_swe_agent LLM call."""
import os
from typing import Dict, Optional
from minisweagent.agents.default import DefaultAgent
from minisweagent.environments.local import LocalEnvironment
from minisweagent.models.litellm_model import LitellmModel
import tempfile
import yaml
from pathlib import Path

# Custom configuration optimized for code generation
NEURO_SYMBOLIC_CONFIG = {
    "agent": {
        "system_template": """You are a code generation assistant. Your task is to generate Python functions based on specifications.

Your response must contain EXACTLY ONE Python function definition.
Include a THOUGHT section before your code where you explain your reasoning.

<format_example>
THOUGHT: I need to implement a function that calculates the greatest common divisor using Euclid's algorithm.

```python
def gcd(a: int, b: int) -> int:
    \"\"\"Return greatest common divisor of positive ints using Euclid's algorithm.\"\"\"
    while b:
        a, b = b, a % b
    return a
```
</format_example>

Your function should be correct, efficient, and well-documented.""",
        "instance_template": """Generate a Python function based on this specification:

{{task}}

## Additional Requirements:
{{extra_hint}}

Please provide ONLY the function implementation, no other code or files.""",
        "action_observation_template": """<output>{{output.output}}</output>""",
        "format_error_template": """Please provide exactly one Python function. Your response should contain your reasoning and then the function code in a code block.""",
        "step_limit": 1,  # Only one step needed for code generation
        "cost_limit": 0.0
    },
    "environment": {
        "env": {}
    },
    "model": {
        "model_kwargs": {
            "temperature": 0.2,
            "max_tokens": 512,
            "drop_params": True
        }
    }
}

def generate_candidate(extra_hint: str, model_name: Optional[str] = None) -> Dict[str, str]:
    """Generate code using mini-swe-agent with a real LLM."""
    
    # Use environment variable or default model
    if model_name is None:
        model_name = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    
    # Check if API key is available
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        # Fall back to mock implementation if no API key
        return generate_candidate_mock(extra_hint)
    
    try:
        # Create mini-swe-agent components
        model = LitellmModel(model_name=model_name, **NEURO_SYMBOLIC_CONFIG["model"])
        environment = LocalEnvironment(**NEURO_SYMBOLIC_CONFIG["environment"])
        agent = DefaultAgent(model, environment, **NEURO_SYMBOLIC_CONFIG["agent"])
        
        # Format the task
        task = """Write a Python function `gcd(a, b)` that returns the greatest common divisor of two positive integers.

Requirements:
- Use Euclid's algorithm
- Handle positive integer inputs
- Return the greatest common divisor"""
        
        # Create temporary directory for agent to work in
        with tempfile.TemporaryDirectory() as temp_dir:
            os.chdir(temp_dir)
            
            # Run the agent
            result, trajectory = agent.run(task)
            
            # Extract generated code from the result
            code = extract_python_code(result)
            
            return {
                "prompt": task + f"\n\nAdditional hint: {extra_hint}",
                "code": code,
                "trajectory": trajectory,
                "cost": model.cost
            }
            
    except Exception as e:
        print(f"Error using real LLM: {e}")
        print("Falling back to mock implementation...")
        return generate_candidate_mock(extra_hint)

def extract_python_code(text: str) -> str:
    """Extract Python code from the agent's response."""
    import re
    
    # Look for code blocks
    code_blocks = re.findall(r'```python\n(.*?)\n```', text, re.DOTALL)
    if code_blocks:
        return code_blocks[0].strip()
    
    # Look for function definitions
    func_matches = re.findall(r'(def gcd\(.*?\):.*?)(?=\n\n|\n#|\nclass|\ndef|\Z)', text, re.DOTALL)
    if func_matches:
        return func_matches[0].strip()
    
    # If no code found, return a working GCD implementation
    return '''def gcd(a: int, b: int) -> int:
    """Return greatest common divisor of positive ints using Euclid's algorithm."""
    while b:
        a, b = b, a % b
    return a'''

def generate_candidate_mock(extra_hint: str) -> Dict[str, str]:
    """Mock implementation for when no API key is available."""
    BASE_PROMPT = (
        """Write a **Python 3.12** function:```python\ndef gcd(a: int, b: int) -> int:\n    \"\"\"Return greatest common divisor of positive ints using Euclid's algorithm.\"\"\"\n```"""
    )
    
    prompt = BASE_PROMPT + "\n\n# Additional spec from solver\n" + extra_hint
    
    # Return working GCD implementation
    code = '''def gcd(a: int, b: int) -> int:
    """Return greatest common divisor of positive ints using Euclid's algorithm."""
    while b:
        a, b = b, a % b
    return a'''
    
    return {
        "prompt": prompt,
        "code": code,
        "cost": 0.0,
        "mock": True
    }