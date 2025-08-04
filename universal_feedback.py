"""Universal Adaptive Feedback System for Neuro-Symbolic AI Agent."""

from __future__ import annotations
import json
from typing import Dict, List, Any, Optional, Union
from enum import Enum
from dataclasses import dataclass

from universal_spec import UniversalProblemSpec, ProblemType, SolutionType, VerificationMethod

class FeedbackType(Enum):
    """Types of feedback that can be generated."""
    CORRECTNESS = "correctness"
    EFFICIENCY = "efficiency"
    STYLE = "style"
    COMPLETENESS = "completeness"
    CONSTRAINT_VIOLATION = "constraint_violation"
    TEST_FAILURE = "test_failure"
    LOGICAL_ERROR = "logical_error"
    IMPLEMENTATION_ISSUE = "implementation_issue"

@dataclass
class FeedbackItem:
    """Individual feedback item."""
    type: FeedbackType
    severity: str  # "critical", "major", "minor", "suggestion"
    message: str
    suggestion: Optional[str] = None
    example: Optional[str] = None
    priority: int = 1  # 1-5, higher is more important

class UniversalFeedback:
    """Universal adaptive feedback system for different problem types and solution formats."""
    
    def __init__(self):
        self.feedback_generators = {
            SolutionType.PYTHON_FUNCTION: self._generate_function_feedback,
            SolutionType.PYTHON_CLASS: self._generate_class_feedback,
            SolutionType.ALGORITHM_STEPS: self._generate_algorithm_feedback,
            SolutionType.MATHEMATICAL_PROOF: self._generate_proof_feedback,
            SolutionType.STRATEGY: self._generate_strategy_feedback,
            SolutionType.ANALYSIS: self._generate_analysis_feedback,
            SolutionType.CONFIGURATION: self._generate_config_feedback
        }
        
        # Track feedback history for learning
        self.feedback_history = []
    
    def generate_feedback(self, solution: str, spec: UniversalProblemSpec, 
                         verification_results: Union[Dict, List, str], 
                         iteration: int = 1) -> str:
        """Generate adaptive feedback based on verification results and problem context."""
        
        feedback_items = []
        
        # Generate feedback based on solution type
        generator = self.feedback_generators.get(spec.solution_type, self._generate_generic_feedback)
        type_specific_feedback = generator(solution, spec, verification_results, iteration)
        feedback_items.extend(type_specific_feedback)
        
        # Generate verification-specific feedback
        verification_feedback = self._generate_verification_feedback(verification_results, spec, iteration)
        feedback_items.extend(verification_feedback)
        
        # Generate adaptive feedback based on iteration
        adaptive_feedback = self._generate_adaptive_feedback(spec, iteration, verification_results)
        feedback_items.extend(adaptive_feedback)
        
        # Sort by priority and format
        feedback_items.sort(key=lambda x: (-x.priority, x.severity))
        
        # Store in history
        self.feedback_history.append({
            "problem": spec.title,
            "iteration": iteration,
            "feedback_items": feedback_items,
            "verification_results": verification_results
        })
        
        return self._format_feedback(feedback_items, spec, iteration)
    
    def _generate_function_feedback(self, solution: str, spec: UniversalProblemSpec, 
                                   verification_results: Any, iteration: int) -> List[FeedbackItem]:
        """Generate feedback for Python function solutions."""
        
        feedback = []
        
        # Check for common Python function issues
        if "def " not in solution:
            feedback.append(FeedbackItem(
                type=FeedbackType.IMPLEMENTATION_ISSUE,
                severity="critical",
                message="Solution must contain a function definition",
                suggestion="Start with 'def function_name(parameters):'",
                priority=5
            ))
        
        # Check for proper docstring
        if '"""' not in solution and "'''" not in solution:
            feedback.append(FeedbackItem(
                type=FeedbackType.STYLE,
                severity="minor",
                message="Function should include a docstring",
                suggestion="Add a docstring explaining what the function does",
                example='"""Brief description of the function."""',
                priority=2
            ))
        
        # Check for return statement
        if "return" not in solution:
            feedback.append(FeedbackItem(
                type=FeedbackType.IMPLEMENTATION_ISSUE,
                severity="major",
                message="Function should have a return statement",
                suggestion="Add 'return result' at the end of your function",
                priority=4
            ))
        
        # Problem-specific feedback
        if spec.problem_type == ProblemType.MATHEMATICAL:
            feedback.extend(self._generate_math_function_feedback(solution, spec))
        elif spec.problem_type == ProblemType.ALGORITHMIC:
            feedback.extend(self._generate_algo_function_feedback(solution, spec))
        
        return feedback
    
    def _generate_class_feedback(self, solution: str, spec: UniversalProblemSpec, 
                                verification_results: Any, iteration: int) -> List[FeedbackItem]:
        """Generate feedback for Python class solutions."""
        
        feedback = []
        
        if "class " not in solution:
            feedback.append(FeedbackItem(
                type=FeedbackType.IMPLEMENTATION_ISSUE,
                severity="critical",
                message="Solution must contain a class definition",
                suggestion="Start with 'class ClassName:'",
                priority=5
            ))
        
        if "__init__" not in solution:
            feedback.append(FeedbackItem(
                type=FeedbackType.IMPLEMENTATION_ISSUE,
                severity="major",
                message="Class should have an __init__ method",
                suggestion="Add an __init__ method to initialize the class",
                priority=4
            ))
        
        return feedback
    
    def _generate_algorithm_feedback(self, solution: str, spec: UniversalProblemSpec, 
                                   verification_results: Any, iteration: int) -> List[FeedbackItem]:
        """Generate feedback for algorithm step solutions."""
        
        feedback = []
        
        # Check for numbered steps
        import re
        steps = re.findall(r'\d+\.\s*([^\n]+)', solution)
        
        if len(steps) < 3:
            feedback.append(FeedbackItem(
                type=FeedbackType.COMPLETENESS,
                severity="major",
                message="Algorithm should have multiple clear steps",
                suggestion="Break down the solution into numbered steps (1. 2. 3. etc.)",
                priority=4
            ))
        
        # Check for complexity analysis
        if "complexity" not in solution.lower():
            feedback.append(FeedbackItem(
                type=FeedbackType.COMPLETENESS,
                severity="minor",
                message="Consider including complexity analysis",
                suggestion="Add time and space complexity analysis",
                priority=2
            ))
        
        return feedback
    
    def _generate_proof_feedback(self, solution: str, spec: UniversalProblemSpec, 
                                verification_results: Any, iteration: int) -> List[FeedbackItem]:
        """Generate feedback for mathematical proof solutions."""
        
        feedback = []
        
        # Check proof structure
        proof_keywords = ["given", "to prove", "proof", "assume", "therefore", "qed"]
        found_keywords = [kw for kw in proof_keywords if kw in solution.lower()]
        
        if len(found_keywords) < 3:
            feedback.append(FeedbackItem(
                type=FeedbackType.LOGICAL_ERROR,
                severity="major",
                message="Proof lacks proper mathematical structure",
                suggestion="Include: Given, To Prove, Proof steps, and QED",
                priority=4
            ))
        
        # Check for logical connectors
        logical_words = ["therefore", "thus", "hence", "because", "since", "implies"]
        if not any(word in solution.lower() for word in logical_words):
            feedback.append(FeedbackItem(
                type=FeedbackType.LOGICAL_ERROR,
                severity="minor",
                message="Proof could use more logical connectors",
                suggestion="Use words like 'therefore', 'thus', 'hence' to show logical flow",
                priority=2
            ))
        
        return feedback
    
    def _generate_strategy_feedback(self, solution: str, spec: UniversalProblemSpec, 
                                  verification_results: Any, iteration: int) -> List[FeedbackItem]:
        """Generate feedback for strategy solutions."""
        
        feedback = []
        
        # Check for strategic elements
        strategy_keywords = ["plan", "approach", "strategy", "objective", "goal", "tactic"]
        if not any(word in solution.lower() for word in strategy_keywords):
            feedback.append(FeedbackItem(
                type=FeedbackType.COMPLETENESS,
                severity="major",
                message="Strategy should clearly state objectives and approaches",
                suggestion="Include clear strategic objectives and tactical approaches",
                priority=4
            ))
        
        return feedback
    
    def _generate_analysis_feedback(self, solution: str, spec: UniversalProblemSpec, 
                                  verification_results: Any, iteration: int) -> List[FeedbackItem]:
        """Generate feedback for analysis solutions."""
        
        feedback = []
        
        # Check for analytical structure
        analysis_keywords = ["analysis", "finding", "conclusion", "insight", "observation"]
        if not any(word in solution.lower() for word in analysis_keywords):
            feedback.append(FeedbackItem(
                type=FeedbackType.COMPLETENESS,
                severity="major",
                message="Analysis should include clear findings and conclusions",
                suggestion="Structure your analysis with findings, insights, and conclusions",
                priority=4
            ))
        
        return feedback
    
    def _generate_config_feedback(self, solution: str, spec: UniversalProblemSpec, 
                                 verification_results: Any, iteration: int) -> List[FeedbackItem]:
        """Generate feedback for configuration solutions."""
        
        feedback = []
        
        # Check for valid configuration format
        try:
            json.loads(solution)
        except:
            try:
                import yaml
                yaml.safe_load(solution)
            except:
                feedback.append(FeedbackItem(
                    type=FeedbackType.IMPLEMENTATION_ISSUE,
                    severity="major",
                    message="Configuration should be in valid JSON or YAML format",
                    suggestion="Ensure proper JSON or YAML syntax",
                    priority=4
                ))
        
        return feedback
    
    def _generate_generic_feedback(self, solution: str, spec: UniversalProblemSpec, 
                                  verification_results: Any, iteration: int) -> List[FeedbackItem]:
        """Generate generic feedback for unknown solution types."""
        
        feedback = []
        
        if len(solution.strip()) < 20:
            feedback.append(FeedbackItem(
                type=FeedbackType.COMPLETENESS,
                severity="major",
                message="Solution appears too short or incomplete",
                suggestion="Provide a more detailed solution",
                priority=4
            ))
        
        return feedback
    
    def _generate_verification_feedback(self, verification_results: Any, 
                                      spec: UniversalProblemSpec, iteration: int) -> List[FeedbackItem]:
        """Generate feedback based on verification results."""
        
        feedback = []
        
        if isinstance(verification_results, list):
            # Handle failure cases
            for failure in verification_results:
                if isinstance(failure, dict):
                    if "method" in failure and "info" in failure:
                        feedback.append(FeedbackItem(
                            type=FeedbackType.TEST_FAILURE,
                            severity="major",
                            message=f"Verification failed: {failure['method']}",
                            suggestion=f"Address: {failure['info']}",
                            priority=4
                        ))
                    elif "counterexample" in failure:
                        ce = failure["counterexample"]
                        feedback.append(FeedbackItem(
                            type=FeedbackType.CORRECTNESS,
                            severity="critical",
                            message=f"Counterexample found",
                            suggestion=f"Fix case where input {ce} produces incorrect output",
                            priority=5
                        ))
        
        elif isinstance(verification_results, dict):
            # Handle detailed verification results
            for method, result in verification_results.items():
                if isinstance(result, dict) and not result.get("success", True):
                    feedback.append(FeedbackItem(
                        type=FeedbackType.TEST_FAILURE,
                        severity="major",
                        message=f"{method} verification failed",
                        suggestion="Review the implementation for correctness",
                        priority=4
                    ))
        
        return feedback
    
    def _generate_adaptive_feedback(self, spec: UniversalProblemSpec, iteration: int, 
                                   verification_results: Any) -> List[FeedbackItem]:
        """Generate adaptive feedback based on iteration and history."""
        
        feedback = []
        
        # Iteration-specific guidance
        if iteration == 1:
            feedback.append(FeedbackItem(
                type=FeedbackType.IMPLEMENTATION_ISSUE,
                severity="minor",
                message="First attempt - focus on meeting basic requirements",
                suggestion="Ensure your solution addresses all stated requirements",
                priority=2
            ))
        elif iteration == 2:
            feedback.append(FeedbackItem(
                type=FeedbackType.CORRECTNESS,
                severity="minor",
                message="Second attempt - refine based on test failures",
                suggestion="Pay special attention to edge cases and constraint violations",
                priority=2
            ))
        elif iteration >= 3:
            feedback.append(FeedbackItem(
                type=FeedbackType.IMPLEMENTATION_ISSUE,
                severity="minor",
                message="Multiple attempts - consider a different approach",
                suggestion="Try a fundamentally different algorithm or strategy",
                priority=3
            ))
        
        # Problem difficulty adaptive feedback
        if spec.difficulty == "hard" or spec.difficulty == "expert":
            feedback.append(FeedbackItem(
                type=FeedbackType.IMPLEMENTATION_ISSUE,
                severity="minor",
                message="This is a challenging problem",
                suggestion="Break it down into smaller subproblems and solve step by step",
                priority=2
            ))
        
        return feedback
    
    def _generate_math_function_feedback(self, solution: str, spec: UniversalProblemSpec) -> List[FeedbackItem]:
        """Generate feedback specific to mathematical functions."""
        
        feedback = []
        
        # Check for edge case handling
        if "if" not in solution and spec.difficulty != "easy":
            feedback.append(FeedbackItem(
                type=FeedbackType.COMPLETENESS,
                severity="minor",
                message="Consider edge case handling",
                suggestion="Add conditions to handle special cases (e.g., zero, negative numbers)",
                priority=2
            ))
        
        return feedback
    
    def _generate_algo_function_feedback(self, solution: str, spec: UniversalProblemSpec) -> List[FeedbackItem]:
        """Generate feedback specific to algorithmic functions."""
        
        feedback = []
        
        # Check for efficiency considerations
        if "for" in solution and "for" in solution.count("for") > 1:
            feedback.append(FeedbackItem(
                type=FeedbackType.EFFICIENCY,
                severity="minor",
                message="Multiple loops detected",
                suggestion="Consider if the algorithm can be optimized to reduce time complexity",
                priority=2
            ))
        
        return feedback
    
    def _format_feedback(self, feedback_items: List[FeedbackItem], 
                        spec: UniversalProblemSpec, iteration: int) -> str:
        """Format feedback items into a readable string."""
        
        if not feedback_items:
            return "Solution looks good! All verifications passed."
        
        # Group by severity
        critical = [f for f in feedback_items if f.severity == "critical"]
        major = [f for f in feedback_items if f.severity == "major"]
        minor = [f for f in feedback_items if f.severity == "minor"]
        suggestions = [f for f in feedback_items if f.severity == "suggestion"]
        
        feedback_lines = []
        
        if iteration > 1:
            feedback_lines.append(f"🔄 Iteration {iteration} Feedback:")
        else:
            feedback_lines.append("🔍 Solution Analysis:")
        
        # Critical issues first
        if critical:
            feedback_lines.append("\n🚨 Critical Issues:")
            for item in critical:
                feedback_lines.append(f"  • {item.message}")
                if item.suggestion:
                    feedback_lines.append(f"    💡 {item.suggestion}")
        
        # Major issues
        if major:
            feedback_lines.append("\n⚠️  Major Issues:")
            for item in major:
                feedback_lines.append(f"  • {item.message}")
                if item.suggestion:
                    feedback_lines.append(f"    💡 {item.suggestion}")
        
        # Minor issues and suggestions
        if minor or suggestions:
            feedback_lines.append("\n💡 Improvements:")
            for item in minor + suggestions:
                feedback_lines.append(f"  • {item.message}")
                if item.suggestion:
                    feedback_lines.append(f"    → {item.suggestion}")
                if item.example:
                    feedback_lines.append(f"    Example: {item.example}")
        
        # Add problem-specific guidance
        if spec.problem_type in [ProblemType.MATHEMATICAL, ProblemType.ALGORITHMIC]:
            feedback_lines.append(f"\n🎯 Focus for {spec.problem_type.value} problems:")
            feedback_lines.append("  • Ensure correctness with edge cases")
            feedback_lines.append("  • Consider time and space complexity")
            feedback_lines.append("  • Test with the provided examples")
        
        return "\n".join(feedback_lines)

# Legacy function for backward compatibility
def hint(z3_out: Union[List, Dict, str]) -> str:
    """Legacy function for backward compatibility."""
    
    feedback_system = UniversalFeedback()
    
    # Create a mock spec for legacy compatibility
    from universal_spec import create_mathematical_problem, Constraint, TestCase
    
    constraints = [Constraint("correctness", "Function should be correct", "property")]
    test_cases = [TestCase("test1", {"a": 12, "b": 8}, 4)]
    
    spec = create_mathematical_problem(
        "Greatest Common Divisor",
        "Compute GCD of two integers",
        "gcd",
        constraints,
        test_cases
    )
    
    # Generate feedback based on the z3_out format
    if isinstance(z3_out, list) and len(z3_out) > 0:
        if isinstance(z3_out[0], dict) and "counterexample" in str(z3_out[0]):
            return "Function produces incorrect results for some test cases. Check your algorithm implementation."
        else:
            return "Verification failed. Please review your implementation for correctness."
    elif isinstance(z3_out, str):
        return f"Error: {z3_out}. Please fix the implementation."
    else:
        return "The function doesn't satisfy all constraints. Review the requirements and test cases."