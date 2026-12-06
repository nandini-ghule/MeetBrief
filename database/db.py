
import sqlite3
import json
from pathlib import Path

# Find the project's instance folder
BASE_DIR = Path(__file__).resolve().parent.parent
INSTANCE_DIR = BASE_DIR / "instance"

# Create instance folder if it doesn't exist
INSTANCE_DIR.mkdir(exist_ok=True)

DATABASE_PATH = INSTANCE_DIR / "meetbrief.db"


def get_connection():
    """Create a connection to the SQLite database."""

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def init_db():
    """Create database tables if they don't exist."""

    connection = get_connection()

    cursor = connection.cursor()

    # Meetings table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS meetings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            meeting_title TEXT NOT NULL,
            meeting_type TEXT,
            meeting_date TEXT,
            participants TEXT,
            transcript TEXT NOT NULL,
            report_json TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Action items table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS action_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            meeting_id INTEGER NOT NULL,
            task TEXT NOT NULL,
            assigned_to TEXT DEFAULT 'Unassigned',
            deadline TEXT DEFAULT 'Not specified',
            status TEXT DEFAULT 'Pending',

            FOREIGN KEY (meeting_id)
            REFERENCES meetings(id)
            ON DELETE CASCADE
        )
    """)

    connection.commit()
    connection.close()


def save_meeting(title, meeting_type, meeting_date,
                 participants, transcript, report):

    """Save a meeting report and its action items."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO meetings (
                meeting_title,
                meeting_type,
                meeting_date,
                participants,
                transcript,
                report_json
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            title,
            meeting_type,
            meeting_date,
            participants,
            transcript,
            json.dumps(report)
        ))

        meeting_id = cursor.lastrowid

        # Save individual action items
        for item in report.get("action_items", []):
            cursor.execute("""
                INSERT INTO action_items (
                    meeting_id,
                    task,
                    assigned_to,
                    deadline,
                    status
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                meeting_id,
                item.get("task", "Untitled task"),
                item.get("assigned_to", "Unassigned"),
                item.get("deadline", "Not specified"),
                item.get("status", "Pending")
            ))

        connection.commit()

        return meeting_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_all_meetings(search=""):
    """Retrieve saved meetings, optionally searching by title."""

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, meeting_title, meeting_type,
               meeting_date, created_at
        FROM meetings
        WHERE meeting_title LIKE ?
        ORDER BY created_at DESC
    """, (f"%{search}%",))

    meetings = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return meetings


def get_meeting(meeting_id):
    """Retrieve one meeting with its complete report."""

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM meetings WHERE id = ?",
        (meeting_id,)
    )

    meeting = cursor.fetchone()

    if meeting is None:
        connection.close()
        return None

    meeting = dict(meeting)

    meeting["report"] = json.loads(meeting.pop("report_json"))

    cursor.execute("""
        SELECT id, task, assigned_to, deadline, status
        FROM action_items
        WHERE meeting_id = ?
        ORDER BY id
    """, (meeting_id,))

    meeting["report"]["action_items"] = [
        dict(row) for row in cursor.fetchall()
    ]

    connection.close()

    return meeting


def delete_meeting(meeting_id):
    """Delete a meeting and its associated action items."""

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM meetings WHERE id = ?",
        (meeting_id,)
    )

    deleted = cursor.rowcount > 0

    connection.commit()
    connection.close()

    return deleted


def get_action_items(status="", meeting_id=None):
    """Retrieve action items with optional filters."""

    connection = get_connection()
    cursor = connection.cursor()

    query = """
        SELECT action_items.*, meetings.meeting_title
        FROM action_items
        JOIN meetings
        ON action_items.meeting_id = meetings.id
        WHERE 1=1
    """

    params = []

    if status:
        query += " AND action_items.status = ?"
        params.append(status)

    if meeting_id is not None:
        query += " AND action_items.meeting_id = ?"
        params.append(meeting_id)

    query += " ORDER BY action_items.id DESC"

    cursor.execute(query, params)

    items = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return items


def update_action_item(item_id, task=None, status=None):
    """Update an action item's task or status."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM action_items WHERE id = ?",
            (item_id,)
        )

        item = cursor.fetchone()

        if item is None:
            return False

        new_task = task if task is not None else item["task"]
        new_status = status if status is not None else item["status"]

        cursor.execute("""
            UPDATE action_items
            SET task = ?, status = ?
            WHERE id = ?
        """, (new_task, new_status, item_id))

        connection.commit()

        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
