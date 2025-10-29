"""UI Configuration - Global settings for Streamlit interface."""

from app.lib.common.constants import DEFAULT_TEMPERATURE_TESTING, MAX_TESTS, MIN_TESTS

# Default UI settings
DEFAULT_UI_SETTINGS = {
    'num_tests': 10,
    'temperature': DEFAULT_TEMPERATURE_TESTING,
    'auto_save': True,
    'model_preference': 'flash',  # 'flash' | 'pro'
}


def init_ui_settings(session_state: dict) -> None:
    """Initialize UI settings in session state if not already present."""
    for key, value in DEFAULT_UI_SETTINGS.items():
        if key not in session_state:
            session_state[key] = value


def get_setting(session_state: dict, key: str):
    """Get setting value from session state."""
    return session_state.get(key, DEFAULT_UI_SETTINGS.get(key))


def update_setting(session_state: dict, key: str, value) -> None:
    """Update setting value in session state."""
    if key in DEFAULT_UI_SETTINGS:
        session_state[key] = value
    else:
        raise KeyError(f'Unknown setting: {key}')


def validate_setting(key: str, value) -> tuple[bool, str]:
    """Validate setting value. Returns (is_valid, error_message)."""
    if key == 'num_tests':
        if not isinstance(value, int):
            return False, 'Number of tests must be an integer'
        if value < MIN_TESTS or value > MAX_TESTS:
            return False, f'Number of tests must be between {MIN_TESTS} and {MAX_TESTS}'

    elif key == 'temperature':
        if not isinstance(value, int | float):
            return False, 'Temperature must be a number'
        if value < 0.0 or value > 1.0:
            return False, 'Temperature must be between 0.0 and 1.0'

    elif key == 'auto_save':
        if not isinstance(value, bool):
            return False, 'Auto-save must be boolean'

    elif key == 'model_preference':
        if value not in ['flash', 'pro']:
            return False, "Model preference must be 'flash' or 'pro'"

    return True, ''


def reset_to_defaults(session_state: dict) -> None:
    """Reset all UI settings to default values."""
    for key, value in DEFAULT_UI_SETTINGS.items():
        session_state[key] = value
