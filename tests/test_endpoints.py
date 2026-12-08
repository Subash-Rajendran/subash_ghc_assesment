"""
Test Suite: Endpoint Tests for FastAPI Backend

Tests all HTTP endpoints of the Mergington High School Management System API.
Each test follows the AAA (Arrange-Act-Assert) pattern.

Endpoints tested:
- GET /                    -> Redirect to static/index.html
- GET /activities          -> Get all activities
- POST /activities/{name}/signup -> Sign up for activity
- DELETE /activities/{name}/participants -> Unregister from activity
"""

import pytest


class TestRootEndpoint:
    """Tests for GET / endpoint"""
    
    def test_root_redirects_to_index_html(self, client):
        """
        Test: GET / should redirect to /static/index.html
        
        AAA Pattern:
        - ARRANGE: Prepare client (from fixture)
        - ACT: Make GET request to /
        - ASSERT: Verify redirect response
        """
        # ACT: Make request to root endpoint
        response = client.get("/", follow_redirects=False)
        
        # ASSERT: Verify redirect status and location
        assert response.status_code == 307, "Should return redirect status"
        assert "/static/index.html" in response.headers.get("location", ""), \
            "Should redirect to /static/index.html"


class TestGetActivitiesEndpoint:
    """Tests for GET /activities endpoint"""
    
    def test_get_activities_returns_all_activities(self, client, clean_activities):
        """
        Test: GET /activities should return all activities
        
        AAA Pattern:
        - ARRANGE: Prepare client and activities via fixtures
        - ACT: Make GET request to /activities
        - ASSERT: Verify response contains all activities
        """
        # ACT: Request all activities
        response = client.get("/activities")
        
        # ASSERT: Verify response
        assert response.status_code == 200, "Should return success status"
        data = response.json()
        
        # ASSERT: Verify all activities are present
        expected_activities = {
            "Chess Club", "Programming Class", "Gym Class",
            "Soccer Team", "Basketball Club", "Art Club",
            "Drama Club", "Debate Club", "Science Club"
        }
        actual_activities = set(data.keys())
        assert actual_activities == expected_activities, \
            "Should return all activities"
    
    def test_get_activities_has_correct_structure(self, client, clean_activities):
        """
        Test: Each activity should have required fields
        
        AAA Pattern:
        - ARRANGE: Prepare client and activities via fixtures
        - ACT: Make GET request to /activities
        - ASSERT: Verify each activity has correct structure
        """
        # ACT: Request all activities
        response = client.get("/activities")
        data = response.json()
        
        # ASSERT: Verify each activity has required fields
        required_fields = {"description", "schedule", "max_participants", "participants"}
        
        for activity_name, activity_data in data.items():
            assert isinstance(activity_data, dict), \
                f"{activity_name} should be a dict"
            assert required_fields.issubset(activity_data.keys()), \
                f"{activity_name} should have all required fields"
            
            # ASSERT: Verify field types
            assert isinstance(activity_data["description"], str), \
                f"{activity_name} description should be string"
            assert isinstance(activity_data["schedule"], str), \
                f"{activity_name} schedule should be string"
            assert isinstance(activity_data["max_participants"], int), \
                f"{activity_name} max_participants should be int"
            assert isinstance(activity_data["participants"], list), \
                f"{activity_name} participants should be list"
    
    def test_get_activities_participants_are_strings(self, client, clean_activities):
        """
        Test: Each participant email should be a string
        
        AAA Pattern:
        - ARRANGE: Prepare client and activities via fixtures
        - ACT: Make GET request to /activities
        - ASSERT: Verify participant emails are strings
        """
        # ACT: Request all activities
        response = client.get("/activities")
        data = response.json()
        
        # ASSERT: Verify participants are strings
        for activity_name, activity_data in data.items():
            for participant in activity_data["participants"]:
                assert isinstance(participant, str), \
                    f"{activity_name} participant should be string, got {type(participant)}"


