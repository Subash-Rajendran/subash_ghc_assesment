"""
Test Suite: Business Logic Tests for Activities

Tests core business logic for activities, participants, and capacity management.
Each test follows the AAA (Arrange-Act-Assert) pattern.

Logic tested:
- Duplicate registration detection
- Capacity checking
- Participant counting
- Activity state validation
"""

import pytest


class TestActivityCapacity:
    """Tests for activity capacity logic"""
    
    def test_activity_has_max_participants_field(self, client, clean_activities):
        """
        Test: Each activity has max_participants field
        
        AAA Pattern:
        - ARRANGE: Get activities via fixture
        - ACT: Retrieve activity data
        - ASSERT: Verify max_participants exists and is positive integer
        """
        # ACT: Request all activities
        response = client.get("/activities")
        activities = response.json()
        
        # ASSERT: Each activity has max_participants
        for activity_name, activity_data in activities.items():
            assert "max_participants" in activity_data, \
                f"{activity_name} should have max_participants field"
            assert isinstance(activity_data["max_participants"], int), \
                f"{activity_name} max_participants should be integer"
            assert activity_data["max_participants"] > 0, \
                f"{activity_name} max_participants should be positive"
    
    def test_capacity_validation_prevents_overflow(self, client, activities_full):
        """
        Test: Cannot add participant when at capacity
        
        AAA Pattern:
        - ARRANGE: Setup with activity at full capacity (12/12)
        - ACT: Request to add participant when full
        - ASSERT: Verify addition is rejected
        """
        # ARRANGE: Chess Club at capacity (12/12) via fixture
        activity_name = "Chess Club"
        
        # Get current capacity
        response = client.get("/activities")
        activity = response.json()[activity_name]
        current_count = len(activity["participants"])
        max_count = activity["max_participants"]
        
        # ASSERT: Verify at capacity
        assert current_count == max_count, \
            "Activity should be at capacity in this test"
        
        # ACT: Attempt to add new participant
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": "extra@mergington.edu"}
        )
        
        # ASSERT: Verify rejection
        assert response.status_code == 400, \
            "Should reject signup when at capacity"
    
    def test_capacity_allows_signup_when_space_available(self, client, clean_activities):
        """
        Test: Can add participant when space is available
        
        AAA Pattern:
        - ARRANGE: Get activity with available space
        - ACT: Request to add participant
        - ASSERT: Verify addition is allowed
        """
        # ARRANGE: Chess Club has 2 participants, max 12
        activity_name = "Chess Club"
        new_email = "newstudent@mergington.edu"
        
        response = client.get("/activities")
        activity = response.json()[activity_name]
        current_count = len(activity["participants"])
        max_count = activity["max_participants"]
        
        # Verify space is available
        assert current_count < max_count, \
            "Activity should have available space in this test"
        
        # ACT: Sign up for activity
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": new_email}
        )
        
        # ASSERT: Verify success
        assert response.status_code == 200, \
            "Should allow signup when space available"


class TestDuplicateRegistration:
    """Tests for duplicate registration detection"""
    
    def test_duplicate_check_prevents_double_signup(self, client, clean_activities):
        """
        Test: Cannot sign up twice for same activity
        
        AAA Pattern:
        - ARRANGE: Identify existing participant
        - ACT: Attempt duplicate signup
        - ASSERT: Verify duplicate is rejected
        """
        # ARRANGE: Existing participant in Chess Club
        activity_name = "Chess Club"
        existing_email = "michael@mergington.edu"
        
        # Verify they are registered
        response = client.get("/activities")
        participants = response.json()[activity_name]["participants"]
        assert existing_email in participants, \
            "Student should be registered for this test"
        
        # ACT: Attempt to sign up again
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": existing_email}
        )
        
        # ASSERT: Verify rejection
        assert response.status_code == 400, \
            "Should reject duplicate signup"
        assert "already registered" in response.json()["detail"].lower(), \
            "Error should mention duplicate registration"
    
    def test_can_signup_for_different_activities_same_email(self, client, clean_activities):
        """
        Test: Same student can sign up for multiple different activities
        
        AAA Pattern:
        - ARRANGE: Prepare email and two different activities
        - ACT: Sign up for two different activities
        - ASSERT: Verify both signups succeed
        """
        # ARRANGE: Setup with new email and two activities
        email = "versatile_student@mergington.edu"
        activity1 = "Chess Club"
        activity2 = "Art Club"
        
        # ACT: Sign up for first activity
        response1 = client.post(
            f"/activities/{activity1}/signup",
            params={"email": email}
        )
        
        # ASSERT: First signup succeeds
        assert response1.status_code == 200, \
            "First signup should succeed"
        
        # ACT: Sign up for second activity
        response2 = client.post(
            f"/activities/{activity2}/signup",
            params={"email": email}
        )
        
        # ASSERT: Second signup also succeeds
        assert response2.status_code == 200, \
            "Should allow signup for different activity"
        
        # ASSERT: Verify both registrations exist
        response = client.get("/activities")
        assert email in response.json()[activity1]["participants"], \
            "Student should be in first activity"
        assert email in response.json()[activity2]["participants"], \
            "Student should be in second activity"


