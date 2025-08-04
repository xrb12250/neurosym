#!/usr/bin/env python3
"""Demo script showing the neuro-symbolic AI system in action."""

import os
import sys
from controller import main

def demo():
    """Run a demonstration of the neuro-symbolic AI system."""
    print("🎯 Neuro-Symbolic AI Demonstration")
    print("=" * 50)
    print()
    
    print("This system combines:")
    print("• 🧠 Neural code generation (Real LLM via mini-swe-agent)")
    print("• 🔬 Symbolic verification (Z3 SMT solver)")
    print("• 🔄 Iterative refinement with feedback")
    print("• 💰 Cost tracking for API usage")
    print()
    
    spec_file = "examples/gcd_spec.md"
    
    if not os.path.exists(spec_file):
        print(f"❌ Error: {spec_file} not found")
        return
    
    print(f"📝 Running specification: {spec_file}")
    print()
    
    # Run the main controller
    main(spec_file)
    
    print()
    print("🎉 Demo completed!")
    print()
    print("Key features demonstrated:")
    print("• Natural language specification parsing")
    print("• Z3 constraint generation")
    print("• Real LLM integration with mini-swe-agent")
    print("• Formal verification with concrete testing")
    print("• Feedback-guided refinement")
    print("• Automatic fallback to mock when no API key")
    print("• Cost tracking for API usage")

if __name__ == "__main__":
    demo()