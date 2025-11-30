#!/usr/bin/env python3
"""
Wrapper script to run Streamlit with graceful event loop cleanup.
This suppresses the harmless threading shutdown error on Python 3.13.
"""

import sys
import warnings
import atexit
import asyncio

# Suppress the harmless event loop closure warning during shutdown
def handle_exception(exc_type, exc_value, exc_traceback):
    """Custom exception handler to ignore event loop closure errors."""
    if (
        issubclass(exc_type, RuntimeError)
        and "Event loop is closed" in str(exc_value)
    ):
        # Silently ignore this harmless error
        return
    sys.__excepthook__(exc_type, exc_value, exc_traceback)


sys.excepthook = handle_exception

# Run Streamlit app
if __name__ == "__main__":
    import streamlit.cli

    # Override sys.argv to run the app
    sys.argv = ["streamlit", "run", "streamlit_app/app.py"]

    # Run Streamlit
    streamlit.cli.main()
