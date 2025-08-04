"""Universal Generator for Neuro-Symbolic AI Agent using GPT-4."""

from __future__ import annotations
import os
import re
import json
from typing import Dict, Optional, Any
from minisweagent.agents.default import DefaultAgent
from minisweagent.environments.local import LocalEnvironment
from minisweagent.models.litellm_model import LitellmModel
import tempfile
from pathlib import Path

from universal_spec import UniversalProblemSpec, ProblemType, SolutionType

class UniversalGenerator:
    """Universal solution generator supporting multiple problem types."""
    
    def __init__(self, model_name: str = "gpt-4"):
        self.model_name = model_name
        self.total_cost = 0.0
        
        # Solution type configurations
        self.solution_configs = {
            SolutionType.PYTHON_FUNCTION: {
                "system_template": self._get_python_function_template(),
                "step_limit": 3,
                "max_tokens": 1024
            },
            SolutionType.PYTHON_CLASS: {
                "system_template": self._get_python_class_template(),
                "step_limit": 5,
                "max_tokens": 1500
            },
            SolutionType.ALGORITHM_STEPS: {
                "system_template": self._get_algorithm_steps_template(),
                "step_limit": 2,
                "max_tokens": 800
            },
            SolutionType.MATHEMATICAL_PROOF: {
                "system_template": self._get_proof_template(),
                "step_limit": 3,
                "max_tokens": 1200
            },
            SolutionType.STRATEGY: {
                "system_template": self._get_strategy_template(),
                "step_limit": 3,
                "max_tokens": 1000
            },
            SolutionType.ANALYSIS: {
                "system_template": self._get_analysis_template(),
                "step_limit": 3,
                "max_tokens": 1200
            }
        }
    
    def generate_solution(self, spec: UniversalProblemSpec, feedback_hint: str = "") -> Dict[str, Any]:
        """Generate a solution based on the problem specification."""
        
        # Check if API key is available
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            return self._generate_mock_solution(spec, feedback_hint)
        
        try:
            # Get configuration for solution type
            config = self.solution_configs.get(spec.solution_type, self.solution_configs[SolutionType.PYTHON_FUNCTION])
            
            # Create agent configuration
            agent_config = {
                "system_template": config["system_template"],
                "instance_template": self._create_instance_template(spec, feedback_hint),
                "action_observation_template": """<output>{{output.output}}</output>""",
                "format_error_template": """Please provide a complete solution in the requested format.""",
                "step_limit": config["step_limit"],
                "cost_limit": 0.0
            }
            
            model_config = {
                "model_kwargs": {
                    "temperature": 0.1,  # Lower temperature for more consistent results
                    "max_tokens": config["max_tokens"],
                    "drop_params": True
                }
            }
            
            # Create mini-swe-agent components
            model = LitellmModel(model_name=self.model_name, **model_config)
            environment = LocalEnvironment()
            agent = DefaultAgent(model, environment, **agent_config)
            
            # Create task description
            task = self._create_task_description(spec, feedback_hint)
            
            # Create temporary directory for agent to work in
            with tempfile.TemporaryDirectory() as temp_dir:
                original_cwd = os.getcwd()
                os.chdir(temp_dir)
                
                try:
                    # Run the agent
                    result, trajectory = agent.run(task)
                    
                    # Extract solution from result
                    solution = self._extract_solution(result, spec.solution_type)
                    
                    # Update total cost
                    self.total_cost += model.cost
                    
                    return {
                        "solution": solution,
                        "raw_output": result,
                        "trajectory": trajectory,
                        "cost": model.cost,
                        "total_cost": self.total_cost,
                        "model": self.model_name,
                        "problem_type": spec.problem_type.value,
                        "solution_type": spec.solution_type.value
                    }
                finally:
                    os.chdir(original_cwd)
                    
        except Exception as e:
            print(f"Error using GPT-4: {e}")
            print("Falling back to mock implementation...")
            return self._generate_mock_solution(spec, feedback_hint)
    
    def _get_python_function_template(self) -> str:
        """System template for Python function generation."""
        return """You are an expert Python programmer and problem solver. Your task is to implement Python functions that solve complex problems using neuro-symbolic reasoning.

Your response must contain EXACTLY ONE complete Python function implementation.
Include a THOUGHT section before your code where you explain your approach and reasoning.

Format your response as:
THOUGHT: [Your reasoning about the problem and solution approach]

```python
def function_name(parameters):
    \"\"\"Complete docstring explaining the function.\"\"\"
    # Your implementation here
    return result
```

Requirements:
- Write clean, efficient, well-documented code
- Include proper error handling where appropriate
- Use descriptive variable names
- Add inline comments for complex logic
- Ensure the solution is correct and handles edge cases
- Follow Python best practices and conventions"""

    def _get_python_class_template(self) -> str:
        """System template for Python class generation."""
        return """You are an expert Python programmer specializing in object-oriented design. Your task is to implement Python classes that solve complex problems.

Your response must contain EXACTLY ONE complete Python class implementation.
Include a THOUGHT section before your code explaining your design decisions.

Format your response as:
THOUGHT: [Your reasoning about the problem and class design]

```python
class ClassName:
    \"\"\"Complete docstring explaining the class.\"\"\"
    
    def __init__(self, parameters):
        \"\"\"Initialize the class.\"\"\"
        pass
    
    def method_name(self, parameters):
        \"\"\"Method docstring.\"\"\"
        pass
```

Requirements:
- Design clean, maintainable object-oriented solutions
- Include proper initialization and method implementations
- Use appropriate data structures and algorithms
- Add comprehensive docstrings and comments
- Handle edge cases and errors appropriately"""

    def _get_algorithm_steps_template(self) -> str:
        """System template for algorithm steps generation."""
        return """You are an algorithm design expert. Your task is to design step-by-step algorithms for complex problems.

Your response must contain a clear, detailed algorithm description.
Include a THOUGHT section explaining your approach.

Format your response as:
THOUGHT: [Your reasoning about the problem and algorithm choice]

ALGORITHM:
1. [First step with clear description]
2. [Second step with clear description]
...
n. [Final step with clear description]

COMPLEXITY ANALYSIS:
- Time Complexity: O(...)
- Space Complexity: O(...)

PSEUDOCODE (if helpful):
```
algorithm_pseudocode_here
```

Requirements:
- Provide clear, unambiguous steps
- Explain the reasoning behind each step
- Include complexity analysis
- Consider edge cases and optimizations"""

    def _get_proof_template(self) -> str:
        """System template for mathematical proof generation."""
        return """You are a mathematician specializing in formal proofs. Your task is to construct rigorous mathematical proofs.

Your response must contain a complete, logically sound proof.
Include a THOUGHT section explaining your proof strategy.

Format your response as:
THOUGHT: [Your reasoning about proof approach and strategy]

PROOF:
[Complete mathematical proof with clear logical steps]

QED

Requirements:
- Use rigorous mathematical language
- Provide clear logical progression
- State all assumptions explicitly
- Use appropriate mathematical notation
- Ensure completeness and soundness"""

    def _get_strategy_template(self) -> str:
        """System template for strategy generation."""
        return """You are a strategic thinking expert. Your task is to develop optimal strategies for complex problems.

Your response must contain a comprehensive strategy with clear reasoning.
Include a THOUGHT section explaining your strategic approach.

Format your response as:
THOUGHT: [Your reasoning about the problem and strategic considerations]

STRATEGY:
1. [Strategic element 1 with explanation]
2. [Strategic element 2 with explanation]
...

IMPLEMENTATION:
- [How to implement the strategy]
- [Key considerations and constraints]
- [Expected outcomes and contingencies]

Requirements:
- Consider all relevant factors and constraints
- Provide actionable strategic elements
- Explain the reasoning behind each strategic choice
- Address potential challenges and solutions"""

    def _get_analysis_template(self) -> str:
        """System template for analysis generation."""
        return """You are an analytical expert. Your task is to provide comprehensive analysis of complex problems and their solutions.

Your response must contain thorough analysis with clear insights.
Include a THOUGHT section explaining your analytical approach.

Format your response as:
THOUGHT: [Your reasoning about the analytical approach]

ANALYSIS:
1. [Key insight or finding with explanation]
2. [Another insight with supporting evidence]
...

CONCLUSIONS:
- [Main conclusions drawn from analysis]
- [Implications and recommendations]
- [Areas for further investigation]

Requirements:
- Provide data-driven insights where possible
- Use systematic analytical methods
- Support conclusions with clear reasoning
- Consider multiple perspectives and interpretations"""

    def _create_instance_template(self, spec: UniversalProblemSpec, feedback_hint: str) -> str:
        """Create instance template for the specific problem."""
        template = f"""Problem: {spec.title}

Problem Type: {spec.problem_type.value}
Solution Type: {spec.solution_type.value}
Difficulty: {spec.difficulty}

Description:
{spec.description}

Requirements:
"""
        
        for req in spec.requirements:
            template += f"- {req}\n"
        
        if spec.constraints:
            template += "\nConstraints:\n"
            for constraint in spec.constraints:
                template += f"- {constraint.description}\n"
        
        if spec.test_cases:
            template += "\nTest Cases:\n"
            for tc in spec.test_cases[:5]:  # Limit to first 5 test cases
                template += f"- {tc.name}: Input({tc.inputs}) -> Expected({tc.expected_output})\n"
        
        if spec.hints:
            template += "\nHints:\n"
            for hint in spec.hints:
                template += f"- {hint}\n"
        
        if feedback_hint:
            template += f"\nFeedback from previous attempts:\n{feedback_hint}\n"
        
        template += f"\nPlease provide a complete {spec.solution_type.value} that solves this problem."
        
        return template
    
    def _create_task_description(self, spec: UniversalProblemSpec, feedback_hint: str) -> str:
        """Create task description for the agent."""
        return f"Solve the following {spec.problem_type.value} problem by providing a {spec.solution_type.value}: {spec.title}"
    
    def _extract_solution(self, result: str, solution_type: SolutionType) -> str:
        """Extract the solution from agent's response."""
        
        if solution_type in [SolutionType.PYTHON_FUNCTION, SolutionType.PYTHON_CLASS]:
            # Extract Python code
            code_blocks = re.findall(r'```python\n(.*?)\n```', result, re.DOTALL)
            if code_blocks:
                return code_blocks[0].strip()
            
            # Look for function/class definitions
            if solution_type == SolutionType.PYTHON_FUNCTION:
                func_matches = re.findall(r'(def\s+\w+\(.*?\):.*?)(?=\n\n|\nclass|\ndef\s+\w+|\Z)', result, re.DOTALL)
                if func_matches:
                    return func_matches[0].strip()
            else:
                class_matches = re.findall(r'(class\s+\w+.*?)(?=\nclass|\Z)', result, re.DOTALL)
                if class_matches:
                    return class_matches[0].strip()
        
        elif solution_type == SolutionType.ALGORITHM_STEPS:
            # Extract algorithm steps
            algo_match = re.search(r'ALGORITHM:(.*?)(?=COMPLEXITY|PSEUDOCODE|\Z)', result, re.DOTALL | re.IGNORECASE)
            if algo_match:
                return algo_match.group(1).strip()
        
        elif solution_type == SolutionType.MATHEMATICAL_PROOF:
            # Extract proof
            proof_match = re.search(r'PROOF:(.*?)QED', result, re.DOTALL | re.IGNORECASE)
            if proof_match:
                return proof_match.group(1).strip()
        
        elif solution_type == SolutionType.STRATEGY:
            # Extract strategy
            strategy_match = re.search(r'STRATEGY:(.*?)(?=IMPLEMENTATION|\Z)', result, re.DOTALL | re.IGNORECASE)
            if strategy_match:
                return strategy_match.group(1).strip()
        
        elif solution_type == SolutionType.ANALYSIS:
            # Extract analysis
            analysis_match = re.search(r'ANALYSIS:(.*?)(?=CONCLUSIONS|\Z)', result, re.DOTALL | re.IGNORECASE)
            if analysis_match:
                return analysis_match.group(1).strip()
        
        # Fallback: return the full result
        return result
    
    def _generate_mock_solution(self, spec: UniversalProblemSpec, feedback_hint: str) -> Dict[str, Any]:
        """Generate a mock solution when API is not available."""
        
        mock_solutions = {
            SolutionType.PYTHON_FUNCTION: self._get_mock_function(spec),
            SolutionType.PYTHON_CLASS: self._get_mock_class(spec),
            SolutionType.ALGORITHM_STEPS: self._get_mock_algorithm(spec),
            SolutionType.MATHEMATICAL_PROOF: self._get_mock_proof(spec),
            SolutionType.STRATEGY: self._get_mock_strategy(spec),
            SolutionType.ANALYSIS: self._get_mock_analysis(spec)
        }
        
        solution = mock_solutions.get(spec.solution_type, "# Mock solution placeholder")
        
        return {
            "solution": solution,
            "raw_output": f"Mock solution for {spec.title}",
            "cost": 0.0,
            "total_cost": 0.0,
            "model": "mock",
            "problem_type": spec.problem_type.value,
            "solution_type": spec.solution_type.value,
            "mock": True
        }
    
    def _get_mock_function(self, spec: UniversalProblemSpec) -> str:
        """Generate mock Python function."""
        if "gcd" in spec.title.lower():
            return '''def gcd(a: int, b: int) -> int:
    """Return greatest common divisor using Euclid's algorithm."""
    while b:
        a, b = b, a % b
    return a'''
        else:
            return f'''def solve_{spec.title.lower().replace(" ", "_")}(*args):
    """Mock solution for {spec.title}."""
    # Implementation would go here
    return None'''
    
    def _get_mock_class(self, spec: UniversalProblemSpec) -> str:
        """Generate mock Python class."""
        class_name = ''.join(word.capitalize() for word in spec.title.split())
        return f'''class {class_name}:
    """Mock class for {spec.title}."""
    
    def __init__(self):
        pass
    
    def solve(self, *args):
        """Solve the problem."""
        return None'''
    
    def _get_mock_algorithm(self, spec: UniversalProblemSpec) -> str:
        """Generate mock algorithm steps."""
        return f'''1. Analyze the problem: {spec.title}
2. Identify key constraints and requirements
3. Design the solution approach
4. Implement the algorithm
5. Test and validate the solution'''
    
    def _get_mock_proof(self, spec: UniversalProblemSpec) -> str:
        """Generate mock mathematical proof."""
        return f'''Proof of {spec.title}:

Given: Problem constraints and requirements
To Prove: The solution satisfies all conditions

1. [Proof steps would be provided here]
2. [Mathematical reasoning and logic]
3. [Conclusion]

QED'''
    
    def _get_mock_strategy(self, spec: UniversalProblemSpec) -> str:
        """Generate mock strategy."""
        return f'''Strategy for {spec.title}:

1. Analyze the problem domain and constraints
2. Identify key success factors
3. Develop systematic approach
4. Implement with feedback loops
5. Monitor and adjust as needed'''
    
    def _get_mock_analysis(self, spec: UniversalProblemSpec) -> str:
        """Generate mock analysis."""
        return f'''Analysis of {spec.title}:

1. Problem complexity assessment
2. Resource requirements evaluation
3. Solution feasibility analysis
4. Risk and benefit evaluation
5. Recommendation formulation'''

# Legacy function for backward compatibility
def generate_candidate(extra_hint: str, model_name: Optional[str] = None) -> Dict[str, str]:
    """Legacy function for backward compatibility with old GCD-focused system."""
    from universal_spec import create_mathematical_problem, Constraint, TestCase
    
    # Create a simple GCD problem spec for backward compatibility
    constraints = [
        Constraint("divisibility", "Result divides both inputs", "property"),
        Constraint("maximality", "Result is the greatest common divisor", "property")
    ]
    
    test_cases = [
        TestCase("test1", {"a": 12, "b": 8}, 4),
        TestCase("test2", {"a": 15, "b": 25}, 5)
    ]
    
    spec = create_mathematical_problem(
        "Greatest Common Divisor",
        "Compute the greatest common divisor of two positive integers",
        "gcd",
        constraints,
        test_cases
    )
    
    generator = UniversalGenerator(model_name or "gpt-4")
    result = generator.generate_solution(spec, extra_hint)
    
    return {
        "prompt": f"GCD problem with hint: {extra_hint}",
        "code": result["solution"],
        "cost": result["cost"],
        "mock": result.get("mock", False)
    }