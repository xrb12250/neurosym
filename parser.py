"""Parse NL spec → list[Z3 Expr] + starter prompt."""
import re
from typing import Tuple, List
from z3 import *

def parse_spec(text: str) -> Tuple[List[BoolRef], str]:
    """PoC supports only a gcd(a,b) example.
    Returns (constraints, llm_extra_prompt)."""
    if "gcd(" not in text:
        raise NotImplementedError("PoC handles only GCD spec for now")

    a, b, g, d = Ints("a b g d")
    constraints = [
        a > 0, b > 0,
        g > 0,
        a % g == 0, b % g == 0,
        ForAll(d, Implies(And(a % d == 0, b % d == 0), d <= g))
    ]
    # prompt snippet appended to mini_swe prompt
    nl_hint = "Ensure the returned value divides both inputs and is the greatest such divisor."
    return constraints, nl_hint