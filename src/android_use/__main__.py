import os
import sys
import subprocess
import typer
from rich.console import Console
from rich.prompt import Confirm
import shutil
from jinja2 import Environment, FileSystemLoader, select_autoescape

app = typer.Typer(help="CLI for creating new Android AI agent projects.")

console = Console()

TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), 'templates', 'basic')
env = Environment(
    loader=FileSystemLoader(TEMPLATES_DIR),
    autoescape=select_autoescape()
)

@app.command("new")
def create_new_project(
    project_name: str = typer.Argument(..., help="The name of the new project."),
    template: str = typer.Option("basic", "--template", "-t", help="The project template to use (basic)."),
    default_model: str = typer.Option("llama-3.3-70b-versatile", "--default-model", "-M", help="Default model to set in generated templates."),
    install_deps: bool = typer.Option(False, "--install-deps", "-i", help="Create a .venv and install dependencies."),
    git: bool = typer.Option(False, "--git", "-g", help="Initialize a git repository and add .gitignore."),
    force: bool = typer.Option(False, "--force", "-f", help="Overwrite existing project without asking.")
):
    """
    Create a new android-use project with the specified PROJECT_NAME.

    Example:
        android-use new my_android_project --template basic --install-deps --git
    """
    project_path = os.path.join(os.getcwd(), project_name)
    if os.path.exists(project_path):
        if not force:
            console.print(f"[bold red]Error:[/bold red] Project '{project_name}' already exists.")
            if not Confirm.ask("Do you want to overwrite it?"):
                console.print("Exiting without changes.")
                raise typer.Exit()
        shutil.rmtree(project_path)
    
    os.makedirs(project_path)
    template_files = {
        "kernel.py": "kernel.py.j2",
        "sanitizer.py": "sanitizer.py.j2",
        "cli.py": "cli.py.j2",
        ".env": ".env.j2",
        "requirements.txt": "requirements.txt.j2",
        ".gitignore": ".gitignore.j2"
    }
    
    for filename, template_name in template_files.items():
        template = env.get_template(template_name)
        content = template.render(project_name=project_name, model=default_model, default_model=default_model)
        with open(os.path.join(project_path, filename), 'w', encoding='utf-8') as f:
            f.write(content)
    
    # Optional: initialize git
    if git:
        try:
            subprocess.run(["git", "init", project_path], check=True)
            console.print("[bold green]Initialized Git repository[/bold green]")
        except Exception as e:
            console.print(f"[bold yellow]Warning:[/bold yellow] Git init failed: {e}")

    # Optional: create venv and install deps
    if install_deps:
        try:
            console.print("Creating virtual environment and installing dependencies...")
            venv_dir = os.path.join(project_path, ".venv")
            subprocess.run([sys.executable, "-m", "venv", venv_dir], check=True)
            pip_path = os.path.join(venv_dir, "Scripts" if os.name == "nt" else "bin", "pip")
            subprocess.run([pip_path, "install", "-r", os.path.join(project_path, "requirements.txt")], check=True)
            console.print("[bold green]Dependencies installed in .venv[/bold green]")
        except Exception as e:
            console.print(f"[bold yellow]Warning:[/bold yellow] Failed to install deps: {e}")
    
    console.print(f"[bold green]Success:[/bold green] Project '{project_name}' created!")

    console.print("\n[bold]Next steps:[/bold]")
    console.print(f"  cd {project_name}")
    if not install_deps:
        console.print("  pip install -r requirements.txt  # install dependencies")
    console.print("  # Open .env and paste your GROQ_API_KEY=...")
    console.print("")
    console.print("[bold]Start using the agent right away:[/bold]")
    console.print("  python cli.py \"Open Settings\" --max-steps 12 --verbose")
    console.print("")
    console.print("[dim]Tip: run 'python cli.py --help' to see all available options[/dim]")


def run_preflight_checks():
    """Run simple host environment checks and return a dict of results."""
    checks = {}
    # Python version
    checks["python_version_ok"] = sys.version_info >= (3, 9)
    # Git available
    checks["git_available"] = bool(shutil.which("git"))
    # ADB availability and connected devices
    adb_path = shutil.which("adb")
    checks["adb_available"] = bool(adb_path)
    if adb_path:
        try:
            res = subprocess.run(["adb", "devices"], capture_output=True, text=True, check=True)
            devices = []
            for line in res.stdout.splitlines():
                line = line.strip()
                if not line or line.startswith("List of devices"):
                    continue
                parts = line.split()
                if len(parts) >= 2 and parts[1] == "device":
                    devices.append(parts[0])
            checks["adb_devices"] = devices
        except Exception as e:
            checks["adb_error"] = str(e)
    return checks


@app.command("check")
def check(preflight: bool = typer.Option(True, "--preflight/--no-preflight", help="Run preflight checks for host tools.")):
    """
    Run environment checks (adb, git, python version) and print helpful guidance.
    """
    if preflight:
        checks = run_preflight_checks()

        if checks.get("python_version_ok"):
            console.print("[bold green]Python version OK (>= 3.9)[/bold green]")
        else:
            console.print("[bold red]Python version is less than 3.9. Please upgrade to Python 3.9+[/bold red]")

        if checks.get("git_available"):
            console.print("[bold green]git found in PATH[/bold green]")
        else:
            console.print("[bold yellow]git not found. Install git for repository management.[/bold yellow]")

        if checks.get("adb_available"):
            devices = checks.get("adb_devices", [])
            if devices:
                console.print(f"[bold green]adb found. Attached devices: {', '.join(devices)}[/bold green]")
            else:
                console.print("[bold yellow]adb found but no devices detected. Run 'adb devices' and ensure emulator or device is connected.[/bold yellow]")
        else:
            console.print("[bold red]adb not found. Install Android SDK platform-tools and ensure 'adb' is on your PATH.[/bold red]")
            console.print("  See: https://developer.android.com/studio/command-line/adb")
            raise typer.Exit(code=2)
    else:
        console.print("Skipping preflight checks.")

    console.print("[bold green]Checks complete.[/bold green]")


if __name__ == "__main__":
    app()