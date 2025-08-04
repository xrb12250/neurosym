"""Universal Parser for Neuro-Symbolic AI Agent."""

from __future__ import annotations
import re
import yaml
import json
from pathlib import Path
from typing import Tuple, List, Dict, Any, Optional
from z3 import *

from universal_spec import (
    UniversalProblemSpec, ProblemType, SolutionType, VerificationMethod,
    Constraint, TestCase, create_mathematical_problem, create_algorithmic_problem,
    create_optimization_problem
)

class UniversalParser:
    """Universal parser for different problem types and formats."""
    
    def __init__(self):
        self.constraint_generators = {
            ProblemType.MATHEMATICAL: self._generate_mathematical_constraints,
            ProblemType.ALGORITHMIC: self._generate_algorithmic_constraints,
            ProblemType.LOGICAL: self._generate_logical_constraints,
            ProblemType.OPTIMIZATION: self._generate_optimization_constraints,
            ProblemType.CONSTRAINT_SATISFACTION: self._generate_csp_constraints,
            ProblemType.SEARCH: self._generate_search_constraints,
            ProblemType.GAME_THEORY: self._generate_game_theory_constraints,
            ProblemType.SCHEDULING: self._generate_scheduling_constraints,
            ProblemType.GRAPH: self._generate_graph_constraints,
            ProblemType.CRYPTOGRAPHIC: self._generate_crypto_constraints,
        }
    
    def parse_problem(self, content: str, file_path: Optional[str] = None) -> Tuple[UniversalProblemSpec, List[BoolRef], str]:
        """Parse a problem from various formats and return spec, Z3 constraints, and hint."""
        
        # Determine format and parse
        if file_path and (file_path.endswith('.yaml') or file_path.endswith('.yml')):
            spec = UniversalProblemSpec.from_yaml(content)
        elif file_path and file_path.endswith('.json'):
            spec = UniversalProblemSpec.from_json(content)
        else:
            # Try to detect natural language specification
            spec = self._parse_natural_language(content)
        
        # Generate Z3 constraints based on problem type
        z3_constraints = self._generate_z3_constraints(spec)
        
        # Generate hint for LLM
        hint = self._generate_llm_hint(spec)
        
        return spec, z3_constraints, hint
    
    def _parse_natural_language(self, text: str) -> UniversalProblemSpec:
        """Parse natural language problem description."""
        
        # Detect problem type from keywords
        problem_type = self._detect_problem_type(text)
        solution_type = self._detect_solution_type(text, problem_type)
        
        # Extract title and description
        lines = text.strip().split('\n')
        title = lines[0].strip('# ').strip()
        description = text
        
        # Extract requirements
        requirements = self._extract_requirements(text)
        
        # Create basic constraints and test cases
        constraints = self._extract_constraints_from_text(text, problem_type)
        test_cases = self._extract_test_cases_from_text(text)
        
        # Determine verification methods
        verification_methods = self._determine_verification_methods(problem_type, solution_type)
        
        return UniversalProblemSpec(
            title=title,
            problem_type=problem_type,
            solution_type=solution_type,
            description=description,
            requirements=requirements,
            constraints=constraints,
            test_cases=test_cases,
            verification_methods=verification_methods,
            success_criteria=["Solution meets all requirements", "All test cases pass"]
        )
    
    def _detect_problem_type(self, text: str) -> ProblemType:
        """Detect problem type from text content."""
        text_lower = text.lower()
        
        # Keywords for each problem type
        keywords = {
            ProblemType.MATHEMATICAL: ["function", "algorithm", "formula", "equation", "calculate", "compute", "gcd", "prime", "fibonacci"],
            ProblemType.ALGORITHMIC: ["sort", "search", "tree", "graph", "dynamic programming", "complexity", "efficient"],
            ProblemType.LOGICAL: ["boolean", "logic", "satisfiability", "proof", "theorem", "inference"],
            ProblemType.OPTIMIZATION: ["minimize", "maximize", "optimal", "best", "cost", "efficiency", "optimize"],
            ProblemType.CONSTRAINT_SATISFACTION: ["constraint", "satisfy", "assignment", "variables", "domains"],
            ProblemType.SEARCH: ["find", "locate", "path", "solution space", "breadth", "depth"],
            ProblemType.GAME_THEORY: ["game", "strategy", "player", "payoff", "nash", "equilibrium"],
            ProblemType.SCHEDULING: ["schedule", "task", "resource", "time", "deadline", "allocation"],
            ProblemType.GRAPH: ["node", "edge", "vertex", "connected", "path", "cycle", "spanning tree"],
            ProblemType.CRYPTOGRAPHIC: ["encrypt", "decrypt", "hash", "signature", "key", "cipher", "security"]
        }
        
        # Score each problem type
        scores = {}
        for ptype, kwords in keywords.items():
            scores[ptype] = sum(1 for kw in kwords if kw in text_lower)
        
        # Return highest scoring type, default to mathematical
        return max(scores, key=scores.get) if max(scores.values()) > 0 else ProblemType.MATHEMATICAL
    
    def _detect_solution_type(self, text: str, problem_type: ProblemType) -> SolutionType:
        """Detect expected solution type."""
        text_lower = text.lower()
        
        if "class" in text_lower or "object" in text_lower:
            return SolutionType.PYTHON_CLASS
        elif "function" in text_lower or "def " in text:
            return SolutionType.PYTHON_FUNCTION
        elif "algorithm" in text_lower or "steps" in text_lower:
            return SolutionType.ALGORITHM_STEPS
        elif "proof" in text_lower:
            return SolutionType.MATHEMATICAL_PROOF
        elif "strategy" in text_lower:
            return SolutionType.STRATEGY
        else:
            # Default based on problem type
            defaults = {
                ProblemType.MATHEMATICAL: SolutionType.PYTHON_FUNCTION,
                ProblemType.ALGORITHMIC: SolutionType.PYTHON_FUNCTION,
                ProblemType.LOGICAL: SolutionType.MATHEMATICAL_PROOF,
                ProblemType.OPTIMIZATION: SolutionType.PYTHON_FUNCTION,
                ProblemType.GAME_THEORY: SolutionType.STRATEGY,
            }
            return defaults.get(problem_type, SolutionType.PYTHON_FUNCTION)
    
    def _extract_requirements(self, text: str) -> List[str]:
        """Extract requirements from text."""
        requirements = []
        
        # Look for explicit requirements sections
        req_patterns = [
            r"(?:Requirements?|Specs?|Specifications?):\s*\n?((?:[-*]\s*.*\n?)*)",
            r"(?:Must|Should|Need to):\s*\n?((?:[-*]\s*.*\n?)*)"
        ]
        
        for pattern in req_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                items = re.findall(r"[-*]\s*(.*)", match)
                requirements.extend(items)
        
        # If no explicit requirements, extract from description
        if not requirements:
            requirements = ["Implement solution as described in the problem statement"]
        
        return requirements
    
    def _extract_constraints_from_text(self, text: str, problem_type: ProblemType) -> List[Constraint]:
        """Extract constraints from natural language text."""
        constraints = []
        
        # Common constraint patterns
        patterns = {
            "time_complexity": r"O\(([^)]+)\)",
            "space_complexity": r"space.*O\(([^)]+)\)",
            "range": r"(\d+)\s*<=?\s*\w+\s*<=?\s*(\d+)",
            "positive": r"positive\s+(?:integer|number)",
            "non_negative": r"non-negative|non negative",
        }
        
        for name, pattern in patterns.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                constraint = Constraint(
                    name=name,
                    description=f"Constraint extracted: {name}",
                    type="property"
                )
                constraints.append(constraint)
        
        return constraints
    
    def _extract_test_cases_from_text(self, text: str) -> List[TestCase]:
        """Extract test cases from text."""
        test_cases = []
        
        # Look for examples
        example_patterns = [
            r"(?:Example|Test case)(?:\s*\d+)?:\s*\n?(.*?)(?=\n\n|\n(?:Example|Test case)|$)",
            r"Input:\s*(.*?)\s*Output:\s*(.*?)(?=\n|$)",
            r"(\w+)\(([^)]+)\)\s*(?:should return|returns?|=|=>)\s*(.*?)(?=\n|$)"
        ]
        
        for i, pattern in enumerate(example_patterns):
            matches = re.findall(pattern, text, re.IGNORECASE | re.DOTALL)
            for j, match in enumerate(matches):
                if i == 2:  # Function call pattern
                    func_name, inputs, output = match
                    test_case = TestCase(
                        name=f"example_{j+1}",
                        inputs={"args": inputs.strip()},
                        expected_output=output.strip(),
                        description=f"Example from problem description"
                    )
                    test_cases.append(test_case)
        
        return test_cases
    
    def _determine_verification_methods(self, problem_type: ProblemType, solution_type: SolutionType) -> List[VerificationMethod]:
        """Determine appropriate verification methods."""
        methods = [VerificationMethod.UNIT_TESTS]  # Always include unit tests
        
        type_methods = {
            ProblemType.MATHEMATICAL: [VerificationMethod.SMT_SOLVER, VerificationMethod.PROPERTY_TESTING],
            ProblemType.ALGORITHMIC: [VerificationMethod.BENCHMARK, VerificationMethod.PROPERTY_TESTING],
            ProblemType.LOGICAL: [VerificationMethod.SMT_SOLVER, VerificationMethod.FORMAL_PROOF],
            ProblemType.OPTIMIZATION: [VerificationMethod.CONSTRAINT_CHECK, VerificationMethod.BENCHMARK],
            ProblemType.CONSTRAINT_SATISFACTION: [VerificationMethod.CONSTRAINT_CHECK],
            ProblemType.SEARCH: [VerificationMethod.SIMULATION],
            ProblemType.GAME_THEORY: [VerificationMethod.SIMULATION],
            ProblemType.SCHEDULING: [VerificationMethod.CONSTRAINT_CHECK, VerificationMethod.SIMULATION],
            ProblemType.GRAPH: [VerificationMethod.PROPERTY_TESTING],
            ProblemType.CRYPTOGRAPHIC: [VerificationMethod.PROPERTY_TESTING, VerificationMethod.BENCHMARK]
        }
        
        methods.extend(type_methods.get(problem_type, []))
        return list(set(methods))  # Remove duplicates
    
    def _generate_z3_constraints(self, spec: UniversalProblemSpec) -> List[BoolRef]:
        """Generate Z3 constraints based on problem specification."""
        generator = self.constraint_generators.get(spec.problem_type, self._generate_default_constraints)
        return generator(spec)
    
    def _generate_mathematical_constraints(self, spec: UniversalProblemSpec) -> List[BoolRef]:
        """Generate constraints for mathematical problems."""
        constraints = []
        
        # Common mathematical constraints
        if "gcd" in spec.title.lower() or "greatest common divisor" in spec.description.lower():
            a, b, g = Ints("a b g")
            constraints.extend([
                a > 0, b > 0, g > 0,
                a % g == 0, b % g == 0,
                ForAll([Int("d")], Implies(And(a % Int("d") == 0, b % Int("d") == 0), Int("d") <= g))
            ])
        
        elif "prime" in spec.description.lower():
            n, p = Ints("n p")
            constraints.extend([
                n > 1,
                Or(p == 0, p == 1),  # 0 for composite, 1 for prime
                Implies(p == 1, ForAll([Int("d")], Implies(And(Int("d") > 1, Int("d") < n), n % Int("d") != 0)))
            ])
        
        return constraints
    
    def _generate_algorithmic_constraints(self, spec: UniversalProblemSpec) -> List[BoolRef]:
        """Generate constraints for algorithmic problems."""
        constraints = []
        
        # Add constraints based on algorithmic requirements
        if "sort" in spec.description.lower():
            # Sorted array constraints
            arr = Array("arr", IntSort(), IntSort())
            n = Int("n")
            constraints.append(
                ForAll([Int("i")], Implies(And(Int("i") >= 0, Int("i") < n - 1), 
                                         arr[Int("i")] <= arr[Int("i") + 1]))
            )
        
        return constraints
    
    def _generate_logical_constraints(self, spec: UniversalProblemSpec) -> List[BoolRef]:
        """Generate constraints for logical problems."""
        return []  # Logical problems often use custom constraint systems
    
    def _generate_optimization_constraints(self, spec: UniversalProblemSpec) -> List[BoolRef]:
        """Generate constraints for optimization problems."""
        constraints = []
        
        # Add optimization-specific constraints
        obj = Real("objective")
        constraints.append(obj >= 0)  # Non-negative objective (common case)
        
        return constraints
    
    def _generate_csp_constraints(self, spec: UniversalProblemSpec) -> List[BoolRef]:
        """Generate constraints for constraint satisfaction problems."""
        return []  # CSP constraints are usually problem-specific
    
    def _generate_search_constraints(self, spec: UniversalProblemSpec) -> List[BoolRef]:
        """Generate constraints for search problems."""
        return []
    
    def _generate_game_theory_constraints(self, spec: UniversalProblemSpec) -> List[BoolRef]:
        """Generate constraints for game theory problems."""
        return []
    
    def _generate_scheduling_constraints(self, spec: UniversalProblemSpec) -> List[BoolRef]:
        """Generate constraints for scheduling problems."""
        return []
    
    def _generate_graph_constraints(self, spec: UniversalProblemSpec) -> List[BoolRef]:
        """Generate constraints for graph problems."""
        return []
    
    def _generate_crypto_constraints(self, spec: UniversalProblemSpec) -> List[BoolRef]:
        """Generate constraints for cryptographic problems."""
        return []
    
    def _generate_default_constraints(self, spec: UniversalProblemSpec) -> List[BoolRef]:
        """Generate default constraints when no specific generator exists."""
        return []
    
    def _generate_llm_hint(self, spec: UniversalProblemSpec) -> str:
        """Generate a hint for the LLM based on problem specification."""
        
        hints = []
        
        # Add problem-specific hints
        hints.append(f"Problem type: {spec.problem_type.value}")
        hints.append(f"Solution should be a {spec.solution_type.value}")
        
        # Add requirements as hints
        if spec.requirements:
            hints.append("Requirements:")
            hints.extend(f"- {req}" for req in spec.requirements)
        
        # Add constraint hints
        if spec.constraints:
            hints.append("Constraints to satisfy:")
            hints.extend(f"- {constraint.description}" for constraint in spec.constraints)
        
        # Add example hints
        if spec.test_cases:
            hints.append("Test cases to satisfy:")
            for tc in spec.test_cases[:3]:  # Limit to first 3 examples
                hints.append(f"- {tc.name}: {tc.description or 'See test case details'}")
        
        # Add custom hints
        if spec.hints:
            hints.append("Additional hints:")
            hints.extend(f"- {hint}" for hint in spec.hints)
        
        return "\n".join(hints)

def parse_spec(file_path: str) -> Tuple[List[BoolRef], str]:
    """Legacy function for backward compatibility."""
    parser = UniversalParser()
    
    with open(file_path, 'r') as f:
        content = f.read()
    
    spec, constraints, hint = parser.parse_problem(content, file_path)
    return constraints, hint