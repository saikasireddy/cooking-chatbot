"""
Authentication utilities for Streamlit app.
Manages session state, tokens, and user authentication.
"""

import streamlit as st
from typing import Optional, Dict, Any


def init_session_state():
    """Initialize all session state variables."""
    defaults = {
        # Authentication
        "authenticated": False,
        "token": None,
        "user_id": None,
        "user_email": None,
        "user_name": None,

        # User data
        "profile": None,
        "pantry": None,

        # Cache control
        "profile_cache_time": None,
        "pantry_cache_time": None,

        # UI state
        "current_page": "home",
        "show_success": False,
        "show_error": False,
        "error_message": "",
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def is_authenticated() -> bool:
    """Check if user is authenticated."""
    return st.session_state.get("authenticated", False)


def get_token() -> Optional[str]:
    """Get authentication token."""
    return st.session_state.get("token")


def set_token(token: str, user_id: int, email: str, name: Optional[str] = None):
    """
    Set authentication token and user info.

    Args:
        token: JWT token
        user_id: User ID
        email: User email
        name: User's full name
    """
    st.session_state.token = token
    st.session_state.user_id = user_id
    st.session_state.user_email = email
    st.session_state.user_name = name or email.split("@")[0]
    st.session_state.authenticated = True


def clear_session():
    """Clear all session data (logout)."""
    st.session_state.authenticated = False
    st.session_state.token = None
    st.session_state.user_id = None
    st.session_state.user_email = None
    st.session_state.user_name = None
    st.session_state.profile = None
    st.session_state.pantry = None
    st.session_state.profile_cache_time = None
    st.session_state.pantry_cache_time = None


def require_auth():
    """
    Check if user is authenticated.
    Redirect to login if not authenticated.

    Returns:
        True if authenticated, False otherwise
    """
    if not is_authenticated():
        st.warning("Please log in first")
        st.stop()
        return False
    return True


def set_user_profile(profile: Dict[str, Any]):
    """Cache user profile."""
    st.session_state.profile = profile
    from datetime import datetime
    st.session_state.profile_cache_time = datetime.now()


def get_user_profile() -> Optional[Dict[str, Any]]:
    """Get cached user profile."""
    return st.session_state.get("profile")


def invalidate_profile_cache():
    """Invalidate profile cache."""
    st.session_state.profile = None
    st.session_state.profile_cache_time = None


def set_user_pantry(pantry: list):
    """Cache user pantry."""
    st.session_state.pantry = pantry
    from datetime import datetime
    st.session_state.pantry_cache_time = datetime.now()


def get_user_pantry() -> Optional[list]:
    """Get cached user pantry."""
    return st.session_state.get("pantry")


def invalidate_pantry_cache():
    """Invalidate pantry cache."""
    st.session_state.pantry = None
    st.session_state.pantry_cache_time = None


def show_success_message(message: str):
    """Show success message."""
    st.success(message)


def show_error_message(message: str):
    """Show error message."""
    st.error(message)
