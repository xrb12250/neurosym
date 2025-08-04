"""Legacy controller for backward compatibility with old GCD-focused system."""

import sys
import os
from pathlib import Path

# Try to use the new universal system, fall back to legacy if needed
try:
    from universal_controller import UniversalNeurosymbolicAgent
    UNIVERSAL_AVAILABLE = True
except ImportError:
    UNIVERSAL_AVAILABLE = False

# Always import legacy modules for fallback
try:
    import parser
    import generator  
    import verifier
    import feedback
    from z3 import sat
except ImportError as e:
    print(f"Warning: Legacy modules not available: {e}")
    parser = generator = verifier = feedback = None

MAX_ITERS = 5

def main(spec_path: str):
    """Main controller with automatic fallback to universal system."""
    
    # Check if this is a YAML problem file (new format)
    if spec_path.endswith(('.yaml', '.yml')) and UNIVERSAL_AVAILABLE:
        print("🔄 Detected universal problem format, using Universal Agent...")
        agent = UniversalNeurosymbolicAgent("gpt-4")
        result = agent.solve_problem(spec_path)
        
        if result.get("success"):
            print("🎯 Problem solved successfully!")
        else:
            print("❌ Problem not solved.")
            if "error" in result:
                print(f"Error: {result['error']}")
        
        agent.print_stats()
        return
    
    # Legacy markdown format handling
    print("📝 Using legacy format parser...")
    _legacy_main(spec_path)

def _legacy_main(spec_path: str):
    """Legacy main function for backward compatibility."""
    try:
        with open(spec_path, 'r') as f:
            spec_text = f.read()
    except FileNotFoundError:
        print(f"Error: Specification file '{spec_path}' not found.")
        return
    except Exception as e:
        print(f"Error reading specification file: {e}")
        return

    print(f"🧠 Neuro-Symbolic AI Controller (Legacy Mode)")
    print(f"📋 Specification: {spec_path}")
    print("=" * 50)

    try:
        constraints, hint_text = parser.parse_spec(spec_text)
        print(f"✅ Parsed {len(constraints)} Z3 constraints")
        print(f"💡 Initial hint: {hint_text}")
        print()
    except Exception as e:
        print(f"❌ Error parsing specification: {e}")
        return

    for step in range(1, MAX_ITERS+1):
        print(f"🔄 === Iteration {step} ===")
        
        try:
            gen = generator.generate_candidate(hint_text)
            print("🤖 Generated code:")
            print(gen["code"])
            
            # Show cost if available
            if "cost" in gen and gen["cost"] > 0:
                print(f"💰 API call cost: ${gen['cost']:.4f}")
            if gen.get("mock"):
                print("⚠️  Using mock implementation (set OPENAI_API_KEY for real LLM)")
            print()
            
            res, info = verifier.check(gen["code"], constraints)
            
            if res == sat:
                print("✅ Verified by Z3! 🎉")
                print("The generated function satisfies all constraints.")
                if "cost" in gen and gen["cost"] > 0:
                    print(f"💰 Total cost: ${gen['cost']:.4f}")
                return
            else:
                print("❌ Verification failed.")
                hint_text = feedback.hint(info)
                print(f"💡 Feedback: {hint_text}")
                print()
                
        except Exception as e:
            print(f"❌ Error in iteration {step}: {e}")
            hint_text = f"Previous attempt failed with error: {e}. Try a different approach."
            print(f"💡 Feedback: {hint_text}")
            print()
    
    print(f"❌ Failed to verify after {MAX_ITERS} iterations.")
    print("Consider revising the specification or increasing MAX_ITERS.")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("🧠 Neuro-Symbolic AI Controller")
        print("Usage: python controller.py <spec_file>")
        print()
        print("Legacy format:")
        print("  python controller.py examples/gcd_spec.md")
        print()
        print("Universal format:")
        print("  python controller.py problems/mathematical_gcd.yaml")
        print()
        
        # Show available problems
        problems_dir = Path("problems")
        if problems_dir.exists():
            print("Available universal problems:")
            for problem_file in problems_dir.glob("*.yaml"):
                print(f"  • {problem_file}")
        
        sys.exit(1)
    
    main(sys.argv[1])