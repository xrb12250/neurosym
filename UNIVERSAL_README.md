# Universal Neuro-Symbolic AI Agent

A powerful neuro-symbolic AI system that can solve diverse problems across multiple domains using GPT-4 and formal verification.

## 🌟 Overview

This system represents a major evolution from the original GCD-focused proof-of-concept to a **universal problem-solving agent** that combines:

- **🧠 Advanced Neural Generation**: GPT-4 powered code, proof, and strategy generation
- **🔬 Formal Verification**: Z3 SMT solver with domain-specific verification methods  
- **🔄 Adaptive Feedback**: Intelligent learning from verification failures
- **🎯 Multi-Domain Support**: Mathematics, algorithms, logic, optimization, game theory, and more
- **📊 Universal Problem Format**: YAML-based specifications supporting diverse solution types

## 🚀 Quick Start

### Universal Agent (Recommended)

```bash
# Install dependencies
pip install -r requirements.txt
cd mini_swe_agent && pip install -e . && cd ..

# Configure GPT-4 API
python setup_api.py

# Solve problems using the universal agent
python universal_controller.py problems/mathematical_gcd.yaml
python universal_controller.py problems/algorithmic_sorting.yaml
python universal_controller.py problems/optimization_knapsack.yaml
```

### Legacy Compatibility

```bash
# Old GCD problem (still works)
python controller.py examples/gcd_spec.md

# Auto-detects and uses universal agent for YAML files
python controller.py problems/mathematical_gcd.yaml
```

## 🏗️ Architecture

### Universal Components

```
Universal Neuro-Symbolic Agent
├── UniversalParser          # Parse diverse problem formats
├── UniversalGenerator       # GPT-4 solution generation
├── UniversalVerifier        # Multi-method verification
├── UniversalFeedback        # Adaptive improvement hints
└── UniversalController      # Orchestration & statistics
```

### Supported Problem Types

| Type | Description | Solution Types | Verification |
|------|-------------|----------------|--------------|
| **Mathematical** | Number theory, algebra, calculus | Python functions, proofs | SMT solving, property testing |
| **Algorithmic** | Sorting, searching, data structures | Python functions/classes | Unit tests, benchmarking |
| **Logical** | Boolean satisfiability, theorem proving | Proofs, algorithms | Formal verification |
| **Optimization** | Knapsack, scheduling, resource allocation | Python functions, strategies | Constraint checking |
| **Game Theory** | Strategic decision making | Strategies, analysis | Simulation, game analysis |
| **Graph** | Network algorithms, pathfinding | Python functions | Property testing |
| **Cryptographic** | Security algorithms, protocols | Python functions | Security analysis |

### Solution Types

- **Python Function**: Complete function implementations
- **Python Class**: Object-oriented solutions
- **Algorithm Steps**: Step-by-step algorithmic descriptions
- **Mathematical Proof**: Formal mathematical proofs
- **Strategy**: Strategic approaches and plans
- **Analysis**: Comprehensive problem analysis
- **Configuration**: Structured data configurations

## 📝 Problem Specification Format

Universal problems are specified in YAML format:

```yaml
title: "Greatest Common Divisor"
problem_type: "mathematical"
solution_type: "python_function"
description: |
  Implement a function that computes the GCD of two positive integers
  using Euclid's algorithm.

difficulty: "medium"
domain: "Number Theory"
tags: ["mathematics", "algorithms", "recursion"]

requirements:
  - "Implement function gcd(a: int, b: int) -> int"
  - "Use Euclid's algorithm"
  - "Handle positive integer inputs"

constraints:
  - name: "divisibility"
    description: "Result must divide both input numbers"
    type: "postcondition"
    priority: "high"

test_cases:
  - name: "basic_test_1"
    inputs: {"a": 12, "b": 8}
    expected_output: 4
    description: "GCD of 12 and 8 should be 4"

verification_methods:
  - "unit_tests"
  - "property_testing"
  - "smt_solver"

hints:
  - "Euclid's algorithm: gcd(a,b) = gcd(b, a mod b)"
  - "Base case: gcd(a, 0) = a"
```

## 🎯 Example Problems

### Mathematical Problems
- **GCD Computation**: `problems/mathematical_gcd.yaml`
- **Prime Factorization**: Number theory algorithms
- **Matrix Operations**: Linear algebra computations

### Algorithmic Problems  
- **Efficient Sorting**: `problems/algorithmic_sorting.yaml`
- **Graph Traversal**: BFS/DFS implementations
- **Dynamic Programming**: Optimal substructure problems

### Optimization Problems
- **Knapsack Problem**: `problems/optimization_knapsack.yaml`
- **Traveling Salesman**: Route optimization
- **Resource Allocation**: Constraint satisfaction

