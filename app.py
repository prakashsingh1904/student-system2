"""
app.py
--------
Flask backend for the Student Management System.

This exposes a small REST API that the frontend (templates/index.html)
talks to using fetch(), and it also serves that frontend page itself.
All student records are persisted to students_data.json on the server,
so data survives restarts and is shared by every visitor to the page.

NOTE: The original assignment asked for "core Python only, no Flask".
This file is a deliberate step beyond that assignment, built because
you asked to integrate the frontend with a real Python backend so the
whole thing can be deployed and shared via a link. The original
Student_Management_System/ (CLI) files are untouched and still work
exactly as before.

Run locally with:
    pip install -r requirements.txt
    python app.py
Then open http://127.0.0.1:5000 in your browser.
"""

import json
import os

from flask import Flask, jsonify, request, render_template

app = Flask(__name__)

# File where student records are permanently saved, in the same
# folder as this script.
DATA_FILE = "students_data.json"


def load_students():
    """
    Load the student list from the JSON data file on disk.
    Returns an empty list if the file doesn't exist yet or is corrupt,
    instead of crashing the server.
    """
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_students(students_list):
    """
    Write the current student list to the JSON data file on disk.
    Called after every successful add, update, or delete.
    """
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(students_list, file, indent=4)


# The in-memory list is loaded once when the server starts, and kept
# in sync with the JSON file after every change.
students = load_students()


def find_student(roll_number):
    """Return the student dict with this roll number, or None."""
    return next((s for s in students if s["roll"] == roll_number), None)


def validate_student(data, ignore_roll=None):
    """
    Validate a student payload coming from the frontend.
    Returns a dict of field -> error message. Empty dict means valid.
    `ignore_roll` lets update requests skip the "duplicate" check
    against the student's own existing roll number.
    """
    errors = {}

    roll = data.get("roll")
    name = (data.get("name") or "").strip()
    age = data.get("age")
    student_class = (data.get("cls") or "").strip()
    gender = data.get("gender")
    marks = data.get("marks")

    if not isinstance(roll, int) or roll <= 0:
        errors["roll"] = "Roll number must be a positive whole number."
    elif roll != ignore_roll and find_student(roll) is not None:
        errors["roll"] = "This roll number already exists."

    if not name:
        errors["name"] = "Name cannot be empty."

    if not isinstance(age, int) or age <= 0 or age > 100:
        errors["age"] = "Age must be a whole number between 1 and 100."

    if not student_class:
        errors["class"] = "Class cannot be empty."

    if gender not in ("M", "F", "O"):
        errors["gender"] = "Gender must be M, F, or O."

    if not isinstance(marks, (int, float)) or marks < 0 or marks > 100:
        errors["marks"] = "Marks must be a number between 0 and 100."

    return errors


# ---------------------------------------------------------------
# Page route - serves the frontend
# ---------------------------------------------------------------
@app.route("/")
def index():
    """Serve the single-page frontend."""
    return render_template("index.html")


# ---------------------------------------------------------------
# API routes - the frontend calls these with fetch()
# ---------------------------------------------------------------
@app.route("/api/students", methods=["GET"])
def get_students():
    """Return every student record as JSON."""
    return jsonify(students)


@app.route("/api/students", methods=["POST"])
def add_student():
    """Add a new student after validating the payload and roll uniqueness."""
    data = request.get_json(force=True, silent=True) or {}
    errors = validate_student(data)
    if errors:
        return jsonify({"errors": errors}), 400

    student = {
        "roll": data["roll"],
        "name": data["name"].strip(),
        "age": data["age"],
        "cls": data["cls"].strip(),
        "gender": data["gender"],
        "marks": data["marks"],
    }
    students.append(student)
    save_students(students)
    return jsonify(student), 201


@app.route("/api/students/<int:roll_number>", methods=["PUT"])
def update_student(roll_number):
    """Update an existing student's editable fields (roll number is fixed)."""
    student = find_student(roll_number)
    if student is None:
        return jsonify({"error": f"No student found with roll {roll_number}."}), 404

    data = request.get_json(force=True, silent=True) or {}
    data["roll"] = roll_number  # roll number can never change
    errors = validate_student(data, ignore_roll=roll_number)
    errors.pop("roll", None)
    if errors:
        return jsonify({"errors": errors}), 400

    student.update(
        {
            "name": data["name"].strip(),
            "age": data["age"],
            "cls": data["cls"].strip(),
            "gender": data["gender"],
            "marks": data["marks"],
        }
    )
    save_students(students)
    return jsonify(student)


@app.route("/api/students/<int:roll_number>", methods=["DELETE"])
def delete_student(roll_number):
    """Delete a student by roll number."""
    global students
    student = find_student(roll_number)
    if student is None:
        return jsonify({"error": f"No student found with roll {roll_number}."}), 404

    students = [s for s in students if s["roll"] != roll_number]
    save_students(students)
    return jsonify({"message": f"Student with roll {roll_number} deleted."})


if __name__ == "__main__":
    # debug=True gives auto-reload and better error pages during
    # development. Turn this off (debug=False) before deploying
    # to a real server.
    app.run(debug=True)
