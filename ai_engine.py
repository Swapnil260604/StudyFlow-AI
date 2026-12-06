import os
from pathlib import Path
from typing import List

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field


class Flashcard(BaseModel):
    question: str = Field(description="Exam-style conceptual or technical question.")
    answer: str = Field(description="Concise, accurate answer.")
    difficulty: str = Field(description="Easy, Medium, or Hard")


class ActionItem(BaseModel):
    task: str = Field(description="Assignment, deadline, or topic action item.")
    due_info: str = Field(description="Extracted date/deadline or 'Self-paced' if none mentioned.")
    priority: str = Field(description="High, Medium, or Low")


class StudyBlock(BaseModel):
    day: str = Field(description="Day label, e.g., Day 1, Day 2")
    focus_topic: str = Field(description="Main topic to cover")
    duration_minutes: int = Field(description="Recommended study duration in minutes")
    activity: str = Field(description="Specific study task")


class StudyWorkflowOutput(BaseModel):
    title: str = Field(description="Inferred lecture or syllabus title")
    executive_summary: str = Field(description="Clear 3-4 sentence overview of the document")
    key_concepts: List[str] = Field(description="5 to 8 core technical concepts or formulas")
    action_items: List[ActionItem] = Field(description="Extracted deadlines, assignments, and tasks")
    flashcards: List[Flashcard] = Field(description="6 to 10 high-yield active recall flashcards")
    study_schedule: List[StudyBlock] = Field(description="Prioritized multi-day study plan")


def generate_study_workflow(
    document_text: str,
    study_days: int,
    daily_hours: float,
    pdf_bytes: bytes | None = None,
) -> StudyWorkflowOutput:
    """Convert academic document text or a scanned PDF into a study workflow."""
    project_env = Path(__file__).resolve().parent.parent / ".env"
    load_dotenv(project_env)
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    placeholder_values = {
        "your_google_ai_studio_api_key_here",
        "<your_gemini_api_key>",
        "<gemini_api_key>",
    }
    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing. Add a valid key to the .env file.")
    if api_key in placeholder_values:
        raise ValueError("The Gemini API key is still a placeholder. Replace it in the .env file with a valid key.")

    client = genai.Client(api_key=api_key)
    prompt = f"""
Analyze the attached academic lecture notes or syllabus and build a complete student productivity workflow.
Create a realistic study plan spanning {study_days} days with approximately {daily_hours} hours per day.
Read document text, headings, tables, equations, assignments, exam dates, and other deadlines directly from the attachment.
Do not invent deadlines that are not present.

Extracted text fallback:
{document_text[:30000]}
"""

    contents = prompt
    if pdf_bytes:
        contents = [
            prompt,
            types.Part.from_bytes(data=pdf_bytes, mime_type="application/pdf"),
        ]

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=contents,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=StudyWorkflowOutput,
            temperature=0.3,
        ),
    )

    if not response.text:
        raise RuntimeError("Gemini returned no content.")

    return StudyWorkflowOutput.model_validate_json(response.text)