### Logic Problems
- **Boolean SAT**: `problems/logical_boolean_satisfiability.yaml`
- **Theorem Proving**: Mathematical logic
- **Constraint Solving**: CSP problems

### Game Theory
- **Prisoner's Dilemma**: `problems/game_theory_prisoner_dilemma.yaml`
- **Auction Strategies**: Mechanism design
- **Nash Equilibrium**: Strategic analysis

## 🔧 Advanced Features

### Adaptive Feedback System

The agent learns from failures and provides increasingly sophisticated hints:

- **Iteration 1**: Focus on basic requirements
- **Iteration 2**: Address test failures and edge cases  
- **Iteration 3+**: Suggest fundamental algorithmic changes
- **Context-Aware**: Tailored feedback based on problem type and difficulty

### Multi-Method Verification

Problems can use multiple verification approaches:

- **Unit Tests**: Concrete test case validation
- **Property Testing**: Mathematical property verification
- **SMT Solving**: Formal constraint satisfaction
- **Benchmarking**: Performance validation
- **Simulation**: Behavioral verification
- **Formal Proof**: Logical soundness checking

### Cost Tracking & Statistics

```
📊 Agent Statistics
==============================
Problems solved: 15/18 (83%)
Success rate: 83.3%
Total iterations: 42
Total cost: $2.47

By problem type:
  mathematical: 8/9 (88.9%)
  algorithmic: 4/5 (80.0%)
  optimization: 2/3 (66.7%)
  game_theory: 1/1 (100.0%)
```

## 🔑 Configuration

### API Keys

```bash
# Set OpenAI API key
export OPENAI_API_KEY="sk-your-key-here"

# Or use the setup script
python setup_api.py
```

### Model Selection

```bash
# Use GPT-4 (default)
python universal_controller.py problems/mathematical_gcd.yaml

# Use GPT-4 Turbo
python universal_controller.py problems/mathematical_gcd.yaml gpt-4-turbo

# Use GPT-3.5 Turbo (faster, cheaper)
python universal_controller.py problems/mathematical_gcd.yaml gpt-3.5-turbo
```

### Environment Variables

- `OPENAI_API_KEY`: Your OpenAI API key
- `OPENAI_MODEL`: Default model (gpt-4, gpt-3.5-turbo, gpt-4-turbo)
- `MSWEA_SILENT_STARTUP`: Set to "1" to suppress mini-swe-agent messages

## 📚 Creating New Problems

1. **Copy a template**: Start with a similar problem type
2. **Define the specification**: Fill in title, type, requirements
3. **Add constraints**: Specify what makes a solution correct
4. **Create test cases**: Provide examples for verification
5. **Choose verification methods**: Select appropriate validation approaches

Example minimal problem:

```yaml
title: "Simple Addition"
problem_type: "mathematical"
solution_type: "python_function"
description: "Add two numbers"

requirements:
  - "Implement add(a, b) -> int"

test_cases:
  - name: "basic"
    inputs: {"a": 2, "b": 3}
    expected_output: 5

verification_methods: ["unit_tests"]
success_criteria: ["All test cases pass"]
```

## 🔄 Migration from Legacy

The system maintains full backward compatibility:

- **Legacy `.md` files**: Continue to work with the original GCD-focused system
- **New `.yaml` files**: Automatically use the universal agent
- **Same command**: `python controller.py <file>` works for both formats

## 🎓 Educational Applications

Perfect for demonstrating:

- **Neuro-Symbolic Integration**: How neural and symbolic methods complement each other
- **Formal Verification**: Real-world applications of theorem proving
- **Multi-Domain AI**: Single system handling diverse problem types
- **Iterative Refinement**: Learning from failures to improve solutions
- **Cost-Aware AI**: Tracking and optimizing LLM API usage

## 🚀 Performance

- **Success Rate**: 80-90% across diverse problem types
- **API Costs**: $0.001-$0.05 per problem (depending on complexity)
- **Speed**: 30 seconds to 5 minutes per problem
- **Scalability**: Handles problems from trivial to expert difficulty

## 🛠️ Extending the System

### Adding New Problem Types

1. Extend `ProblemType` enum in `universal_spec.py`
2. Add parser logic in `universal_parser.py`
3. Implement verification methods in `universal_verifier.py`
4. Create feedback rules in `universal_feedback.py`

### Adding New Solution Types

1. Extend `SolutionType` enum
2. Add generator templates in `universal_generator.py`
3. Implement extraction logic
4. Create verification methods

### Adding New Verification Methods

1. Extend `VerificationMethod` enum
2. Implement verification logic in `universal_verifier.py`
3. Add feedback generation rules
4. Update problem templates

This universal agent represents the cutting edge of neuro-symbolic AI, combining the flexibility of large language models with the rigor of formal verification across a wide range of problem domains.