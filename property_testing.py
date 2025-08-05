"""Property-based testing framework for the Universal Neuro-Symbolic AI Agent."""

from __future__ import annotations
import math
import random
from typing import Dict, List, Callable, Any, Optional, Tuple
from abc import ABC, abstractmethod

try:
    from hypothesis import given, strategies as st, settings, HealthCheck
    from hypothesis.stateful import RuleBasedStateMachine, rule, invariant
    HYPOTHESIS_AVAILABLE = True
except ImportError:
    HYPOTHESIS_AVAILABLE = False
    # Mock hypothesis for systems without it
    class MockSettings:
        def __call__(self, *args, **kwargs):
            def decorator(func):
                return func
            return decorator
    settings = MockSettings()
    given = lambda *args, **kwargs: lambda func: func
    st = None
    HealthCheck = None

from universal_spec import UniversalProblemSpec, ProblemType

class PropertyGenerator(ABC):
    """Abstract base class for property generators."""
    
    @abstractmethod
    def generate_properties(self, func: Callable, spec: UniversalProblemSpec) -> Dict[str, Callable[[], bool]]:
        """Generate property tests for the given function and specification."""
        pass

class MathematicalPropertyGenerator(PropertyGenerator):
    """Property generator for mathematical functions."""
    
    def generate_properties(self, func: Callable, spec: UniversalProblemSpec) -> Dict[str, Callable[[], bool]]:
        """Generate mathematical property tests."""
        properties = {}
        
        if "gcd" in spec.title.lower():
            properties.update(self._generate_gcd_properties(func))
        elif "prime" in spec.title.lower():
            properties.update(self._generate_prime_properties(func))
        elif "factorial" in spec.title.lower():
            properties.update(self._generate_factorial_properties(func))
        elif "fibonacci" in spec.title.lower():
            properties.update(self._generate_fibonacci_properties(func))
        else:
            properties.update(self._generate_general_math_properties(func, spec))
        
        return properties
    
    def _generate_gcd_properties(self, func: Callable) -> Dict[str, Callable[[], bool]]:
        """Generate GCD-specific properties."""
        properties = {}
        
        if HYPOTHESIS_AVAILABLE:
            # Hypothesis-based property tests
            @given(st.integers(min_value=1, max_value=1000), st.integers(min_value=1, max_value=1000))
            @settings(max_examples=50, suppress_health_check=[HealthCheck.function_scoped_fixture])
            def test_gcd_divides_both(a, b):
                result = func(a, b)
                return a % result == 0 and b % result == 0
            
            @given(st.integers(min_value=1, max_value=1000), st.integers(min_value=1, max_value=1000))
            @settings(max_examples=50, suppress_health_check=[HealthCheck.function_scoped_fixture])
            def test_gcd_is_maximal(a, b):
                result = func(a, b)
                # Check that no larger number divides both
                for d in range(result + 1, min(a, b) + 1):
                    if a % d == 0 and b % d == 0:
                        return False
                return True
            
            @given(st.integers(min_value=1, max_value=1000))
            @settings(max_examples=20, suppress_health_check=[HealthCheck.function_scoped_fixture])
            def test_gcd_identity(n):
                return func(n, n) == n
            
            @given(st.integers(min_value=1, max_value=1000), st.integers(min_value=1, max_value=1000))
            @settings(max_examples=30, suppress_health_check=[HealthCheck.function_scoped_fixture])
            def test_gcd_commutative(a, b):
                return func(a, b) == func(b, a)
            
            properties["hypothesis_gcd_divides_both"] = lambda: self._run_hypothesis_test(test_gcd_divides_both)
            properties["hypothesis_gcd_is_maximal"] = lambda: self._run_hypothesis_test(test_gcd_is_maximal)
            properties["hypothesis_gcd_identity"] = lambda: self._run_hypothesis_test(test_gcd_identity)
            properties["hypothesis_gcd_commutative"] = lambda: self._run_hypothesis_test(test_gcd_commutative)
        
        # Fallback properties without Hypothesis
        properties["gcd_divides_both"] = lambda: all(
            func(a, b) > 0 and a % func(a, b) == 0 and b % func(a, b) == 0
            for a, b in [(12, 8), (15, 25), (7, 11), (48, 18), (100, 75)]
        )
        
        properties["gcd_positive"] = lambda: all(
            func(a, b) > 0
            for a, b in [(12, 8), (15, 25), (7, 11)] if a > 0 and b > 0
        )
        
        properties["gcd_commutative"] = lambda: all(
            func(a, b) == func(b, a)
            for a, b in [(12, 8), (15, 25), (7, 11), (48, 18)]
        )
        
        properties["gcd_identity"] = lambda: all(
            func(n, n) == n
            for n in [1, 5, 7, 12, 25]
        )
        
        return properties
    
    def _generate_prime_properties(self, func: Callable) -> Dict[str, Callable[[], bool]]:
        """Generate prime-testing properties."""
        properties = {}
        
        # Known primes and composites for testing
        known_primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31]
        known_composites = [4, 6, 8, 9, 10, 12, 14, 15, 16, 18, 20]
        
        properties["prime_known_primes"] = lambda: all(
            func(p) for p in known_primes
        )
        
        properties["prime_known_composites"] = lambda: all(
            not func(c) for c in known_composites
        )
        
        properties["prime_one_is_not_prime"] = lambda: not func(1)
        properties["prime_two_is_prime"] = lambda: func(2)
        
        if HYPOTHESIS_AVAILABLE:
            @given(st.integers(min_value=2, max_value=100))
            @settings(max_examples=30)
            def test_prime_divisibility(n):
                if func(n):  # If function says it's prime
                    # Check no divisors except 1 and n
                    for d in range(2, int(math.sqrt(n)) + 1):
                        if n % d == 0:
                            return False
                    return True
                return True  # If not prime, we don't check (avoid false negatives)
            
            properties["hypothesis_prime_divisibility"] = lambda: self._run_hypothesis_test(test_prime_divisibility)
        
        return properties
    
    def _generate_factorial_properties(self, func: Callable) -> Dict[str, Callable[[], bool]]:
        """Generate factorial properties."""
        properties = {}
        
        # Known factorials
        known_factorials = [(0, 1), (1, 1), (2, 2), (3, 6), (4, 24), (5, 120)]
        
        properties["factorial_known_values"] = lambda: all(
            func(n) == expected for n, expected in known_factorials
        )
        
        properties["factorial_recursive_property"] = lambda: all(
            func(n) == n * func(n - 1) if n > 0 else True
            for n in range(1, 8)
        )
        
        properties["factorial_positive"] = lambda: all(
            func(n) > 0 for n in range(0, 10)
        )
        
        return properties
    
    def _generate_fibonacci_properties(self, func: Callable) -> Dict[str, Callable[[], bool]]:
        """Generate Fibonacci properties."""
        properties = {}
        
        # Known Fibonacci numbers
        known_fib = [(0, 0), (1, 1), (2, 1), (3, 2), (4, 3), (5, 5), (6, 8), (7, 13)]
        
        properties["fibonacci_known_values"] = lambda: all(
            func(n) == expected for n, expected in known_fib
        )
        
        properties["fibonacci_recursive_property"] = lambda: all(
            func(n) == func(n-1) + func(n-2) if n >= 2 else True
            for n in range(2, 10)
        )
        
        return properties
    
    def _generate_general_math_properties(self, func: Callable, spec: UniversalProblemSpec) -> Dict[str, Callable[[], bool]]:
        """Generate general mathematical properties."""
        properties = {}
        
        # Basic sanity checks
        properties["function_callable"] = lambda: callable(func)
        
        # Test that function doesn't crash on reasonable inputs
        test_inputs = [(1, 2), (5, 10), (0, 1), (10, 5)]
        properties["function_stability"] = lambda: all(
            self._safe_call(func, a, b) is not None
            for a, b in test_inputs
        )
        
        # If spec mentions "positive", test positivity
        if "positive" in spec.description.lower():
            properties["result_positive"] = lambda: all(
                self._safe_call(func, a, b) > 0
                for a, b in [(1, 1), (2, 3), (5, 7)] if self._safe_call(func, a, b) is not None
            )
        
        return properties
    
    def _safe_call(self, func: Callable, *args) -> Any:
        """Safely call function and return result or None if error."""
        try:
            return func(*args)
        except:
            return None
    
    def _run_hypothesis_test(self, test_func: Callable) -> bool:
        """Run a Hypothesis test and return success status."""
        if not HYPOTHESIS_AVAILABLE:
            return True
        
        try:
            test_func()
            return True
        except Exception:
            return False