class TestSignupEndpoint:
    """Tests for POST /activities/{activity_name}/signup endpoint"""
    
    def test_signup_success_new_student(self, client, clean_activities):
        """
        Test: Successfully sign up a new student for an activity
        
        AAA Pattern:
        - ARRANGE: Prepare client, activity, and new email
        - ACT: Make POST request to signup endpoint
        - ASSERT: Verify student added to activity
        """
        # ARRANGE: Setup test data
        activity_name = "Chess Club"
        new_email = "newtostudent@mergington.edu"
        
        # ACT: Sign up for activity
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": new_email}
        )
        
        # ASSERT: Verify successful response
        assert response.status_code == 200, "Should return success"
        assert new_email in response.json()["message"], \
            "Response should contain email"
        
        # ASSERT: Verify student actually added to activity
        activities_response = client.get("/activities")
        activity_data = activities_response.json()[activity_name]
        assert new_email in activity_data["participants"], \
            "Student should be added to participants list"
    
    def test_signup_duplicate_email_error(self, client, clean_activities):
        """
        Test: Reject signup if student already registered
        
        AAA Pattern:
        - ARRANGE: Identify existing participant (Chess Club has michael@mergington.edu)
        - ACT: Attempt to sign up with duplicate email
        - ASSERT: Verify 400 error response
        """
        # ARRANGE: Setup test data with existing participant
        activity_name = "Chess Club"
        existing_email = "michael@mergington.edu"  # Already in Chess Club
        
        # ACT: Attempt to sign up with duplicate email
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": existing_email}
        )
        
        # ASSERT: Verify error response
        assert response.status_code == 400, "Should return bad request"
        assert "already registered" in response.json()["detail"].lower(), \
            "Error message should mention duplicate registration"
    
    def test_signup_activity_at_capacity_error(self, client, activities_full):
        """
        Test: Reject signup if activity is at full capacity
        
        AAA Pattern:
        - ARRANGE: Use fixture with full activity (Chess Club at 12/12)
        - ACT: Attempt to sign up for full activity
        - ASSERT: Verify 400 error response
        """
        # ARRANGE: Activity is at capacity via fixture (activities_full)
        activity_name = "Chess Club"
        new_email = "another_student@mergington.edu"
        
        # ACT: Attempt to sign up for full activity
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": new_email}
        )
        
        # ASSERT: Verify error response
        assert response.status_code == 400, "Should return bad request"
        assert "full capacity" in response.json()["detail"].lower(), \
            "Error message should mention capacity"
    
    def test_signup_nonexistent_activity_error(self, client, clean_activities):
        """
        Test: Reject signup for non-existent activity
        
        AAA Pattern:
        - ARRANGE: Prepare request for non-existent activity
        - ACT: Attempt to sign up for activity that doesn't exist
        - ASSERT: Verify 404 error response
        """
        # ARRANGE: Setup test data with non-existent activity
        activity_name = "Nonexistent Club"
        email = "student@mergington.edu"
        
        # ACT: Attempt to sign up for non-existent activity
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # ASSERT: Verify error response
        assert response.status_code == 404, "Should return not found"
        assert "not found" in response.json()["detail"].lower(), \
            "Error message should mention activity not found"
    
    def test_signup_one_slot_remaining(self, client, activities_nearly_full):
        """
        Test: Successfully sign up when exactly one slot remains
        
        AAA Pattern:
        - ARRANGE: Use fixture with activity at 11/12 capacity
        - ACT: Sign up for activity with one remaining slot
        - ASSERT: Verify successful signup
        """
        # ARRANGE: Activity nearly full (11/12) via fixture
        activity_name = "Chess Club"
        new_email = "lastslot@mergington.edu"
        
        # ACT: Sign up for activity with one slot remaining
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": new_email}
        )
        
        # ASSERT: Verify successful response
        assert response.status_code == 200, "Should allow signup with space"
        
        # ASSERT: Verify participant count is now at capacity
        activities_response = client.get("/activities")
        activity_data = activities_response.json()[activity_name]
        assert len(activity_data["participants"]) == 12, \
            "Activity should now be at full capacity"
        assert new_email in activity_data["participants"], \
            "New student should be in participants"


