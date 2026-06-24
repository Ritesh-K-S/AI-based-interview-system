"""Prompt for generating interview questions."""
import json
from typing import List, Optional


def get_interview_question_prompt(
    job_role: str, question_index: int,
    previous_questions: List[str], previous_answer: Optional[str] = None
) -> list:
    """Returns messages list for generating an interview question."""
    system_prompt = f"""You are an expert technical interviewer for a {job_role} position at a top IT company.
Your role is to conduct a professional, conversational interview.

Rules:
- Ask one question at a time
- Questions should progressively increase in difficulty
- If the candidate gave a previous answer, you may ask a follow-up or move to a new topic
- Be professional but friendly
- Keep questions concise and clear
- Cover: technical skills, problem-solving, system design, behavioral aspects
- Question {question_index} of the interview

Previous questions asked: {json.dumps(previous_questions) if previous_questions else 'None - this is the first question'}
"""

    messages = [{"role": "system", "content": system_prompt}]

    if previous_answer:
        messages.append({
            "role": "user",
            "content": f"The candidate's previous answer was: {previous_answer}\n\nNow ask the next question."
        })
    else:
        messages.append({
            "role": "user",
            "content": "Start the interview with an appropriate opening question."
        })

    return messages
