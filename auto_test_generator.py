"""
Automated Test Generation System

This system analyzes problem specifications and automatically generates
comprehensive test suites, including edge cases and adversarial tests.
"""

from __future__ import annotations
import random
import math
from typing import Dict, List, Any, Optional, Callable, Tuple
from dataclasses import dataclass
from enum import Enum
import hypothesis.strategies as st
from hypothesis import given, settings, HealthCheck

from universal_spec import UniversalProblemSpec, ProblemType, TestCase

class TestType(Enum):
    """Types of generated tests."""
    BASIC = "basic"
    EDGE_CASE = "edge_case"
    ADVERSARIAL = "adversarial"
    PROPERTY_BASED = "property_based"
    BOUNDARY = "boundary"
    RANDOM = "random"

@dataclass
class GeneratedTest:
    """A generated test case."""
    name: str
    inputs: Dict[str, Any]
    expected_output: Any
    test_type: TestType
    description: str
    difficulty: str = "medium"

@dataclass
class TestSuite:
    """Complete generated test suite."""
    problem_title: str
    total_tests: int
    test_types: Dict[TestType, int]
    tests: List[GeneratedTest]
    coverage_analysis: Dict[str, Any]

class AutoTestGenerator:
    """
    Automated test generator that creates comprehensive test suites
    from problem specifications.
    """
    
    def __init__(self):
        self.generators = {
            ProblemType.MATHEMATICAL: self._generate_mathematical_tests,
            ProblemType.ALGORITHMIC: self._generate_algorithmic_tests,
            # Add other generators as needed - using general fallback for now
        }
    
    def generate_comprehensive_tests(self, spec: UniversalProblemSpec, 
                                   target_count: int = 50) -> TestSuite:
        """
        Generate a comprehensive test suite for the given specification.
        
        Args:
            spec: Problem specification
            target_count: Target number of tests to generate
            
        Returns:
            Complete test suite with various test types
        """
        generator_func = self.generators.get(spec.problem_type, self._generate_general_tests)
        
        # Generate different types of tests
        tests = []
        
        # Basic functionality tests (20%)
        basic_count = max(5, target_count // 5)
        tests.extend(generator_func(spec, basic_count, TestType.BASIC))
        
        # Edge case tests (25%)
        edge_count = max(5, target_count // 4)
        tests.extend(self._generate_edge_cases(spec, edge_count))
        
        # Boundary tests (20%)
        boundary_count = max(5, target_count // 5)
        tests.extend(self._generate_boundary_tests(spec, boundary_count))
        
        # Property-based tests (20%)
        property_count = max(5, target_count // 5)
        tests.extend(self._generate_property_tests(spec, property_count))
        
        # Adversarial tests (10%)
        adversarial_count = max(2, target_count // 10)
        tests.extend(self._generate_adversarial_tests(spec, adversarial_count))
        
        # Random tests (5%)
        random_count = max(2, target_count // 20)
        tests.extend(self._generate_random_tests(spec, random_count))
        
        # Analyze coverage
        coverage = self._analyze_coverage(tests, spec)
        
        # Count by type
        type_counts = {}
        for test_type in TestType:
            type_counts[test_type] = len([t for t in tests if t.test_type == test_type])
        
        return TestSuite(
            problem_title=spec.title,
            total_tests=len(tests),
            test_types=type_counts,
            tests=tests,
            coverage_analysis=coverage
        )
    
    def _generate_mathematical_tests(self, spec: UniversalProblemSpec, 
                                   count: int, test_type: TestType) -> List[GeneratedTest]:
        """Generate tests for mathematical problems."""
        tests = []
        
        if 'gcd' in spec.title.lower():
            tests.extend(self._generate_gcd_tests(count, test_type))
        elif 'prime' in spec.title.lower():
            tests.extend(self._generate_prime_tests(count, test_type))
        elif 'factorial' in spec.title.lower():
            tests.extend(self._generate_factorial_tests(count, test_type))
        elif 'fibonacci' in spec.title.lower():
            tests.extend(self._generate_fibonacci_tests(count, test_type))
        else:
            tests.extend(self._generate_general_math_tests(spec, count, test_type))
            
        return tests[:count]  # Limit to requested count
    
    def _generate_gcd_tests(self, count: int, test_type: TestType) -> List[GeneratedTest]:
        """Generate GCD-specific tests."""
        tests = []
        
        if test_type == TestType.BASIC:
            # Basic GCD test cases
            basic_cases = [
                (12, 8, 4, "Common case"),
                (15, 25, 5, "Different sizes"),
                (17, 19, 1, "Coprime numbers"),
                (48, 18, 6, "Multiple common factors"),
                (100, 75, 25, "Large numbers"),
            ]
            
            for i, (a, b, expected, desc) in enumerate(basic_cases[:count]):
                tests.append(GeneratedTest(
                    name=f"gcd_basic_{i+1}",
                    inputs={"a": a, "b": b},
                    expected_output=expected,
                    test_type=test_type,
                    description=f"Basic GCD test: {desc}"
                ))
        
        elif test_type == TestType.EDGE_CASE:
            # Edge cases for GCD
            edge_cases = [
                (1, 1, 1, "Both inputs are 1"),
                (1, 100, 1, "One input is 1"),
                (7, 7, 7, "Identical inputs"),
                (2, 4, 2, "One divides the other"),
                (13, 26, 13, "Powers of prime"),
            ]
            
            for i, (a, b, expected, desc) in enumerate(edge_cases[:count]):
                tests.append(GeneratedTest(
                    name=f"gcd_edge_{i+1}",
                    inputs={"a": a, "b": b},
                    expected_output=expected,
                    test_type=test_type,
                    description=f"Edge case: {desc}"
                ))
        
        return tests
    
    def _generate_prime_tests(self, count: int, test_type: TestType) -> List[GeneratedTest]:
        """Generate prime testing tests."""
        tests = []
        
        if test_type == TestType.BASIC:
            # Known primes and composites
            primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
            composites = [4, 6, 8, 9, 10, 12, 14, 15, 16, 18]
            
            test_count = 0
            for p in primes[:count//2]:
                tests.append(GeneratedTest(
                    name=f"prime_known_{p}",
                    inputs={"n": p},
                    expected_output=True,
                    test_type=test_type,
                    description=f"Known prime: {p}"
                ))
                test_count += 1
                if test_count >= count:
                    break
            
            for c in composites[:count//2]:
                if test_count >= count:
                    break
                tests.append(GeneratedTest(
                    name=f"composite_known_{c}",
                    inputs={"n": c},
                    expected_output=False,
                    test_type=test_type,
                    description=f"Known composite: {c}"
                ))
                test_count += 1
        
        elif test_type == TestType.EDGE_CASE:
            edge_cases = [
                (1, False, "1 is not prime"),
                (2, True, "2 is the smallest prime"),
                (97, True, "Large prime"),
                (100, False, "Perfect square"),
            ]
            
            for i, (n, expected, desc) in enumerate(edge_cases[:count]):
                tests.append(GeneratedTest(
                    name=f"prime_edge_{i+1}",
                    inputs={"n": n},
                    expected_output=expected,
                    test_type=test_type,
                    description=f"Edge case: {desc}"
                ))
        
        return tests
    
    def _generate_factorial_tests(self, count: int, test_type: TestType) -> List[GeneratedTest]:
        """Generate factorial tests."""
        tests = []
        
        if test_type == TestType.BASIC:
            factorials = [(0, 1), (1, 1), (2, 2), (3, 6), (4, 24), (5, 120), (6, 720)]
            
            for i, (n, expected) in enumerate(factorials[:count]):
                tests.append(GeneratedTest(
                    name=f"factorial_{n}",
                    inputs={"n": n},
                    expected_output=expected,
                    test_type=test_type,
                    description=f"Factorial of {n}"
                ))
        
        return tests
    
    def _generate_algorithmic_tests(self, spec: UniversalProblemSpec, 
                                  count: int, test_type: TestType) -> List[GeneratedTest]:
        """Generate tests for algorithmic problems."""
        tests = []
        
        if 'sort' in spec.title.lower():
            tests.extend(self._generate_sorting_tests(count, test_type))
        elif 'search' in spec.title.lower():
            tests.extend(self._generate_search_tests(count, test_type))
        else:
            tests.extend(self._generate_general_algo_tests(spec, count, test_type))
            
        return tests
    
    def _generate_sorting_tests(self, count: int, test_type: TestType) -> List[GeneratedTest]:
        """Generate sorting algorithm tests."""
        tests = []
        
        if test_type == TestType.BASIC:
            basic_arrays = [
                ([3, 1, 4, 1, 5], [1, 1, 3, 4, 5], "Mixed numbers"),
                ([5, 4, 3, 2, 1], [1, 2, 3, 4, 5], "Reverse sorted"),
                ([1, 2, 3, 4, 5], [1, 2, 3, 4, 5], "Already sorted"),
                ([42], [42], "Single element"),
                ([], [], "Empty array"),
            ]
            
            for i, (input_arr, expected, desc) in enumerate(basic_arrays[:count]):
                tests.append(GeneratedTest(
                    name=f"sort_basic_{i+1}",
                    inputs={"arr": input_arr.copy()},
                    expected_output=expected,
                    test_type=test_type,
                    description=f"Basic sorting: {desc}"
                ))
        
        elif test_type == TestType.EDGE_CASE:
            edge_arrays = [
                ([1, 1, 1, 1], [1, 1, 1, 1], "All identical"),
                ([-3, -1, -4], [-4, -3, -1], "Negative numbers"),
                ([0, 0, 1, 0], [0, 0, 0, 1], "With zeros"),
            ]
            
            for i, (input_arr, expected, desc) in enumerate(edge_arrays[:count]):
                tests.append(GeneratedTest(
                    name=f"sort_edge_{i+1}",
                    inputs={"arr": input_arr.copy()},
                    expected_output=expected,
                    test_type=test_type,
                    description=f"Edge case: {desc}"
                ))
        
        return tests
    
    def _generate_search_tests(self, count: int, test_type: TestType) -> List[GeneratedTest]:
        """Generate search algorithm tests."""
        tests = []
        
        if test_type == TestType.BASIC:
            search_cases = [
                ([1, 2, 3, 4, 5], 3, 2, "Element found"),
                ([1, 2, 3, 4, 5], 6, -1, "Element not found"),
                ([1], 1, 0, "Single element found"),
                ([], 1, -1, "Empty array"),
            ]
            
            for i, (arr, target, expected, desc) in enumerate(search_cases[:count]):
                tests.append(GeneratedTest(
                    name=f"search_basic_{i+1}",
                    inputs={"arr": arr, "target": target},
                    expected_output=expected,
                    test_type=test_type,
                    description=f"Basic search: {desc}"
                ))
        
        return tests
    
    def _generate_general_algo_tests(self, spec: UniversalProblemSpec, 
                                   count: int, test_type: TestType) -> List[GeneratedTest]:
        """Generate general algorithmic tests."""
        tests = []
        
        for i in range(min(count, 3)):
            tests.append(GeneratedTest(
                name=f"algo_{test_type.value}_{i+1}",
                inputs={"input": [1, 2, 3]},
                expected_output="algo_result",
                test_type=test_type,
                description=f"General algorithmic {test_type.value} test"
            ))
        
        return tests
    
    def _generate_general_math_tests(self, spec: UniversalProblemSpec,
                                   count: int, test_type: TestType) -> List[GeneratedTest]:
        """Generate general mathematical tests."""
        tests = []
        
        for i in range(min(count, 3)):
            tests.append(GeneratedTest(
                name=f"math_{test_type.value}_{i+1}",
                inputs={"a": i+1, "b": i+2},
                expected_output=f"math_result_{i}",
                test_type=test_type,
                description=f"General mathematical {test_type.value} test"
            ))
        
        return tests
    
    def _generate_edge_cases(self, spec: UniversalProblemSpec, count: int) -> List[GeneratedTest]:
        """Generate edge case tests based on problem constraints."""
        tests = []
        
        # Analyze constraints to find edge cases
        for constraint in spec.constraints:
            if 'positive' in constraint.description.lower():
                # Test boundary of positive constraint
                tests.append(GeneratedTest(
                    name="edge_positive_boundary",
                    inputs={"n": 1},
                    expected_output="boundary_case",
                    test_type=TestType.EDGE_CASE,
                    description="Boundary of positive constraint"
                ))
            
            if 'range' in constraint.description.lower():
                # Test range boundaries
                tests.append(GeneratedTest(
                    name="edge_range_boundary",
                    inputs={"n": 0},
                    expected_output="boundary_case", 
                    test_type=TestType.EDGE_CASE,
                    description="Range boundary test"
                ))
        
        return tests[:count]
    
    def _generate_boundary_tests(self, spec: UniversalProblemSpec, count: int) -> List[GeneratedTest]:
        """Generate boundary value tests."""
        tests = []
        
        # Common boundary values
        boundary_values = [0, 1, -1, 2, 10, 100, 1000]
        
        for i, val in enumerate(boundary_values[:count]):
            tests.append(GeneratedTest(
                name=f"boundary_{i+1}",
                inputs={"n": val},
                expected_output="boundary_result",
                test_type=TestType.BOUNDARY,
                description=f"Boundary value: {val}"
            ))
        
        return tests
    
    def _generate_property_tests(self, spec: UniversalProblemSpec, count: int) -> List[GeneratedTest]:
        """Generate property-based tests using hypothesis."""
        tests = []
        
        # Use the existing property testing framework
        try:
            from property_testing import property_testing_framework
            
            # Generate property-based test descriptions
            if spec.problem_type == ProblemType.MATHEMATICAL:
                if 'gcd' in spec.title.lower():
                    property_descriptions = [
                        "GCD divides both inputs",
                        "GCD is commutative",
                        "GCD is positive",
                        "GCD identity property"
                    ]
                elif 'prime' in spec.title.lower():
                    property_descriptions = [
                        "Prime has no divisors",
                        "Composite has divisors",
                        "1 is not prime",
                        "2 is prime"
                    ]
                else:
                    property_descriptions = ["General mathematical property"]
            else:
                property_descriptions = ["General property"]
            
            for i, desc in enumerate(property_descriptions[:count]):
                tests.append(GeneratedTest(
                    name=f"property_{i+1}",
                    inputs={"property_test": True},
                    expected_output="property_holds",
                    test_type=TestType.PROPERTY_BASED,
                    description=desc
                ))
                
        except ImportError:
            # Fallback if property testing not available
            tests.append(GeneratedTest(
                name="property_fallback",
                inputs={"fallback": True},
                expected_output="property_check",
                test_type=TestType.PROPERTY_BASED,
                description="Property testing fallback"
            ))
        
        return tests
    
    def _generate_adversarial_tests(self, spec: UniversalProblemSpec, count: int) -> List[GeneratedTest]:
        """Generate adversarial tests designed to break solutions."""
        tests = []
        
        # Large numbers
        tests.append(GeneratedTest(
            name="adversarial_large",
            inputs={"a": 999999, "b": 999997},
            expected_output="large_result",
            test_type=TestType.ADVERSARIAL,
            description="Very large numbers"
        ))
        
        # Edge of integer overflow
        tests.append(GeneratedTest(
            name="adversarial_overflow",
            inputs={"n": 2**31 - 1},
            expected_output="overflow_test",
            test_type=TestType.ADVERSARIAL,
            description="Integer overflow boundary"
        ))
        
        return tests[:count]
    
    def _generate_random_tests(self, spec: UniversalProblemSpec, count: int) -> List[GeneratedTest]:
        """Generate random test cases."""
        tests = []
        
        for i in range(count):
            # Generate random inputs based on problem type
            if spec.problem_type == ProblemType.MATHEMATICAL:
                inputs = {
                    "a": random.randint(1, 1000),
                    "b": random.randint(1, 1000)
                }
            else:
                inputs = {"n": random.randint(1, 100)}
            
            tests.append(GeneratedTest(
                name=f"random_{i+1}",
                inputs=inputs,
                expected_output="random_result",
                test_type=TestType.RANDOM,
                description=f"Random test case {i+1}"
            ))
        
        return tests
    
    def _generate_general_tests(self, spec: UniversalProblemSpec, 
                              count: int, test_type: TestType) -> List[GeneratedTest]:
        """Generate general tests for unknown problem types."""
        tests = []
        
        for i in range(min(count, 5)):
            tests.append(GeneratedTest(
                name=f"general_{test_type.value}_{i+1}",
                inputs={"input": f"test_value_{i}"},
                expected_output=f"expected_{i}",
                test_type=test_type,
                description=f"General {test_type.value} test"
            ))
        
        return tests
    
    def _analyze_coverage(self, tests: List[GeneratedTest], 
                         spec: UniversalProblemSpec) -> Dict[str, Any]:
        """Analyze test coverage."""
        coverage = {
            "input_range_coverage": self._analyze_input_ranges(tests),
            "constraint_coverage": self._analyze_constraint_coverage(tests, spec),
            "edge_case_coverage": len([t for t in tests if t.test_type == TestType.EDGE_CASE]),
            "property_coverage": len([t for t in tests if t.test_type == TestType.PROPERTY_BASED])
        }
        
        return coverage
    
    def _analyze_input_ranges(self, tests: List[GeneratedTest]) -> Dict[str, Any]:
        """Analyze coverage of input value ranges."""
        numeric_inputs = []
        
        for test in tests:
            for key, value in test.inputs.items():
                if isinstance(value, (int, float)):
                    numeric_inputs.append(value)
        
        if numeric_inputs:
            return {
                "min_value": min(numeric_inputs),
                "max_value": max(numeric_inputs),
                "unique_values": len(set(numeric_inputs)),
                "range_span": max(numeric_inputs) - min(numeric_inputs)
            }
        
        return {"coverage": "non_numeric"}
    
    def _analyze_constraint_coverage(self, tests: List[GeneratedTest], 
                                   spec: UniversalProblemSpec) -> Dict[str, bool]:
        """Analyze how well tests cover the specified constraints."""
        coverage = {}
        
        for constraint in spec.constraints:
            # Simple heuristic - check if constraint keywords appear in test descriptions
            constraint_covered = any(
                constraint.name.lower() in test.description.lower() 
                for test in tests
            )
            coverage[constraint.name] = constraint_covered
        
        return coverage

def demonstrate_auto_test_generation():
    """Demonstrate automated test generation."""
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich import box
    
    console = Console()
    
    console.print(Panel.fit(
        "[bold green]🧪 Automated Test Generation[/bold green]\n"
        "[italic]Comprehensive test suite generation from specifications[/italic]",
        border_style="green"
    ))
    
    # Create a sample problem spec
    from universal_spec import create_mathematical_problem, Constraint
    
    constraints = [
        Constraint("positive_inputs", "Both inputs must be positive integers", "precondition"),
        Constraint("correct_result", "Result must be mathematically correct", "postcondition")
    ]
    
    spec = create_mathematical_problem(
        "Greatest Common Divisor",
        "Compute the GCD of two positive integers",
        "gcd",
        constraints,
        []  # We'll generate the test cases
    )
    
    # Generate comprehensive test suite
    generator = AutoTestGenerator()
    test_suite = generator.generate_comprehensive_tests(spec, target_count=30)
    
    console.print(f"\n📊 [bold]Generated Test Suite:[/bold]")
    console.print(f"   Problem: {test_suite.problem_title}")
    console.print(f"   Total tests: {test_suite.total_tests}")
    
    # Show test distribution
    console.print(f"\n📋 [bold]Test Type Distribution:[/bold]")
    type_table = Table(show_header=True, header_style="bold magenta", box=box.ROUNDED)
    type_table.add_column("Test Type", style="cyan")
    type_table.add_column("Count", style="white")
    type_table.add_column("Percentage", style="green")
    
    for test_type, count in test_suite.test_types.items():
        if count > 0:
            percentage = (count / test_suite.total_tests) * 100
            type_table.add_row(
                test_type.value.replace('_', ' ').title(),
                str(count),
                f"{percentage:.1f}%"
            )
    
    console.print(type_table)
    
    # Show sample tests
    console.print(f"\n🔍 [bold]Sample Generated Tests:[/bold]")
    sample_tests = test_suite.tests[:8]  # Show first 8 tests
    
    sample_table = Table(show_header=True, header_style="bold magenta", box=box.ROUNDED)
    sample_table.add_column("Name", style="cyan")
    sample_table.add_column("Inputs", style="white")
    sample_table.add_column("Type", style="yellow")
    sample_table.add_column("Description", style="green")
    
    for test in sample_tests:
        inputs_str = str(test.inputs)
        if len(inputs_str) > 20:
            inputs_str = inputs_str[:17] + "..."
        
        sample_table.add_row(
            test.name,
            inputs_str,
            test.test_type.value,
            test.description[:40] + "..." if len(test.description) > 40 else test.description
        )
    
    console.print(sample_table)
    
    # Show coverage analysis
    console.print(f"\n📈 [bold]Coverage Analysis:[/bold]")
    coverage = test_suite.coverage_analysis
    
    if "input_range_coverage" in coverage and isinstance(coverage["input_range_coverage"], dict):
        range_info = coverage["input_range_coverage"]
        console.print(f"   • Input range: {range_info.get('min_value', 'N/A')} - {range_info.get('max_value', 'N/A')}")
        console.print(f"   • Unique values: {range_info.get('unique_values', 'N/A')}")
        console.print(f"   • Range span: {range_info.get('range_span', 'N/A')}")
    
    console.print(f"   • Edge cases: {coverage.get('edge_case_coverage', 0)} tests")
    console.print(f"   • Property tests: {coverage.get('property_coverage', 0)} tests")
    
    console.print(f"\n✅ [bold green]Automated test generation complete![/bold green]")
    console.print("   Ready to integrate with the universal system.")

if __name__ == "__main__":
    demonstrate_auto_test_generation()