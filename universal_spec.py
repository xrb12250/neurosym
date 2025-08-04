"""Universal Problem Specification System for Neuro-Symbolic AI Agent."""

from enum import Enum
from dataclasses import dataclass
from typing import Dict, List, Any, Optional, Union
import yaml
import json

class ProblemType(Enum):
    """Supported problem types."""
    MATHEMATICAL = "mathematical"
    ALGORITHMIC = "algorithmic"
    LOGICAL = "logical"
    OPTIMIZATION = "optimization"
    CONSTRAINT_SATISFACTION = "constraint_satisfaction"
    SEARCH = "search"
    GAME_THEORY = "game_theory"
    SCHEDULING = "scheduling"
    GRAPH = "graph"
    CRYPTOGRAPHIC = "cryptographic"

class SolutionType(Enum):
    """Expected solution formats."""
    PYTHON_FUNCTION = "python_function"
    PYTHON_CLASS = "python_class"
    ALGORITHM_STEPS = "algorithm_steps"
    MATHEMATICAL_PROOF = "mathematical_proof"
    CONFIGURATION = "configuration"
    STRATEGY = "strategy"
    ANALYSIS = "analysis"

class VerificationMethod(Enum):
    """Methods for verifying solutions."""
    UNIT_TESTS = "unit_tests"
    PROPERTY_TESTING = "property_testing"
    SMT_SOLVER = "smt_solver"
    CONSTRAINT_CHECK = "constraint_check"
    SIMULATION = "simulation"
    FORMAL_PROOF = "formal_proof"
    BENCHMARK = "benchmark"

@dataclass
class Constraint:
    """A single constraint specification."""
    name: str
    description: str
    type: str  # "invariant", "precondition", "postcondition", "property"
    formal_spec: Optional[str] = None  # Z3 or other formal specification
    test_cases: Optional[List[Dict]] = None
    priority: str = "high"  # "high", "medium", "low"

@dataclass
class TestCase:
    """A test case for solution verification."""
    name: str
    inputs: Dict[str, Any]
    expected_output: Any
    description: Optional[str] = None
    timeout: Optional[float] = None

@dataclass
class UniversalProblemSpec:
    """Universal problem specification format."""
    
    # Basic identification
    title: str
    problem_type: ProblemType
    solution_type: SolutionType
    description: str
    
    # Problem details
    requirements: List[str]
    constraints: List[Constraint]
    test_cases: List[TestCase]
    
    # Verification
    verification_methods: List[VerificationMethod]
    success_criteria: List[str]
    
    # Optional metadata
    difficulty: str = "medium"  # "easy", "medium", "hard", "expert"
    domain: Optional[str] = None
    tags: List[str] = None
    time_limit: Optional[float] = None
    space_limit: Optional[str] = None
    
    # Examples and hints
    examples: List[Dict] = None
    hints: List[str] = None
    related_problems: List[str] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []
        if self.examples is None:
            self.examples = []
        if self.hints is None:
            self.hints = []
        if self.related_problems is None:
            self.related_problems = []

    @classmethod
    def from_yaml(cls, yaml_content: str) -> 'UniversalProblemSpec':
        """Create spec from YAML content."""
        data = yaml.safe_load(yaml_content)
        return cls.from_dict(data)
    
    @classmethod
    def from_json(cls, json_content: str) -> 'UniversalProblemSpec':
        """Create spec from JSON content."""
        data = json.loads(json_content)
        return cls.from_dict(data)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'UniversalProblemSpec':
        """Create spec from dictionary."""
        # Convert enums
        data['problem_type'] = ProblemType(data['problem_type'])
        data['solution_type'] = SolutionType(data['solution_type'])
        data['verification_methods'] = [VerificationMethod(vm) for vm in data['verification_methods']]
        
        # Convert constraints
        constraints = []
        for c in data.get('constraints', []):
            constraints.append(Constraint(**c))
        data['constraints'] = constraints
        
        # Convert test cases
        test_cases = []
        for tc in data.get('test_cases', []):
            test_cases.append(TestCase(**tc))
        data['test_cases'] = test_cases
        
        return cls(**data)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        result = {}
        for key, value in self.__dict__.items():
            if isinstance(value, Enum):
                result[key] = value.value
            elif isinstance(value, list) and value and isinstance(value[0], Enum):
                result[key] = [v.value for v in value]
            elif isinstance(value, list) and value and hasattr(value[0], '__dict__'):
                result[key] = [v.__dict__ for v in value]
            else:
                result[key] = value
        return result
    
    def to_yaml(self) -> str:
        """Convert to YAML string."""
        return yaml.dump(self.to_dict(), default_flow_style=False, sort_keys=False)
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=2)

# Utility functions for creating common problem types

def create_mathematical_problem(title: str, description: str, function_name: str, 
                               constraints: List[Constraint], test_cases: List[TestCase]) -> UniversalProblemSpec:
    """Create a mathematical problem specification."""
    return UniversalProblemSpec(
        title=title,
        problem_type=ProblemType.MATHEMATICAL,
        solution_type=SolutionType.PYTHON_FUNCTION,
        description=description,
        requirements=[f"Implement function {function_name}"],
        constraints=constraints,
        test_cases=test_cases,
        verification_methods=[VerificationMethod.UNIT_TESTS, VerificationMethod.SMT_SOLVER],
        success_criteria=["All test cases pass", "Constraints satisfied"]
    )

def create_algorithmic_problem(title: str, description: str, complexity_req: str,
                             constraints: List[Constraint], test_cases: List[TestCase]) -> UniversalProblemSpec:
    """Create an algorithmic problem specification."""
    return UniversalProblemSpec(
        title=title,
        problem_type=ProblemType.ALGORITHMIC,
        solution_type=SolutionType.PYTHON_FUNCTION,
        description=description,
        requirements=["Implement efficient algorithm", complexity_req],
        constraints=constraints,
        test_cases=test_cases,
        verification_methods=[VerificationMethod.UNIT_TESTS, VerificationMethod.BENCHMARK],
        success_criteria=["All test cases pass", "Meets complexity requirements"]
    )

def create_optimization_problem(title: str, description: str, objective: str,
                              constraints: List[Constraint], test_cases: List[TestCase]) -> UniversalProblemSpec:
    """Create an optimization problem specification."""
    return UniversalProblemSpec(
        title=title,
        problem_type=ProblemType.OPTIMIZATION,
        solution_type=SolutionType.PYTHON_FUNCTION,
        description=description,
        requirements=[f"Optimize: {objective}"],
        constraints=constraints,
        test_cases=test_cases,
        verification_methods=[VerificationMethod.UNIT_TESTS, VerificationMethod.CONSTRAINT_CHECK],
        success_criteria=["Optimal or near-optimal solution", "Constraints satisfied"]
    )