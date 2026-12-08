"""
Test Suite: Integration Tests for Complete Workflows

Tests realistic user workflows that combine multiple API operations.
Each test follows the AAA (Arrange-Act-Assert) pattern.

Workflows tested:
- Sign up and unregister workflow
- Multiple students signing up for same activity
- Capacity management with signups and unregisters
- Student signing up for multiple activities
"""

import pytest


class TestSignupUnregisterWorkflow:
    """Tests for signup and unregister workflows"""
    
    def test_signup_then_unregister_workflow(self, client, clean_activities):
        """
        Test: Complete workflow of signing up and then unregistering
        
        AAA Pattern:
        - ARRANGE: Prepare email and activity
        - ACT: Sign up, verify added, then unregister
        - ASSERT: Verify student added then removed correctly
        
        Real-world scenario:
        A student signs up for an activity, then changes their mind
        and unregisters before the activity starts.
        """
        # ARRANGE: Setup
        activity_name = "Chess Club"
        email = "workflow_student@mergington.edu"
        
        # Get initial participant count
        response = client.get("/activities")
        initial_count = len(response.json()[activity_name]["participants"])
        
        # ACT: Sign up for activity
        signup_response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # ASSERT: Signup succeeded
        assert signup_response.status_code == 200, \
            "Signup should succeed"
        
        # ASSERT: Verify student added
        response = client.get("/activities")
        participants_after_signup = response.json()[activity_name]["participants"]
        assert email in participants_after_signup, \
            "Student should be in participants after signup"
        assert len(participants_after_signup) == initial_count + 1, \
            "Participant count should increase by 1"
        
        # ACT: Unregister from activity
        unregister_response = client.delete(
            f"/activities/{activity_name}/participants",
            params={"email": email}
        )
        
        # ASSERT: Unregister succeeded
        assert unregister_response.status_code == 200, \
            "Unregister should succeed"
        
        # ASSERT: Verify student removed
        response = client.get("/activities")
        participants_after_unregister = response.json()[activity_name]["participants"]
        assert email not in participants_after_unregister, \
            "Student should not be in participants after unregister"
        assert len(participants_after_unregister) == initial_count, \
            "Participant count should return to initial value"
    
    def test_cannot_signup_after_unregister_then_signup_again(self, client, clean_activities):
        """
        Test: Student can unregister and then sign up again
        
        AAA Pattern:
        - ARRANGE: Prepare email and activity
        - ACT: Sign up, unregister, then sign up again
        - ASSERT: Verify all operations succeed
        
        Real-world scenario:
        A student signs up, unregisters, then changes their mind
        and signs up again.
        """
        # ARRANGE: Setup
        activity_name = "Drama Club"
        email = "indecisive_student@mergington.edu"
        
        # ACT: First signup
        response1 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # ASSERT: First signup succeeds
        assert response1.status_code == 200, \
            "First signup should succeed"
        
        # ACT: Unregister
        response2 = client.delete(
            f"/activities/{activity_name}/participants",
            params={"email": email}
        )
        
        # ASSERT: Unregister succeeds
        assert response2.status_code == 200, \
            "Unregister should succeed"
        
        # ACT: Sign up again
        response3 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # ASSERT: Second signup succeeds
        assert response3.status_code == 200, \
            "Second signup should succeed"
        
        # ASSERT: Student is registered after second signup
        response = client.get("/activities")
        participants = response.json()[activity_name]["participants"]
        assert email in participants, \
            "Student should be registered after second signup"


class TestMultipleStudentSignups:
    """Tests for multiple students signing up for same activity"""
    
    def test_multiple_signups_same_activity(self, client, clean_activities):
        """
        Test: Multiple different students can sign up for same activity
        
        AAA Pattern:
        - ARRANGE: Prepare list of different student emails
        - ACT: Sign up each student for same activity
        - ASSERT: Verify all students are registered
        
        Real-world scenario:
        A popular activity attracts multiple students at different times.
        """
        # ARRANGE: Setup
        activity_name = "Programming Class"
        new_students = [
            "alice@mergington.edu",
            "bob@mergington.edu",
            "charlie@mergington.edu",
        ]
        
        # Get initial count
        response = client.get("/activities")
        initial_count = len(response.json()[activity_name]["participants"])
        
        # ACT: Sign up each student
        for email in new_students:
            response = client.post(
                f"/activities/{activity_name}/signup",
                params={"email": email}
            )
            # ASSERT: Each signup succeeds
            assert response.status_code == 200, \
                f"Signup for {email} should succeed"
        
        # ASSERT: Verify all students registered
        response = client.get("/activities")
        participants = response.json()[activity_name]["participants"]
        for email in new_students:
            assert email in participants, \
                f"{email} should be in participants"
        
        # ASSERT: Verify count increased correctly
        assert len(participants) == initial_count + len(new_students), \
            f"Should have {len(new_students)} more participants"


