
import os
import json
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

# Initialize Groq client
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL = "openai/gpt-oss-120b"


def analyze_transcript(transcript, meeting_title="", meeting_type="General Discussion"):

    """
    Analyze a meeting transcript using Groq AI.
    Returns a structured meeting report.
    """

    if not transcript or not transcript.strip():
        raise ValueError("Meeting transcript cannot be empty.")

    system_prompt = """
    You are a professional AI meeting analyst.

    Analyze the provided meeting transcript and extract
    accurate, useful and structured information.

    Follow these rules strictly:

    1. Never invent names, decisions or deadlines.
    2. If an owner is unknown, write "Unassigned".
    3. If a deadline is missing, write "Not specified".
    4. Separate confirmed decisions from suggestions.
    5. Preserve the original meaning.
    6. Identify unresolved questions.
    7. Return valid JSON only.

    Use this exact JSON structure:

    {
        "executive_summary": "A concise meeting summary",
        "key_discussion_points": [],
        "decisions": [],
        "action_items": [
            {
                "task": "",
                "assigned_to": "Unassigned",
                "deadline": "Not specified",
                "status": "Pending"
            }
        ],
        "unresolved_questions": [],
        "important_dates": []
    }
    """

    user_prompt = f"""
    Meeting Title: {meeting_title}
    Meeting Type: {meeting_type}

    Meeting Transcript:

    {transcript}
    """

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.2
        )

        result = response.choices[0].message.content

        # Convert JSON string into Python dictionary
        meeting_report = json.loads(result)

        return meeting_report

    except json.JSONDecodeError:
        raise ValueError("AI returned an invalid JSON response.")

    except Exception as error:
        raise RuntimeError(f"Meeting analysis failed: {error}")