class AlgorithmicPropertyGenerator(PropertyGenerator):
    """Property generator for algorithmic functions."""
    
    def generate_properties(self, func: Callable, spec: UniversalProblemSpec) -> Dict[str, Callable[[], bool]]:
        """Generate algorithmic property tests."""
        properties = {}
        
        if "sort" in spec.title.lower():
            properties.update(self._generate_sorting_properties(func))
        elif "search" in spec.title.lower():
            properties.update(self._generate_search_properties(func))
        else:
            properties.update(self._generate_general_algo_properties(func, spec))
        
        return properties
    
    def _generate_sorting_properties(self, func: Callable) -> Dict[str, Callable[[], bool]]:
        """Generate sorting algorithm properties."""
        properties = {}
        
        test_arrays = [
            [3, 1, 4, 1, 5, 9, 2, 6],
            [5, 4, 3, 2, 1],
            [1, 2, 3, 4, 5],
            [],
            [42],
            [1, 1, 1, 1]
        ]
        
        properties["sorting_is_sorted"] = lambda: all(
            self._is_sorted(func(arr.copy())) for arr in test_arrays
        )
        
        properties["sorting_preserves_elements"] = lambda: all(
            sorted(arr) == sorted(func(arr.copy())) for arr in test_arrays
        )
        
        properties["sorting_preserves_length"] = lambda: all(
            len(arr) == len(func(arr.copy())) for arr in test_arrays
        )
        
        if HYPOTHESIS_AVAILABLE:
            @given(st.lists(st.integers(), max_size=50))
            @settings(max_examples=30)
            def test_sorting_hypothesis(arr):
                result = func(arr.copy())
                return (self._is_sorted(result) and 
                       sorted(arr) == sorted(result) and 
                       len(arr) == len(result))
            
            properties["hypothesis_sorting"] = lambda: self._run_hypothesis_test(test_sorting_hypothesis)
        
        return properties
    
    def _generate_search_properties(self, func: Callable) -> Dict[str, Callable[[], bool]]:
        """Generate search algorithm properties."""
        properties = {}
        
        # Assuming binary search or similar
        test_cases = [
            ([1, 2, 3, 4, 5], 3, True),
            ([1, 2, 3, 4, 5], 6, False),
            ([], 1, False),
            ([42], 42, True)
        ]
        
        properties["search_correctness"] = lambda: all(
            (func(arr, target) >= 0) == found for arr, target, found in test_cases
        )
        
        return properties
    
    def _generate_general_algo_properties(self, func: Callable, spec: UniversalProblemSpec) -> Dict[str, Callable[[], bool]]:
        """Generate general algorithmic properties."""
        properties = {}
        
        properties["function_callable"] = lambda: callable(func)
        
        # Test basic stability
        properties["basic_stability"] = lambda: self._safe_call(func, [1, 2, 3]) is not None
        
        return properties
    
    def _is_sorted(self, arr: List) -> bool:
        """Check if array is sorted."""
        if not arr:
            return True
        return all(arr[i] <= arr[i+1] for i in range(len(arr)-1))
    
    def _safe_call(self, func: Callable, *args) -> Any:
        """Safely call function."""
        try:
            return func(*args)
        except:
            return None
    
    def _run_hypothesis_test(self, test_func: Callable) -> bool:
        """Run a Hypothesis test."""
        if not HYPOTHESIS_AVAILABLE:
            return True
        try:
            test_func()
            return True
        except:
            return False

