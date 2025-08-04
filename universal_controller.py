"""Universal Neuro-Symbolic AI Agent Controller."""

import sys
import os
import time
from pathlib import Path
from typing import Optional, Dict, Any
from z3 import sat

from universal_spec import UniversalProblemSpec
from universal_parser import UniversalParser
from universal_generator import UniversalGenerator
from universal_verifier import UniversalVerifier
from universal_feedback import UniversalFeedback

class UniversalNeurosymbolicAgent:
    """Universal neuro-symbolic AI agent for solving diverse problems."""
    
    def __init__(self, model_name: str = "gpt-4"):
        self.parser = UniversalParser()
        self.generator = UniversalGenerator(model_name)
        self.verifier = UniversalVerifier()
        self.feedback = UniversalFeedback()
        self.model_name = model_name
        
        # Configuration
        self.max_iterations = 5
        self.verbose = True
        
        # Statistics
        self.stats = {
            "problems_solved": 0,
            "total_iterations": 0,
            "total_cost": 0.0,
            "success_rate": 0.0,
            "problems_by_type": {},
            "solutions_by_type": {}
        }
    
    def solve_problem(self, problem_file: str) -> Dict[str, Any]:
        """Solve a problem specified in a file."""
        
        if not os.path.exists(problem_file):
            return {"error": f"Problem file not found: {problem_file}"}
        
        try:
            # Read and parse the problem
            with open(problem_file, 'r') as f:
                content = f.read()
            
            spec, z3_constraints, initial_hint = self.parser.parse_problem(content, problem_file)
            
            if self.verbose:
                self._print_header(spec)
            
            # Solve the problem iteratively
            result = self._solve_iteratively(spec, z3_constraints, initial_hint)
            
            # Update statistics
            self._update_stats(spec, result)
            
            return result
            
        except Exception as e:
            error_msg = f"Error solving problem: {str(e)}"
            if self.verbose:
                print(f"❌ {error_msg}")
            return {"error": error_msg}
    
    def _solve_iteratively(self, spec: UniversalProblemSpec, z3_constraints, initial_hint: str) -> Dict[str, Any]:
        """Solve the problem using iterative refinement."""
        
        hint = initial_hint
        iterations = []
        
        for iteration in range(1, self.max_iterations + 1):
            if self.verbose:
                print(f"\n🔄 === Iteration {iteration} ===")
            
            start_time = time.time()
            
            try:
                # Generate solution
                generation_result = self.generator.generate_solution(spec, hint)
                
                if self.verbose:
                    self._print_generation_result(generation_result, spec)
                
                # Verify solution
                verification_result, verification_info = self.verifier.verify_solution(
                    generation_result["solution"], spec, z3_constraints
                )
                
                iteration_data = {
                    "iteration": iteration,
                    "solution": generation_result["solution"],
                    "verification_result": verification_result,
                    "verification_info": verification_info,
                    "cost": generation_result.get("cost", 0.0),
                    "time": time.time() - start_time,
                    "model": generation_result.get("model", "unknown")
                }
                
                iterations.append(iteration_data)
                
                if verification_result == sat:
                    if self.verbose:
                        self._print_success(generation_result, spec)
                    
                    return {
                        "success": True,
                        "solution": generation_result["solution"],
                        "iterations": iterations,
                        "total_cost": sum(it["cost"] for it in iterations),
                        "total_time": sum(it["time"] for it in iterations),
                        "problem_type": spec.problem_type.value,
                        "solution_type": spec.solution_type.value,
                        "final_iteration": iteration
                    }
                else:
                    # Generate feedback for next iteration
                    hint = self.feedback.generate_feedback(
                        generation_result["solution"], spec, verification_info, iteration
                    )
                    
                    if self.verbose:
                        self._print_feedback(hint)
                        
            except Exception as e:
                error_msg = f"Error in iteration {iteration}: {str(e)}"
                if self.verbose:
                    print(f"❌ {error_msg}")
                
                iterations.append({
                    "iteration": iteration,
                    "error": error_msg,
                    "time": time.time() - start_time
                })
                
                hint = f"Previous attempt failed with error: {error_msg}. Try a different approach."
        
        # Failed to solve within max iterations
        if self.verbose:
            self._print_failure()
        
        return {
            "success": False,
            "iterations": iterations,
            "total_cost": sum(it.get("cost", 0) for it in iterations),
            "total_time": sum(it["time"] for it in iterations),
            "problem_type": spec.problem_type.value,
            "solution_type": spec.solution_type.value,
            "reason": f"Failed to solve within {self.max_iterations} iterations"
        }
    
    def _print_header(self, spec: UniversalProblemSpec):
        """Print problem header."""
        print("🧠 Universal Neuro-Symbolic AI Agent")
        print("=" * 50)
        print(f"📋 Problem: {spec.title}")
        print(f"🔬 Type: {spec.problem_type.value}")
        print(f"💡 Solution Type: {spec.solution_type.value}")
        print(f"⚡ Difficulty: {spec.difficulty}")
        print(f"🎯 Model: {self.model_name}")
        print()
        
        if spec.description:
            print("📝 Description:")
            print(spec.description)
            print()
        
        if spec.requirements:
            print("✅ Requirements:")
            for req in spec.requirements:
                print(f"  • {req}")
            print()
    
    def _print_generation_result(self, result: Dict[str, Any], spec: UniversalProblemSpec):
        """Print generation result."""
        print(f"🤖 Generated {spec.solution_type.value}:")
        
        # Format solution based on type
        solution = result["solution"]
        if spec.solution_type.value in ["python_function", "python_class"]:
            print("```python")
            print(solution)
            print("```")
        elif spec.solution_type.value == "algorithm_steps":
            print(solution)
        elif spec.solution_type.value == "mathematical_proof":
            print(solution)
        else:
            print(solution)
        
        # Show cost and model info
        if result.get("cost", 0) > 0:
            print(f"💰 API call cost: ${result['cost']:.4f}")
        
        if result.get("mock"):
            print("⚠️  Using mock implementation (set OPENAI_API_KEY for real GPT-4)")
        
        print()
    
    def _print_success(self, result: Dict[str, Any], spec: UniversalProblemSpec):
        """Print success message."""
        print("✅ Solution Verified! 🎉")
        print(f"The {spec.solution_type.value} satisfies all requirements and constraints.")
        
        if result.get("cost", 0) > 0:
            print(f"💰 Total cost: ${self.generator.total_cost:.4f}")
        
        print()
    
    def _print_feedback(self, feedback: str):
        """Print feedback."""
        print("❌ Verification failed.")
        print(feedback)
        print()
    
    def _print_failure(self):
        """Print failure message."""
        print(f"❌ Failed to solve within {self.max_iterations} iterations.")
        print("Consider:")
        print("  • Increasing max_iterations")
        print("  • Revising the problem specification")
        print("  • Using a more powerful model")
        print()
    
    def _update_stats(self, spec: UniversalProblemSpec, result: Dict[str, Any]):
        """Update agent statistics."""
        self.stats["total_iterations"] += result.get("final_iteration", self.max_iterations)
        self.stats["total_cost"] += result.get("total_cost", 0.0)
        
        problem_type = spec.problem_type.value
        solution_type = spec.solution_type.value
        
        if problem_type not in self.stats["problems_by_type"]:
            self.stats["problems_by_type"][problem_type] = {"attempted": 0, "solved": 0}
        if solution_type not in self.stats["solutions_by_type"]:
            self.stats["solutions_by_type"][solution_type] = {"attempted": 0, "solved": 0}
        
        self.stats["problems_by_type"][problem_type]["attempted"] += 1
        self.stats["solutions_by_type"][solution_type]["attempted"] += 1
        
        if result["success"]:
            self.stats["problems_solved"] += 1
            self.stats["problems_by_type"][problem_type]["solved"] += 1
            self.stats["solutions_by_type"][solution_type]["solved"] += 1
        
        # Update success rate
        total_attempted = sum(p["attempted"] for p in self.stats["problems_by_type"].values())
        if total_attempted > 0:
            self.stats["success_rate"] = self.stats["problems_solved"] / total_attempted
    
    def get_stats(self) -> Dict[str, Any]:
        """Get agent statistics."""
        return self.stats.copy()
    
    def print_stats(self):
        """Print agent statistics."""
        print("\n📊 Agent Statistics")
        print("=" * 30)
        print(f"Problems solved: {self.stats['problems_solved']}")
        print(f"Success rate: {self.stats['success_rate']:.1%}")
        print(f"Total iterations: {self.stats['total_iterations']}")
        print(f"Total cost: ${self.stats['total_cost']:.4f}")
        
        if self.stats["problems_by_type"]:
            print("\nBy problem type:")
            for ptype, data in self.stats["problems_by_type"].items():
                rate = data["solved"] / data["attempted"] if data["attempted"] > 0 else 0
                print(f"  {ptype}: {data['solved']}/{data['attempted']} ({rate:.1%})")
        
        if self.stats["solutions_by_type"]:
            print("\nBy solution type:")
            for stype, data in self.stats["solutions_by_type"].items():
                rate = data["solved"] / data["attempted"] if data["attempted"] > 0 else 0
                print(f"  {stype}: {data['solved']}/{data['attempted']} ({rate:.1%})")

def main():
    """Main entry point for the universal agent."""
    
    if len(sys.argv) < 2:
        print("🧠 Universal Neuro-Symbolic AI Agent")
        print("Usage: python universal_controller.py <problem_file> [model_name]")
        print()
        print("Available problem files:")
        problems_dir = Path("problems")
        if problems_dir.exists():
            for problem_file in problems_dir.glob("*.yaml"):
                print(f"  • {problem_file}")
        print()
        print("Models: gpt-4 (default), gpt-3.5-turbo, gpt-4-turbo")
        sys.exit(1)
    
    problem_file = sys.argv[1]
    model_name = sys.argv[2] if len(sys.argv) > 2 else "gpt-4"
    
    # Create and run the agent
    agent = UniversalNeurosymbolicAgent(model_name)
    result = agent.solve_problem(problem_file)
    
    # Print final result
    if result.get("success"):
        print("🎯 Problem solved successfully!")
    else:
        print("❌ Problem not solved.")
        if "error" in result:
            print(f"Error: {result['error']}")
    
    # Print statistics
    agent.print_stats()

if __name__ == "__main__":
    main()