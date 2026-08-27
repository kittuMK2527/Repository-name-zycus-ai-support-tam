"""Start both FastAPI backend and Streamlit UI with a single command.

Usage:
    python run.py              # Start both (default)
    python run.py --backend    # Start only FastAPI backend
    python run.py --ui         # Start only Streamlit UI
"""
import subprocess
import sys
import signal
import argparse


def start_backend():
    """Start the FastAPI backend with uvicorn."""
    return subprocess.Popen(
        [sys.executable, "main.py"],
        stdout=sys.stdout,
        stderr=sys.stderr,
    )


def start_ui():
    """Start the Streamlit UI."""
    return subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "ui/streamlit_app.py",
         "--server.headless", "true",
         "--server.port", "8501"],
        stdout=sys.stdout,
        stderr=sys.stderr,
    )


def main():
    parser = argparse.ArgumentParser(description="Run AI Support & TAM Intelligence Platform")
    parser.add_argument("--backend", action="store_true", help="Start only FastAPI backend (port 8000)")
    parser.add_argument("--ui", action="store_true", help="Start only Streamlit UI (port 8501)")
    args = parser.parse_args()

    processes = []

    # If no flag is given, start both
    run_both = not args.backend and not args.ui

    print("=" * 60)
    print("  🤖 AI Support & TAM Intelligence Platform")
    print("=" * 60)

    try:
        if run_both or args.backend:
            print("  ⚡ Starting FastAPI backend on http://localhost:8000 ...")
            processes.append(("Backend", start_backend()))

        if run_both or args.ui:
            print("  🎨 Starting Streamlit UI on http://localhost:8501 ...")
            processes.append(("UI", start_ui()))

        print("=" * 60)
        print("  Press Ctrl+C to stop all services")
        print("=" * 60)

        # Wait for all processes
        for name, proc in processes:
            proc.wait()

    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down services...")
        for name, proc in processes:
            print(f"   Stopping {name} (PID {proc.pid})...")
            proc.terminate()
        for name, proc in processes:
            proc.wait(timeout=5)
        print("✅ All services stopped.")


if __name__ == "__main__":
    main()