class OptimizationPropertyGenerator(PropertyGenerator):
    """Property generator for optimization problems."""
    
    def generate_properties(self, func: Callable, spec: UniversalProblemSpec) -> Dict[str, Callable[[], bool]]:
        """Generate optimization property tests."""
        properties = {}
        
        if "knapsack" in spec.title.lower():
            properties.update(self._generate_knapsack_properties(func))
        else:
            properties.update(self._generate_general_optimization_properties(func, spec))
        
        return properties
    
    def _generate_knapsack_properties(self, func: Callable) -> Dict[str, Callable[[], bool]]:
        """Generate knapsack properties."""
        properties = {}
        
        # Test cases: (weights, values, capacity, expected_max_value)
        test_cases = [
            ([2, 1, 3], [4, 2, 3], 4, 6),
            ([10, 20, 30], [60, 100, 120], 50, 220),
            ([], [], 10, 0)
        ]
        
        properties["knapsack_correctness"] = lambda: all(
            func(weights, values, capacity) == expected
            for weights, values, capacity, expected in test_cases
        )
        
        properties["knapsack_non_negative"] = lambda: all(
            func(weights, values, capacity) >= 0
            for weights, values, capacity, _ in test_cases
        )
        
        return properties
    
    def _generate_general_optimization_properties(self, func: Callable, spec: UniversalProblemSpec) -> Dict[str, Callable[[], bool]]:
        """Generate general optimization properties."""
        properties = {}
        
        properties["function_callable"] = lambda: callable(func)
        
        return properties

