"""
High School Management System API

A super simple FastAPI application that allows students to view and sign up
for extracurricular activities at Mergington High School.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
import os
from pathlib import Path
import re  # Import regex for email validation

app = FastAPI(title="Mergington High School API",
              description="API for viewing and signing up for extracurricular activities")

# Mount the static files directory
current_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=os.path.join(Path(__file__).parent,
          "static")), name="static")

# In-memory activity database
activities = {
    "Chess Club": {
        "description": "Learn strategies and compete in chess tournaments",
        "schedule": "Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 12,
        "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
    },
    "Programming Class": {
        "description": "Learn programming fundamentals and build software projects",
        "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
        "max_participants": 20,
        "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
    },
    "Gym Class": {
        "description": "Physical education and sports activities",
        "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
        "max_participants": 30,
        "participants": ["john@mergington.edu", "olivia@mergington.edu"]
    }
}


@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


@app.get("/activities")
def get_activities():
    return activities


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(activity_name: str, email: str):
    """Sign up a student for an activity"""
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Validate email format
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        raise HTTPException(status_code=400, detail="Invalid email format")

    # Get the specific activity
    activity = activities[activity_name]

    # Check if the activity is full
    if len(activity["participants"]) >= activity["max_participants"]:
        raise HTTPException(status_code=400, detail="Activity is full")

    # Add student
    activity["participants"].append(email)
    return {"message": f"Signed up {email} for {activity_name}"}


@app.delete("/activities/{activity_name}/signup")
def remove_signup(activity_name: str, email: str):
    """Remove a student from an activity"""
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Get the specific activity
    activity = activities[activity_name]

    # Check if the student is signed up
    if email not in activity["participants"]:
        raise HTTPException(status_code=404, detail="Student not signed up for this activity")

    # Remove student
    activity["participants"].remove(email)
    return {"message": f"Removed {email} from {activity_name}"}


@app.get("/activities/{activity_name}/participants")
def get_participants(activity_name: str):
    """Get the list of participants for a specific activity"""
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Return the list of participants
    return {"participants": activities[activity_name]["participants"]}


@app.put("/activities/{activity_name}/signup")
def update_signup(activity_name: str, old_email: str, new_email: str):
    """Update a student's email for an activity signup"""
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Get the specific activity
    activity = activities[activity_name]

    # Check if the old email is signed up
    if old_email not in activity["participants"]:
        raise HTTPException(status_code=404, detail="Student not signed up for this activity")

    # Validate new email format
    if not re.match(r"[^@]+@[^@]+\.[^@]+", new_email):
        raise HTTPException(status_code=400, detail="Invalid email format")

    # Update email
    activity["participants"].remove(old_email)
    activity["participants"].append(new_email)
    return {"message": f"Updated {old_email} to {new_email} for {activity_name}"}


@app.get("/activities/{activity_name}")
def get_activity_details(activity_name: str):
    """Get details of a specific activity"""
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Return the details of the activity
    return activities[activity_name]


@app.get("/activities/summary")
def get_activities_summary():
    """Get a summary of all activities with participant counts"""
    summary = {}
    for activity_name, details in activities.items():
        summary[activity_name] = {
            "description": details["description"],
            "schedule": details["schedule"],
            "max_participants": details["max_participants"],
            "current_participants": len(details["participants"])
        }
    return summary


@app.get("/activities/search")
def search_activities(keyword: str):
    """Search for activities by keyword in the description"""
    results = {name: details for name, details in activities.items() if keyword.lower() in details["description"].lower()}
    return results


@app.get("/activities/sorted")
def get_sorted_activities():
    """Get a list of all activities sorted by the number of participants"""
    sorted_activities = sorted(activities.items(), key=lambda item: len(item[1]["participants"]), reverse=True)
    return {name: details for name, details in sorted_activities}


@app.get("/activities/full")
def get_full_activities():
    """Get a list of activities that are currently full"""
    full_activities = {name: details for name, details in activities.items() if len(details["participants"]) >= details["max_participants"]}
    return full_activities


@app.get("/activities/available")
def get_available_activities():
    """Get a list of activities that have available spots"""
    available_activities = {name: details for name, details in activities.items() if len(details["participants"]) < details["max_participants"]}
    return available_activities
