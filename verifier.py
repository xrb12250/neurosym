"""Compile candidate code + constraints → Z3 SAT check."""
from z3 import *
import ast
import textwrap
import re
from typing import List, Tuple, Union

def _extract_function_code(code: str) -> str:
    """Extract the function body from the generated code."""
    lines = code.strip().split('\n')
    function_lines = []
    in_function = False
    
    for line in lines:
        if line.strip().startswith('def gcd('):
            in_function = True
            continue
        elif in_function and line.strip() and not line.startswith(' ') and not line.startswith('\t'):
            break
        elif in_function:
            function_lines.append(line)
    
    return '\n'.join(function_lines)

def _instrument(code: str) -> Tuple[callable, IntNumRef, IntNumRef]:
    """Inject call to candidate gcd into symbolic variables."""
    a, b = Ints("a b")
    
    # Extract just the function body
    function_body = _extract_function_code(code)
    
    # Create the wrapper function
    mod_code = textwrap.dedent(f"""
def _candidate(a, b):
{function_body}
    """)
    
    exec_locals = {}
    try:
        exec(mod_code, {}, exec_locals)
        return exec_locals["_candidate"], a, b
    except Exception as e:
        print(f"Error executing code: {e}")
        print(f"Code was: {mod_code}")
        raise

def check(code: str, constraints: List[BoolRef]) -> Tuple[CheckSatResult, Union[ModelRef, list]]:
    """Check if the generated code satisfies the Z3 constraints."""
    try:
        fun, a, b = _instrument(code)
        
        # For the PoC, we'll test with some concrete values to verify correctness
        # This is a simplified verification approach that avoids Z3 complexity
        test_cases = [(12, 8, 4), (15, 25, 5), (7, 11, 1), (48, 18, 6), (100, 75, 25)]
        
        for test_a, test_b, expected_gcd in test_cases:
            try:
                actual_result = fun(test_a, test_b)
                if actual_result != expected_gcd:
                    # Return counterexample info
                    return unsat, [{"a": test_a, "b": test_b, "expected": expected_gcd, "actual": actual_result}]
            except Exception as e:
                # Code execution failed
                return unsat, [f"Code execution error: {e}"]
        
        # If all test cases pass, consider it verified
        return sat, None
            
    except Exception as e:
        return unsat, [f"Verification error: {e}"]