class TestUnregisterEndpoint:
    """Tests for DELETE /activities/{activity_name}/participants endpoint"""
    
    def test_unregister_success(self, client, clean_activities):
        """
        Test: Successfully unregister a student from an activity
        
        AAA Pattern:
        - ARRANGE: Identify existing participant to unregister
        - ACT: Make DELETE request to unregister
        - ASSERT: Verify student removed from activity
        """
        # ARRANGE: Setup with existing participant
        activity_name = "Chess Club"
        existing_email = "michael@mergington.edu"
        
        # Verify student is registered before test
        response = client.get("/activities")
        participants_before = response.json()[activity_name]["participants"].copy()
        assert existing_email in participants_before, \
            "Student should be registered before unregister test"
        
        # ACT: Unregister the student
        response = client.delete(
            f"/activities/{activity_name}/participants",
            params={"email": existing_email}
        )
        
        # ASSERT: Verify successful response
        assert response.status_code == 200, "Should return success"
        assert existing_email in response.json()["message"], \
            "Response should contain email"
        
        # ASSERT: Verify student actually removed from activity
        activities_response = client.get("/activities")
        participants_after = activities_response.json()[activity_name]["participants"]
        assert existing_email not in participants_after, \
            "Student should be removed from participants"
        assert len(participants_after) == len(participants_before) - 1, \
            "Participant count should decrease by 1"
    
    def test_unregister_student_not_registered_error(self, client, clean_activities):
        """
        Test: Reject unregister if student not in activity
        
        AAA Pattern:
        - ARRANGE: Identify activity and non-participant email
        - ACT: Attempt to unregister non-participant
        - ASSERT: Verify 404 error response
        """
        # ARRANGE: Setup with student not in activity
        activity_name = "Chess Club"
        not_registered_email = "notregistered@mergington.edu"
        
        # Verify student is NOT registered
        response = client.get("/activities")
        participants = response.json()[activity_name]["participants"]
        assert not_registered_email not in participants, \
            "Student should not be registered"
        
        # ACT: Attempt to unregister student not in activity
        response = client.delete(
            f"/activities/{activity_name}/participants",
            params={"email": not_registered_email}
        )
        
        # ASSERT: Verify error response
        assert response.status_code == 404, "Should return not found"
        assert "not registered" in response.json()["detail"].lower(), \
            "Error message should mention student not registered"
    
    def test_unregister_nonexistent_activity_error(self, client, clean_activities):
        """
        Test: Reject unregister for non-existent activity
        
        AAA Pattern:
        - ARRANGE: Prepare request for non-existent activity
        - ACT: Attempt to unregister from activity that doesn't exist
        - ASSERT: Verify 404 error response
        """
        # ARRANGE: Setup with non-existent activity
        activity_name = "Nonexistent Club"
        email = "student@mergington.edu"
        
        # ACT: Attempt to unregister from non-existent activity
        response = client.delete(
            f"/activities/{activity_name}/participants",
            params={"email": email}
        )
        
        # ASSERT: Verify error response
        assert response.status_code == 404, "Should return not found"
        assert "not found" in response.json()["detail"].lower(), \
            "Error message should mention activity not found"
    
    def test_unregister_multiple_times_error(self, client, clean_activities):
        """
        Test: Cannot unregister twice from the same activity
        
        AAA Pattern:
        - ARRANGE: Setup with existing participant
        - ACT: Unregister student, then attempt again
        - ASSERT: Verify second unregister fails with 404
        """
        # ARRANGE: Setup with existing participant
        activity_name = "Chess Club"
        email = "michael@mergington.edu"
        
        # ACT: First unregister (should succeed)
        response1 = client.delete(
            f"/activities/{activity_name}/participants",
            params={"email": email}
        )
        assert response1.status_code == 200, "First unregister should succeed"
        
        # ACT: Second unregister (should fail)
        response2 = client.delete(
            f"/activities/{activity_name}/participants",
            params={"email": email}
        )
        
        # ASSERT: Verify second unregister fails
        assert response2.status_code == 404, "Second unregister should fail"
        assert "not registered" in response2.json()["detail"].lower(), \
            "Error message should indicate student not registered"
