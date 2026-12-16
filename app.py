
from flask import Flask, request, jsonify, render_template
from config import Config
from services.ai_service import analyze_transcript
from database.db import (
    init_db,
    save_meeting,
    get_all_meetings,
    get_meeting,
    delete_meeting,
    get_action_items,
    update_action_item
)

app = Flask(__name__)
app.config.from_object(Config)
# Initialize database tables
init_db()


# Check configuration
if not app.config["GROQ_API_KEY"]:
    raise RuntimeError("GROQ_API_KEY is missing from .env")


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({
        "success": True,
        "message": "MeetBrief backend is running."
    }), 200


@app.route("/api/analyze", methods=["POST"])
def analyze():

    try:
        # Receive data from frontend
        data = request.get_json()

        if not data:
            return jsonify({
                "error": "No input data received."
            }), 400

        transcript = data.get("transcript", "")
        meeting_title = data.get("meeting_title", "")
        meeting_type = data.get(
            "meeting_type",
            "General Discussion"
        )

        # Validate input types
        if not isinstance(transcript, str):
            return jsonify({
                "error": "Transcript must be a text value."
            }), 400

        if not isinstance(meeting_title, str):
            return jsonify({
                "error": "Meeting title must be a text value."
            }), 400

        if not isinstance(meeting_type, str):
            return jsonify({
                "error": "Meeting type must be a text value."
            }), 400

        # Remove unnecessary whitespace
        transcript = transcript.strip()
        meeting_title = meeting_title.strip()
        meeting_type = meeting_type.strip()

        # Validate meeting metadata
        if len(meeting_title) > 150:
            return jsonify({
                "error": "Meeting title cannot exceed 150 characters."
            }), 400

        if len(meeting_type) > 100:
            return jsonify({
                "error": "Meeting type cannot exceed 100 characters."
            }), 400

        if not meeting_type:
            meeting_type = "General Discussion"

        # Validate transcript
        if not transcript:
            return jsonify({
                "error": "Please provide a meeting transcript."
            }), 400

        if len(transcript) > 100000:
            return jsonify({
                "error": "Transcript is too long."
            }), 400

        # Call our AI service
        report = analyze_transcript(
            transcript=transcript,
            meeting_title=meeting_title,
            meeting_type=meeting_type
        )

        # Save generated report in SQLite
        meeting_id = save_meeting(
            title=meeting_title or "Untitled Meeting",
            meeting_type=meeting_type,
            meeting_date=data.get("meeting_date", ""),
            participants=data.get("participants", ""),
            transcript=transcript,
            report=report
        )

        return jsonify({
            "success": True,
            "meeting_id": meeting_id,
            "report": report
        }), 200

    except ValueError as error:
        return jsonify({
            "error": str(error)
        }), 400

    except Exception as error:
        app.logger.exception("Meeting analysis failed")

        return jsonify({
            "error": "Something went wrong while analyzing the meeting."
        }), 500


# Get all saved meetings
@app.route("/api/meetings", methods=["GET"])
def meeting_history():

    search = request.args.get("search", "").strip()

    if len(search) > 100:
        return jsonify({
            "error": "Search query is too long."
        }), 400

    meetings = get_all_meetings(search)

    return jsonify({
        "success": True,
        "meetings": meetings
    }), 200


# Get one specific meeting
@app.route("/api/meetings/<int:meeting_id>", methods=["GET"])
def meeting_details(meeting_id):

    meeting = get_meeting(meeting_id)

    if meeting is None:
        return jsonify({
            "error": "Meeting not found."
        }), 404

    return jsonify({
        "success": True,
        "meeting": meeting
    }), 200


# Delete a meeting
@app.route("/api/meetings/<int:meeting_id>", methods=["DELETE"])
def remove_meeting(meeting_id):

    deleted = delete_meeting(meeting_id)

    if not deleted:
        return jsonify({
            "error": "Meeting not found."
        }), 404

    return jsonify({
        "success": True,
        "message": "Meeting deleted successfully."
    }), 200


# Get and filter action items
@app.route("/api/action-items", methods=["GET"])
def action_items_list():

    status = request.args.get("status", "")
    meeting_id = request.args.get("meeting_id", type=int)

    if meeting_id is not None and meeting_id < 1:
        return jsonify({
            "error": "Meeting ID must be a positive integer."
        }), 400

    allowed_statuses = [
        "Pending",
        "In Progress",
        "Completed"
    ]

    if status and status not in allowed_statuses:
        return jsonify({
            "error": "Invalid action item status."
        }), 400

    items = get_action_items(
        status=status,
        meeting_id=meeting_id
    )

    return jsonify({
        "success": True,
        "action_items": items
    }), 200


# Update an action item
@app.route("/api/action-items/<int:item_id>", methods=["PATCH"])
def edit_action_item(item_id):

    data = request.get_json()

    if not data:
        return jsonify({
            "error": "No update data received."
        }), 400

    task = data.get("task")
    status = data.get("status")

    if task is not None:
        if not isinstance(task, str) or not task.strip():
            return jsonify({
                "error": "Task description cannot be empty."
            }), 400

        task = task.strip()

    allowed_statuses = [
        "Pending",
        "In Progress",
        "Completed"
    ]

    if status is not None and status not in allowed_statuses:
        return jsonify({
            "error": "Invalid status."
        }), 400

    if task is None and status is None:
        return jsonify({
            "error": "Provide a task or status to update."
        }), 400

    updated = update_action_item(
        item_id=item_id,
        task=task,
        status=status
    )

    if not updated:
        return jsonify({
            "error": "Action item not found."
        }), 404

    return jsonify({
        "success": True,
        "message": "Action item updated successfully."
    }), 200


if __name__ == "__main__":
    app.run(debug=True)
