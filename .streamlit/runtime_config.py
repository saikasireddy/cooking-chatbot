"""
Runtime configuration to suppress harmless async event loop warnings.
This is a known issue with Python 3.13 and should not affect functionality.
"""

import sys
import threading


def suppress_event_loop_error():
    """
    Suppress the harmless "Event loop is closed" error on Python 3.13 during shutdown.
    This error occurs when asyncio threads try to clean up after the event loop is already closed.
    It's a Streamlit/dependency threading issue, not an application error.
    """
    original_excepthook = sys.excepthook

    def patched_excepthook(exc_type, exc_value, exc_traceback):
        # Only suppress this specific error
        if (
            issubclass(exc_type, RuntimeError)
            and "Event loop is closed" in str(exc_value)
            and threading.current_thread() is not threading.main_thread()
        ):
            return
        original_excepthook(exc_type, exc_value, exc_traceback)

    sys.excepthook = patched_excepthook


suppress_event_loop_error()
