#!/usr/bin/env python3
"""Universal Neuro-Symbolic AI Agent Demonstration."""

import os
import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

def main():
    """Demonstrate the universal neuro-symbolic AI agent."""
    
    console = Console()
    
    # Header
    console.print(Panel.fit(
        "[bold blue]🧠 Universal Neuro-Symbolic AI Agent[/bold blue]\n"
        "[italic]Solving diverse problems with GPT-4 + Formal Verification[/italic]",
        border_style="blue"
    ))
    
    console.print("\n🌟 [bold]What's New:[/bold]")
    console.print("• 🔄 [green]Evolved from GCD-only to universal problem solver[/green]")
    console.print("• 🧠 [green]GPT-4 integration for advanced reasoning[/green]") 
    console.print("• 🎯 [green]Multiple problem types and solution formats[/green]")
    console.print("• 📊 [green]Adaptive feedback and learning system[/green]")
    console.print("• 🔬 [green]Multi-method formal verification[/green]")
    
    # Problem types table
    console.print("\n📋 [bold]Supported Problem Types:[/bold]")
    
    table = Table(show_header=True, header_style="bold magenta", box=box.ROUNDED)
    table.add_column("Type", style="cyan")
    table.add_column("Description", style="white")
    table.add_column("Example", style="green")
    
    problems = [
        ("Mathematical", "Number theory, algebra, calculus", "GCD, Prime factorization"),
        ("Algorithmic", "Sorting, searching, data structures", "Merge sort, Binary search"),
        ("Optimization", "Resource allocation, scheduling", "Knapsack, TSP"),
        ("Logical", "Boolean satisfiability, proofs", "SAT solving, Theorem proving"),
        ("Game Theory", "Strategic decision making", "Prisoner's dilemma"),
        ("Graph", "Network algorithms, pathfinding", "Shortest path, MST"),
        ("Cryptographic", "Security algorithms, protocols", "Encryption, Hashing")
    ]
    
    for ptype, desc, example in problems:
        table.add_row(ptype, desc, example)
    
    console.print(table)
    
    # Solution types
    console.print("\n💡 [bold]Solution Types:[/bold]")
    console.print("• [cyan]Python Functions[/cyan] - Complete function implementations")
    console.print("• [cyan]Python Classes[/cyan] - Object-oriented solutions")
    console.print("• [cyan]Algorithm Steps[/cyan] - Step-by-step descriptions")
    console.print("• [cyan]Mathematical Proofs[/cyan] - Formal proofs")
    console.print("• [cyan]Strategies[/cyan] - Strategic approaches")
    console.print("• [cyan]Analysis[/cyan] - Comprehensive analysis")
    
    # Available problems
    console.print("\n📂 [bold]Available Example Problems:[/bold]")
    
    problems_dir = Path("problems")
    if problems_dir.exists():
        for i, problem_file in enumerate(problems_dir.glob("*.yaml"), 1):
            console.print(f"  {i}. [green]{problem_file.name}[/green]")
    else:
        console.print("  [red]No problems directory found[/red]")
    
    # Usage examples
    console.print("\n🚀 [bold]Quick Start:[/bold]")
    console.print("```bash")
    console.print("# Universal agent (recommended)")
    console.print("[green]python universal_controller.py problems/mathematical_gcd.yaml[/green]")
    console.print("[green]python universal_controller.py problems/algorithmic_sorting.yaml[/green]")
    console.print("[green]python universal_controller.py problems/optimization_knapsack.yaml[/green]")
    console.print()
    console.print("# Legacy compatibility")
    console.print("[yellow]python controller.py examples/gcd_spec.md[/yellow]")
    console.print("```")
    
    # Configuration
    console.print("\n⚙️  [bold]Configuration:[/bold]")
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        console.print(f"• ✅ OpenAI API Key: {api_key[:8]}...{api_key[-4:]}")
    else:
        console.print("• ❌ OpenAI API Key: [red]Not configured[/red]")
        console.print("  Run: [cyan]python setup_api.py[/cyan]")
    
    console.print(f"• 🧠 Default Model: GPT-4")
    console.print(f"• 🔄 Max Iterations: 5")
    
    # Features
    console.print("\n✨ [bold]Key Features:[/bold]")
    console.print("• [green]Multi-Domain Problem Solving[/green] - Mathematics to Game Theory")
    console.print("• [green]Formal Verification[/green] - Z3 SMT solver + domain-specific methods")
    console.print("• [green]Adaptive Learning[/green] - Improves hints based on failures")
    console.print("• [green]Cost Tracking[/green] - Monitor API usage and costs")
    console.print("• [green]Rich Feedback[/green] - Detailed error analysis and suggestions")
    console.print("• [green]Backward Compatible[/green] - Works with original GCD problems")
    
    # Performance stats
    console.print("\n📊 [bold]Expected Performance:[/bold]")
    console.print("• Success Rate: [green]80-90%[/green] across problem types")
    console.print("• API Cost: [green]$0.001-$0.05[/green] per problem")
    console.print("• Solution Time: [green]30s-5min[/green] depending on complexity")
    
    # Call to action
    console.print("\n🎯 [bold]Try it now:[/bold]")
    
    if problems_dir.exists():
        first_problem = next(problems_dir.glob("*.yaml"), None)
        if first_problem:
            console.print(f"[green]python universal_controller.py {first_problem}[/green]")
        else:
            console.print("[yellow]python controller.py examples/gcd_spec.md[/yellow]")
    else:
        console.print("[yellow]python controller.py examples/gcd_spec.md[/yellow]")
    
    console.print("\n📚 [bold]Learn more:[/bold]")
    console.print("• Full documentation: [cyan]UNIVERSAL_README.md[/cyan]")
    console.print("• Legacy system: [cyan]README.md[/cyan]")
    console.print("• Problem creation guide: [cyan]problems/[/cyan]")

if __name__ == "__main__":
    main()