"""Test follow-up calorie target extraction."""
import sys
import os

# Add the streamlit_app directory to the path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from streamlit_app.pages.chat import _extract_parameters

class MockSessionState:
    """Mock session state for testing."""
    def __init__(self):
        self.calorie_targets = []

def test_scenario_1():
    """Test: 'I want breakfast for 2 people, one for 100 calories and another one for 300 calories'"""
    print("\n=== Scenario 1: Initial request with 2 calorie targets ===")
    user_input = "I want breakfast for 2 people, one for 100 calories and another one for 300 calories"
    session_state = MockSessionState()

    params = _extract_parameters(user_input, {}, session_state)

    print(f"Input: {user_input}")
    print(f"Custom calories: {params['custom_calories']}")
    print(f"Expected: [100, 300]")
    print(f"✓ PASS" if params['custom_calories'] == [100, 300] else "✗ FAIL")

    return params, session_state

def test_scenario_2(previous_session):
    """Test: 'one more guest will be adding and he needs 100 calories'"""
    print("\n=== Scenario 2: Follow-up request adding one more person ===")
    user_input = "one more guest will be adding and he needs 100 calories"

    # Simulate session state from previous request
    session_state = previous_session
    session_state.calorie_targets = [100, 300]  # From scenario 1

    params = _extract_parameters(user_input, {}, session_state)

    print(f"Input: {user_input}")
    print(f"Previous targets: [100, 300]")
    print(f"Custom calories: {params['custom_calories']}")
    print(f"Expected: [100, 300, 100]")
    print(f"✓ PASS" if params['custom_calories'] == [100, 300, 100] else "✗ FAIL")

    return params, session_state

def test_scenario_3():
    """Test: Fresh request after follow-ups"""
    print("\n=== Scenario 3: Fresh request (should clear previous targets) ===")
    user_input = "I want lunch for 1 person, 500 calories"

    # Session state has previous targets
    session_state = MockSessionState()
    session_state.calorie_targets = [100, 300]

    params = _extract_parameters(user_input, {}, session_state)

    print(f"Input: {user_input}")
    print(f"Previous targets: [100, 300]")
    print(f"Custom calories: {params['custom_calories']}")
    print(f"Expected: [] (single target, not multiple)")
    print(f"✓ PASS" if params['custom_calories'] == [] else f"✗ FAIL - got {params['custom_calories']}")

    return params, session_state

def test_scenario_4():
    """Test: Multiple calorie values in one request"""
    print("\n=== Scenario 4: Multiple calorie values ===")
    user_input = "breakfast for 3 people: 300cal, 400cal, 700cal"
    session_state = MockSessionState()

    params = _extract_parameters(user_input, {}, session_state)

    print(f"Input: {user_input}")
    print(f"Custom calories: {params['custom_calories']}")
    print(f"Expected: [300, 400, 700]")
    print(f"✓ PASS" if params['custom_calories'] == [300, 400, 700] else "✗ FAIL")

    return params, session_state

if __name__ == "__main__":
    print("Testing follow-up calorie target extraction...")

    # Run tests
    params1, session1 = test_scenario_1()
    params2, session2 = test_scenario_2(session1)
    params3, session3 = test_scenario_3()
    params4, session4 = test_scenario_4()

    print("\n=== Summary ===")
    print("Tests completed. Check results above.")
