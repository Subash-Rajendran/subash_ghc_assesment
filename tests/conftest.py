"""
Pytest configuration and fixtures for FastAPI backend tests

This module provides:
- TestClient for making HTTP requests
- Fixtures for app initialization
- Database/activities fixtures with reset capability
- All fixtures follow AAA pattern preparation
"""

import pytest
from fastapi.testclient import TestClient
from copy import deepcopy
from src.app import app, activities as original_activities


@pytest.fixture
def client():
    """
    FIXTURE: Provide a TestClient for making HTTP requests
    
    The TestClient allows us to make HTTP requests without running
    an actual server, making tests fast and isolated.
    
    Usage in tests:
        def test_something(client):
            response = client.get("/activities")
    """
    return TestClient(app)


@pytest.fixture
def clean_activities():
    """
    FIXTURE: Reset activities to a known initial state before each test
    
    AAA Pattern:
    - ARRANGE: Saves original state before test
    - ACT: Test modifies activities
    - ASSERT: Automatic cleanup restores original state
    
    This fixture ensures test isolation by:
    1. Saving the original state before the test (ARRANGE)
    2. Allowing the test to modify activities (ACT)
    3. Resetting to original state after test completes (cleanup)
    
    This prevents one test's signup/unregister operations from
    affecting other tests.
    
    Usage in tests:
        def test_signup(client, clean_activities):
            # Activities are reset to original state
            response = client.post("/activities/Chess Club/signup?email=new@test.com")
            # After test: activities automatically restored
    """
    # ARRANGE: Store original state (deep copy to avoid reference issues)
    original_state = deepcopy(original_activities)
    
    # Yield control to test (test executes here)
    yield original_activities
    
    # ASSERT/Cleanup: Restore original state after test completes
    original_activities.clear()
    original_activities.update(original_state)


@pytest.fixture
def activities_nearly_full():
    """
    FIXTURE: Chess Club is nearly at capacity (11/12 participants)
    
    AAA Pattern:
    - ARRANGE: Fill Chess Club to 11/12 capacity
    - ACT: Test attempts to signup
    - ASSERT: Verify capacity behavior
    
    Useful for testing capacity limit edge cases.
    """
    # ARRANGE: Store original state
    original_state = deepcopy(original_activities)
    
    # ARRANGE: Fill Chess Club to 11/12 (one slot remaining)
    original_activities["Chess Club"]["participants"] = [
        "participant1@mergington.edu",
        "participant2@mergington.edu",
        "participant3@mergington.edu",
        "participant4@mergington.edu",
        "participant5@mergington.edu",
        "participant6@mergington.edu",
        "participant7@mergington.edu",
        "participant8@mergington.edu",
        "participant9@mergington.edu",
        "participant10@mergington.edu",
        "participant11@mergington.edu",
    ]
    
    # Yield (test executes here)
    yield original_activities
    
    # Restore original state
    original_activities.clear()
    original_activities.update(original_state)


@pytest.fixture
def activities_full():
    """
    FIXTURE: Chess Club is at full capacity (12/12 participants)
    
    AAA Pattern:
    - ARRANGE: Fill Chess Club to max capacity
    - ACT: Test attempts to signup
    - ASSERT: Verify capacity rejection
    
    Useful for testing that signup fails when activity is full.
    """
    # ARRANGE: Store original state
    original_state = deepcopy(original_activities)
    
    # ARRANGE: Fill Chess Club to 12/12 (full capacity)
    original_activities["Chess Club"]["participants"] = [
        "participant1@mergington.edu",
        "participant2@mergington.edu",
        "participant3@mergington.edu",
        "participant4@mergington.edu",
        "participant5@mergington.edu",
        "participant6@mergington.edu",
        "participant7@mergington.edu",
        "participant8@mergington.edu",
        "participant9@mergington.edu",
        "participant10@mergington.edu",
        "participant11@mergington.edu",
        "participant12@mergington.edu",
    ]
    
    # Yield (test executes here)
    yield original_activities
    
    # Restore original state
    original_activities.clear()
    original_activities.update(original_state)
