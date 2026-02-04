# Android Use — Android AI Agent Scaffolding

A small CLI to scaffold and run Android AI agents that use an LLM (Groq) + ADB to interact with Android devices/emulators.

**Unofficial extension to Action State Labs’ Android agent tools — intended to help bootstrap agent projects for experimentation.** Respectfully built to complement the work of Ethan Lim and Action State Labs: https://actionstatelabs.com

Why this exists

- Quickly bootstrap an agent project that can perceive an Android UI (via ADB), call an LLM for decisions, and execute UI actions.

Quick start

1. Install the tooling (from the project root):

```bash
pip install -e .
```

2. Create a new agent project:

```bash
android-use new my-agent-project
cd my-agent-project
```

3. Install dependencies in the new project:

```bash
pip install -r requirements.txt
cp .env .env.local   # fill in GROQ_API_KEY
```

4. Run the agent (example):

```bash
python cli.py run "Open Settings" --max-steps 12 --verbose
```

Prerequisites

- Python 3.9+
- ADB available on PATH and an Android device or emulator attached
- GROQ_API_KEY in your `.env` (sign up: https://console.groq.com/keys)

Notes

- The templates generate a simple, editable `kernel.py` and `sanitizer.py`. The project is intentionally minimal so you can extend the LLM prompt, actions, and safety checks.

Contributing

- Please file issues or PRs. A small test suite is included under `tests/` to validate templates and preflight checks.

Contact

- If you'd like a quick demo or context for outreach, mention a short goal (e.g., "Open Settings") and I'll provide steps to reproduce locally.

## License

This project is released under the [MIT License](./LICENSE). See the `LICENSE` file for details.
