"""Translate Z3 model/unsat_core to human‑readable hint."""
from z3 import ModelRef
from typing import Union, List

def hint(z3_out: Union[List, ModelRef, str]) -> str:
    """Generate feedback hint based on Z3 verification result."""
    
    if isinstance(z3_out, str):
        # Error message
        return f"Code error: {z3_out}. Please fix the implementation."
    
    if isinstance(z3_out, list) and len(z3_out) > 0:
        if isinstance(z3_out[0], dict):
            # Counterexample from our simplified verifier
            case = z3_out[0]
            return f"For a={case['a']}, b={case['b']} expected GCD={case['expected']} but got {case['actual']}. Fix the algorithm."
        elif isinstance(z3_out[0], str):
            # Error message
            return f"Error: {z3_out[0]}. Check your implementation."
        else:
            # Other format
            return "The function produces incorrect results for some test cases. Check the GCD logic."
    
    # Default hint
    return "The function doesn't satisfy the GCD constraints. Ensure it returns the greatest common divisor."