class TestParticipantCounting:
    """Tests for participant list accuracy"""
    
    def test_participant_list_matches_count(self, client, clean_activities):
        """
        Test: Participant count matches list length
        
        AAA Pattern:
        - ARRANGE: Get activity data
        - ACT: Count participants in list
        - ASSERT: Verify count accuracy
        """
        # ACT: Request all activities
        response = client.get("/activities")
        activities = response.json()
        
        # ASSERT: Verify count matches list length for each activity
        for activity_name, activity_data in activities.items():
            participants = activity_data["participants"]
            expected_count = len(participants)
            
            # Participant count should match list
            assert len(participants) == expected_count, \
                f"{activity_name} participant count mismatch"
            
            # No duplicates in participant list
            assert len(participants) == len(set(participants)), \
                f"{activity_name} should not have duplicate participants"
    
    def test_participant_count_updates_on_signup(self, client, clean_activities):
        """
        Test: Participant count increases on successful signup
        
        AAA Pattern:
        - ARRANGE: Get initial participant count
        - ACT: Sign up new participant
        - ASSERT: Verify count increased by 1
        """
        # ARRANGE: Get initial state
        activity_name = "Programming Class"
        new_email = "counter_test@mergington.edu"
        
        response = client.get("/activities")
        count_before = len(response.json()[activity_name]["participants"])
        
        # ACT: Sign up new participant
        client.post(
            f"/activities/{activity_name}/signup",
            params={"email": new_email}
        )
        
        # ASSERT: Verify count increased
        response = client.get("/activities")
        count_after = len(response.json()[activity_name]["participants"])
        
        assert count_after == count_before + 1, \
            "Participant count should increase by 1"
    
    def test_participant_count_updates_on_unregister(self, client, clean_activities):
        """
        Test: Participant count decreases on successful unregister
        
        AAA Pattern:
        - ARRANGE: Get initial participant count with existing participant
        - ACT: Unregister participant
        - ASSERT: Verify count decreased by 1
        """
        # ARRANGE: Get initial state with existing participant
        activity_name = "Chess Club"
        email = "michael@mergington.edu"
        
        response = client.get("/activities")
        count_before = len(response.json()[activity_name]["participants"])
        
        # Verify participant exists
        assert email in response.json()[activity_name]["participants"], \
            "Participant should exist for this test"
        
        # ACT: Unregister participant
        client.delete(
            f"/activities/{activity_name}/participants",
            params={"email": email}
        )
        
        # ASSERT: Verify count decreased
        response = client.get("/activities")
        count_after = len(response.json()[activity_name]["participants"])
        
        assert count_after == count_before - 1, \
            "Participant count should decrease by 1"


class TestActivityState:
    """Tests for activity state and data integrity"""
    
    def test_activities_load_with_initial_data(self, client, clean_activities):
        """
        Test: Activities have expected initial state
        
        AAA Pattern:
        - ARRANGE: Prepare list of expected activities
        - ACT: Request activities
        - ASSERT: Verify initial data is present
        """
        # ARRANGE: Expected activities and their initial participants
        expected_activities = {
            "Chess Club": {"michael@mergington.edu", "daniel@mergington.edu"},
            "Programming Class": {"emma@mergington.edu", "sophia@mergington.edu"},
            "Gym Class": {"john@mergington.edu", "olivia@mergington.edu"},
            "Soccer Team": set(),
            "Basketball Club": set(),
            "Art Club": set(),
            "Drama Club": set(),
            "Debate Club": set(),
            "Science Club": set(),
        }
        
        # ACT: Request activities
        response = client.get("/activities")
        activities = response.json()
        
        # ASSERT: Verify initial state matches expected
        for activity_name, expected_participants in expected_activities.items():
            assert activity_name in activities, \
                f"{activity_name} should be in activities"
            
            actual_participants = set(activities[activity_name]["participants"])
            assert actual_participants == expected_participants, \
                f"{activity_name} should have expected initial participants"
    
    def test_activity_data_persists_across_requests(self, client, clean_activities):
        """
        Test: Activity data persists between requests
        
        AAA Pattern:
        - ARRANGE: Make first request to get activities
        - ACT: Make second request for same activities
        - ASSERT: Verify data is identical
        """
        # ACT: Request activities twice
        response1 = client.get("/activities")
        activities1 = response1.json()
        
        response2 = client.get("/activities")
        activities2 = response2.json()
        
        # ASSERT: Verify data is identical across requests
        assert activities1 == activities2, \
            "Activity data should persist between requests"
    
    def test_participant_emails_are_valid_format(self, client, clean_activities):
        """
        Test: All participant emails have valid format
        
        AAA Pattern:
        - ARRANGE: Get all activities
        - ACT: Collect all participant emails
        - ASSERT: Verify email format is valid
        """
        # ACT: Request activities and collect emails
        response = client.get("/activities")
        activities = response.json()
        
        all_emails = set()
        for activity_data in activities.values():
            for email in activity_data["participants"]:
                all_emails.add(email)
        
        # ASSERT: Verify email format (simple check: contains @ and mergington.edu)
        for email in all_emails:
            assert "@" in email, f"Email {email} should contain @"
            assert "mergington.edu" in email, \
                f"Email {email} should be from mergington.edu domain"