class TestCapacityManagementWorkflow:
    """Tests for capacity management scenarios"""
    
    def test_capacity_then_unregister_allows_signup(self, client, activities_full):
        """
        Test: After unregistering, new student can sign up to full activity
        
        AAA Pattern:
        - ARRANGE: Start with activity at full capacity
        - ACT: Unregister one student, then sign up new student
        - ASSERT: Verify new student can join after space opens
        
        Real-world scenario:
        An activity is at capacity (full), but when one student drops,
        a new student on a waitlist can then join.
        """
        # ARRANGE: Activity at capacity (12/12) via fixture
        activity_name = "Chess Club"
        
        # Get initial state
        response = client.get("/activities")
        participants_before = response.json()[activity_name]["participants"].copy()
        assert len(participants_before) == 12, \
            "Activity should be at full capacity"
        
        # ACT: Remove one participant to open a spot
        email_to_remove = participants_before[0]
        unregister_response = client.delete(
            f"/activities/{activity_name}/participants",
            params={"email": email_to_remove}
        )
        
        # ASSERT: Unregister succeeded
        assert unregister_response.status_code == 200, \
            "Unregister should succeed"
        
        # ACT: Try to sign up new student now that space opened
        new_email = "waiting_student@mergington.edu"
        signup_response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": new_email}
        )
        
        # ASSERT: Signup succeeds because space opened
        assert signup_response.status_code == 200, \
            "Signup should succeed after space opened"
        
        # ASSERT: Verify new student is registered
        response = client.get("/activities")
        participants_after = response.json()[activity_name]["participants"]
        assert new_email in participants_after, \
            "New student should be in participants"
        assert len(participants_after) == 12, \
            "Activity should still be at capacity"
        assert email_to_remove not in participants_after, \
            "Original student should be removed"
    
    def test_capacity_filling_sequence(self, client, clean_activities):
        """
        Test: Gradually fill activity to capacity
        
        AAA Pattern:
        - ARRANGE: Prepare activity with limited slots
        - ACT: Sign up students one by one until full
        - ASSERT: Verify capacity is enforced at the end
        
        Real-world scenario:
        An activity gradually fills up as students sign up,
        and the last attempt to join fails.
        """
        # ARRANGE: Use Debate Club (capacity 16) which starts empty
        activity_name = "Debate Club"
        
        response = client.get("/activities")
        activity = response.json()[activity_name]
        max_capacity = activity["max_participants"]
        current_count = len(activity["participants"])
        
        # Calculate how many can join (starting at 0, can add 16)
        slots_available = max_capacity - current_count
        
        # ACT: Sign up students to fill the activity
        for i in range(slots_available):
            email = f"debate_student_{i}@mergington.edu"
            response = client.post(
                f"/activities/{activity_name}/signup",
                params={"email": email}
            )
            # ASSERT: Each signup succeeds
            assert response.status_code == 200, \
                f"Signup {i+1}/{slots_available} should succeed"
        
        # ASSERT: Activity is now full
        response = client.get("/activities")
        participants = response.json()[activity_name]["participants"]
        assert len(participants) == max_capacity, \
            "Activity should be at full capacity"
        
        # ACT: Try to add one more student (should fail)
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": "extra_student@mergington.edu"}
        )
        
        # ASSERT: Signup fails
        assert response.status_code == 400, \
            "Signup should fail when activity is full"
        assert "full capacity" in response.json()["detail"].lower(), \
            "Error should mention capacity"


