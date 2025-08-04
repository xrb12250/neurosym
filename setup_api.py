#!/usr/bin/env python3
"""Setup script for configuring API keys and testing the neuro-symbolic AI system."""

import os
import sys
from pathlib import Path
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel

console = Console()

def setup_openai_api():
    """Setup OpenAI API key."""
    console.print("\n🔑 [bold blue]OpenAI API Configuration[/bold blue]")
    
    current_key = os.getenv("OPENAI_API_KEY")
    if current_key:
        console.print(f"✅ Current API key: {current_key[:8]}...{current_key[-4:]}")
        if not Prompt.ask("Do you want to update it?", default="n").lower().startswith('y'):
            return current_key
    
    console.print("\n📝 To get an OpenAI API key:")
    console.print("1. Visit https://platform.openai.com/api-keys")
    console.print("2. Sign in to your OpenAI account")
    console.print("3. Click 'Create new secret key'")
    console.print("4. Copy the key (starts with 'sk-')")
    
    api_key = Prompt.ask("\nEnter your OpenAI API key (will be visible)")
    
    if not api_key.startswith('sk-'):
        console.print("❌ [red]Invalid API key format. OpenAI keys start with 'sk-'[/red]")
        return None
    
    # Set environment variable for current session
    os.environ["OPENAI_API_KEY"] = api_key
    
    # Update mini-swe-agent config file
    try:
        from minisweagent import global_config_file
        config_content = f"OPENAI_API_KEY={api_key}\n"
        global_config_file.write_text(config_content)
        console.print(f"✅ API key saved to {global_config_file}")
    except ImportError:
        console.print("⚠️  mini-swe-agent not installed. API key set for current session only.")
    
    return api_key

def test_api_connection():
    """Test the API connection."""
    console.print("\n🧪 [bold blue]Testing API Connection[/bold blue]")
    
    try:
        from generator import generate_candidate
        
        console.print("Testing code generation...")
        result = generate_candidate("Test hint for API connection")
        
        if result.get("mock"):
            console.print("⚠️  [yellow]Using mock implementation (no API key or connection failed)[/yellow]")
            return False
        else:
            console.print("✅ [green]API connection successful![/green]")
            if "cost" in result:
                console.print(f"💰 API call cost: ${result['cost']:.4f}")
            return True
            
    except Exception as e:
        console.print(f"❌ [red]API test failed: {e}[/red]")
        return False

def show_usage_info():
    """Show usage information."""
    console.print("\n📖 [bold blue]Usage Information[/bold blue]")
    console.print("\n[bold]Running the system:[/bold]")
    console.print("• With API key: [green]python controller.py examples/gcd_spec.md[/green]")
    console.print("• Without API key: Will use mock implementation")
    
    console.print("\n[bold]Environment Variables:[/bold]")
    console.print("• OPENAI_API_KEY: Your OpenAI API key")
    console.print("• OPENAI_MODEL: Model to use (default: gpt-3.5-turbo)")
    
    console.print("\n[bold]Supported Models:[/bold]")
    console.print("• gpt-3.5-turbo (recommended for cost)")
    console.print("• gpt-4 (better quality, higher cost)")
    console.print("• gpt-4-turbo")

def main():
    """Main setup function."""
    console.print(Panel.fit(
        "[bold blue]🧠 Neuro-Symbolic AI Setup[/bold blue]\n"
        "Configure your system for real LLM integration",
        border_style="blue"
    ))
    
    # Setup API key
    api_key = setup_openai_api()
    
    if api_key:
        # Test connection
        success = test_api_connection()
        
        if success:
            console.print("\n🎉 [bold green]Setup complete! Your system is ready to use real LLMs.[/bold green]")
        else:
            console.print("\n⚠️  [yellow]Setup completed but API test failed. Check your key and try again.[/yellow]")
    else:
        console.print("\n⚠️  [yellow]No API key configured. System will use mock implementation.[/yellow]")
    
    # Show usage info
    show_usage_info()
    
    console.print("\n🚀 [bold]Ready to run: python controller.py examples/gcd_spec.md[/bold]")

if __name__ == "__main__":
    main()