class PropertyTestingFramework:
    """Main property testing framework with per-ProblemType registry."""
    
    def __init__(self):
        self.generators: Dict[ProblemType, PropertyGenerator] = {
            ProblemType.MATHEMATICAL: MathematicalPropertyGenerator(),
            ProblemType.ALGORITHMIC: AlgorithmicPropertyGenerator(),
            ProblemType.OPTIMIZATION: OptimizationPropertyGenerator(),
            # Add more generators as needed
        }
        
        # Fallback generator for unknown types
        self.fallback_generator = MathematicalPropertyGenerator()
    
    def generate_properties(self, func: Callable, spec: UniversalProblemSpec) -> Dict[str, Callable[[], bool]]:
        """Generate properties for the given function and specification."""
        
        generator = self.generators.get(spec.problem_type, self.fallback_generator)
        return generator.generate_properties(func, spec)
    
    def run_property_tests(self, func: Callable, spec: UniversalProblemSpec) -> Tuple[bool, Dict[str, Any]]:
        """Run all property tests for a function."""
        
        properties = self.generate_properties(func, spec)
        
        if not properties:
            return True, {"message": "No properties to test"}
        
        results = {}
        overall_success = True
        
        for prop_name, prop_test in properties.items():
            try:
                success = prop_test()
                results[prop_name] = {
                    "success": success,
                    "type": "property_test"
                }
                if not success:
                    overall_success = False
            except Exception as e:
                results[prop_name] = {
                    "success": False,
                    "error": str(e),
                    "type": "property_test"
                }
                overall_success = False
        
        return overall_success, {
            "properties_tested": len(properties),
            "properties_passed": sum(1 for r in results.values() if r["success"]),
            "detailed_results": results,
            "hypothesis_available": HYPOTHESIS_AVAILABLE
        }

# Global instance
property_testing_framework = PropertyTestingFramework()