class TestMultipleActivitySignups:
    """Tests for student signing up for multiple activities"""
    
    def test_student_signup_for_multiple_activities(self, client, clean_activities):
        """
        Test: Same student can sign up for multiple different activities
        
        AAA Pattern:
        - ARRANGE: Prepare email and list of activities
        - ACT: Sign up for each activity
        - ASSERT: Verify student appears in all activities
        
        Real-world scenario:
        An active student joins multiple clubs and classes
        (e.g., Chess Club and Art Club).
        """
        # ARRANGE: Setup
        email = "active_student@mergington.edu"
        activities_to_join = ["Chess Club", "Art Club", "Science Club"]
        
        # ACT: Sign up for each activity
        for activity_name in activities_to_join:
            response = client.post(
                f"/activities/{activity_name}/signup",
                params={"email": email}
            )
            # ASSERT: Each signup succeeds
            assert response.status_code == 200, \
                f"Signup for {activity_name} should succeed"
        
        # ASSERT: Verify student is in all activities
        response = client.get("/activities")
        activities = response.json()
        
        for activity_name in activities_to_join:
            assert email in activities[activity_name]["participants"], \
                f"Student should be in {activity_name}"
    
    def test_student_unregister_from_one_activity_keeps_others(self, client, clean_activities):
        """
        Test: Unregistering from one activity doesn't affect others
        
        AAA Pattern:
        - ARRANGE: Student signs up for two activities
        - ACT: Unregister from first activity
        - ASSERT: Verify student removed from first but stays in second
        
        Real-world scenario:
        A student is in multiple activities but decides to drop one
        while keeping the others.
        """
        # ARRANGE: Setup
        email = "busy_student@mergington.edu"
        activity1 = "Drama Club"
        activity2 = "Debate Club"
        
        # ACT: Sign up for both activities
        client.post(
            f"/activities/{activity1}/signup",
            params={"email": email}
        )
        client.post(
            f"/activities/{activity2}/signup",
            params={"email": email}
        )
        
        # ASSERT: Verify signed up for both
        response = client.get("/activities")
        assert email in response.json()[activity1]["participants"], \
            "Should be in activity1"
        assert email in response.json()[activity2]["participants"], \
            "Should be in activity2"
        
        # ACT: Unregister from first activity
        client.delete(
            f"/activities/{activity1}/participants",
            params={"email": email}
        )
        
        # ASSERT: Verify removed from first but not second
        response = client.get("/activities")
        assert email not in response.json()[activity1]["participants"], \
            "Should be removed from activity1"
        assert email in response.json()[activity2]["participants"], \
            "Should still be in activity2"


class TestErrorRecoveryWorkflows:
    """Tests for error scenarios and recovery"""
    
    def test_recover_from_duplicate_error(self, client, clean_activities):
        """
        Test: After duplicate error, can sign up for different activity
        
        AAA Pattern:
        - ARRANGE: Try to sign up with duplicate email
        - ACT: Get error, then sign up for different activity
        - ASSERT: Verify second signup succeeds
        
        Real-world scenario:
        A student tries to sign up twice for Chess Club (error),
        then successfully signs up for a different activity.
        """
        # ARRANGE: Setup with duplicate attempt
        email = "confused_student@mergington.edu"
        activity1 = "Programming Class"
        activity2 = "Art Club"
        
        # ACT: Sign up for activity1
        response1 = client.post(
            f"/activities/{activity1}/signup",
            params={"email": email}
        )
        assert response1.status_code == 200, \
            "First signup should succeed"
        
        # ACT: Try to sign up again for same activity (should fail)
        response2 = client.post(
            f"/activities/{activity1}/signup",
            params={"email": email}
        )
        
        # ASSERT: Duplicate attempt fails
        assert response2.status_code == 400, \
            "Duplicate signup should fail"
        
        # ACT: Sign up for different activity
        response3 = client.post(
            f"/activities/{activity2}/signup",
            params={"email": email}
        )
        
        # ASSERT: Different activity signup succeeds
        assert response3.status_code == 200, \
            "Signup for different activity should succeed"
        
        # ASSERT: Verify correct registrations
        response = client.get("/activities")
        activities = response.json()
        assert email in activities[activity1]["participants"], \
            "Should be in activity1"
        assert email in activities[activity2]["participants"], \
            "Should be in activity2"
    
    def test_recover_from_not_found_error(self, client, clean_activities):
        """
        Test: After activity not found error, can sign up for valid activity
        
        AAA Pattern:
        - ARRANGE: Try to sign up for non-existent activity
        - ACT: Get 404, then sign up for valid activity
        - ASSERT: Verify valid signup succeeds
        
        Real-world scenario:
        A student mistyped an activity name, got an error,
        then successfully signs up for the correct activity.
        """
        # ARRANGE: Setup
        email = "typo_student@mergington.edu"
        
        # ACT: Try to sign up for non-existent activity
        response1 = client.post(
            f"/activities/Nonexistent Club/signup",
            params={"email": email}
        )
        
        # ASSERT: Get 404 error
        assert response1.status_code == 404, \
            "Should get 404 for nonexistent activity"
        
        # ACT: Sign up for real activity
        response2 = client.post(
            f"/activities/Science Club/signup",
            params={"email": email}
        )
        
        # ASSERT: Valid signup succeeds
        assert response2.status_code == 200, \
            "Valid signup should succeed"
        
        # ASSERT: Verify registration
        response = client.get("/activities")
        assert email in response.json()["Science Club"]["participants"], \
            "Should be in Science Club"
