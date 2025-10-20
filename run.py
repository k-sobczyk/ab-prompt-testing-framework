#!/usr/bin/env python3
"""
Quick launcher for AB Prompt Testing Framework.
Runs Streamlit app with proper configuration.
"""

import sys
import subprocess
from pathlib import Path


def main():
    """Launch Streamlit app."""
    app_path = Path(__file__).parent / "app" / "web" / "streamlit_app.py"

    if not app_path.exists():
        print(f"Error: App not found at {app_path}")
        sys.exit(1)

    print("🚀 Starting AB Prompt Testing Framework...")
    print(f"📁 App path: {app_path}")
    print("\n" + "="*50)
    print("Opening in browser: http://localhost:8501")
    print("Press Ctrl+C to stop the server")
    print("="*50 + "\n")

    # Run streamlit
    try:
        subprocess.run([
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(app_path),
            "--server.headless=true"
        ])
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down... Goodbye!")
        sys.exit(0)


if __name__ == "__main__":
    main()
