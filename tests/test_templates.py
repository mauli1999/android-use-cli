import os
from jinja2 import Environment, FileSystemLoader
from android_use.__main__ import TEMPLATES_DIR


def test_templates_render():
    env = Environment(loader=FileSystemLoader(TEMPLATES_DIR))
    templates = [
        "cli.py.j2",
        "kernel.py.j2",
        "sanitizer.py.j2",
        "requirements.txt.j2",
        ".env.j2",
        ".gitignore.j2",
    ]

    for t in templates:
        template = env.get_template(t)
        rendered = template.render(project_name="test_proj", default_model="llama-3.3-70b-versatile", model="llama-3.3-70b-versatile")
        assert isinstance(rendered, str) and len(rendered) > 0

    # Ensure .env includes the default model string when rendered
    env_template = env.get_template(".env.j2")
    env_render = env_template.render(project_name="test_proj", default_model="llama-3.3-70b-versatile")
    assert "llama-3.3-70b-versatile" in env_render

    # README template should include the project name and default model when rendered
    readme_template = env.get_template("README.md.j2")
    readme_render = readme_template.render(project_name="test_proj", default_model="llama-3.3-70b-versatile", model="llama-3.3-70b-versatile")
    assert "test_proj" in readme_render
    assert "llama-3.3-70b-versatile" in readme_render
