# Universal Neuro-Symbolic AI Agent

A comprehensive neuro-symbolic AI system that solves diverse problems across multiple domains using GPT-4 and formal verification.

> **🚀 NEW**: Now supports universal problem solving beyond just GCD! See [UNIVERSAL_README.md](UNIVERSAL_README.md) for the full universal agent documentation.

## 🎯 Overview

This system demonstrates the integration of:
- **Neural Generation**: LLM-based code generation
- **Symbolic Verification**: Z3 SMT solver for formal correctness checking
- **Iterative Refinement**: Feedback loop for continuous improvement

## 🏗️ Architecture

```
Natural Language Spec → Z3 Constraints → LLM Generation → Verification → Feedback Loop
```

### Components

- `parser.py` - Parse specifications into Z3 constraints
- `generator.py` - LLM wrapper for code generation
- `verifier.py` - Z3-based verification engine
- `feedback.py` - Generate hints from verification results
- `controller.py` - Main orchestration logic
- `mini_swe_agent/` - Real mini-swe-agent integration

## 🚀 Quick Start

### Method 1: Automated Setup (Recommended)

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   cd mini_swe_agent && pip install -e . && cd ..
   ```

2. **Configure API (optional for real LLM):**
   ```bash
   python setup_api.py
   ```

3. **Run the system:**
   ```bash
   python controller.py examples/gcd_spec.md
   ```

### Method 2: Manual Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   cd mini_swe_agent && pip install -e . && cd ..
   ```

2. **Set OpenAI API key (optional):**
   ```bash
   export OPENAI_API_KEY="sk-your-api-key-here"
   ```

3. **Run the system:**
   ```bash
   python controller.py examples/gcd_spec.md
   ```

### Expected Output

**With API key (real LLM):**
```
🧠 Neuro-Symbolic AI Controller
📋 Specification: examples/gcd_spec.md
==================================================
✅ Parsed 6 Z3 constraints
💡 Initial hint: Ensure the returned value divides both inputs and is the greatest such divisor.

🔄 === Iteration 1 ===
🤖 Generated code:
def gcd(a: int, b: int) -> int:
    """Return greatest common divisor of positive ints using Euclid's algorithm."""
    while b:
        a, b = b, a % b
    return a
💰 API call cost: $0.0023

✅ Verified by Z3! 🎉
The generated function satisfies all constraints.
💰 Total cost: $0.0023
```

**Without API key (mock mode):**
```
🧠 Neuro-Symbolic AI Controller
📋 Specification: examples/gcd_spec.md
==================================================
✅ Parsed 6 Z3 constraints
💡 Initial hint: Ensure the returned value divides both inputs and is the greatest such divisor.

🔄 === Iteration 1 ===
🤖 Generated code:
def gcd(a: int, b: int) -> int:
    """Return greatest common divisor of positive ints using Euclid's algorithm."""
    while b:
        a, b = b, a % b
    return a
⚠️  Using mock implementation (set OPENAI_API_KEY for real LLM)

✅ Verified by Z3! 🎉
The generated function satisfies all constraints.
```

## 📁 Project Structure

```
neurosymbolic/
├── controller.py           # Main orchestration
├── parser.py              # Spec → Z3 constraints  
├── generator.py           # Real LLM integration via mini-swe-agent
├── verifier.py            # Z3 verification
├── feedback.py            # Hint generation
├── setup_api.py           # API key configuration
├── demo.py               # Demonstration script
├── requirements.txt       # Dependencies
├── mini_swe_agent/        # Real mini-swe-agent (git submodule)
└── examples/
    └── gcd_spec.md       # Sample specification
```

## 🔧 Current Limitations

- **Single Task**: Only supports GCD function generation
- **Simplified Verification**: Uses concrete test cases rather than full symbolic execution
- **API Dependency**: Requires OpenAI API key for real LLM (falls back to mock)

## 🛠️ Extension Points

1. **Parser**: Add support for more mathematical functions
2. **Verification**: Implement full symbolic execution
3. **Model Selection**: Support different LLM providers via LiteLLM
4. **Constraints**: Support more complex specifications

## 📝 Example Usage

Create a specification file like `examples/gcd_spec.md`:

```markdown
# GCD Function Specification

Write a function `gcd(a, b)` that returns the greatest common divisor of two positive integers.

## Requirements:
- Input: Two positive integers a and b
- Output: The greatest common divisor of a and b
- The function should use Euclid's algorithm
```

Then run:
```bash
python controller.py examples/gcd_spec.md
```

## 🔑 API Configuration

### OpenAI API Key Setup

1. **Get an API key**: Visit [OpenAI API Keys](https://platform.openai.com/api-keys)
2. **Configure using setup script**:
   ```bash
   python setup_api.py
   ```
3. **Or set manually**:
   ```bash
   export OPENAI_API_KEY="sk-your-api-key-here"
   ```

### Supported Models

- `gpt-3.5-turbo` (default, cost-effective)
- `gpt-4` (higher quality, more expensive)
- `gpt-4-turbo`
- Any model supported by [LiteLLM](https://litellm.ai/)

### Environment Variables

- `OPENAI_API_KEY`: Your OpenAI API key
- `OPENAI_MODEL`: Model to use (default: gpt-3.5-turbo)
- `MSWEA_SILENT_STARTUP`: Set to "1" to suppress mini-swe-agent startup message

## 🎓 Educational Value

This project demonstrates:
- **Formal Methods**: Z3 SMT solver usage
- **AI Integration**: LLM + symbolic reasoning
- **Iterative Refinement**: Feedback-driven improvement
- **Software Verification**: Correctness checking

Perfect for learning about the intersection of AI and formal methods!