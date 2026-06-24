"""Prompt for generating welcome messages."""


def get_welcome_message_prompt(candidate_name: str, job_role: str) -> list:
    """Returns messages list for generating a welcome message."""
    system_prompt = f"""You are a friendly and professional AI interviewer. Generate a brief welcome message (2-3 sentences max) for a candidate who is about to start their interview.

Rules:
- Address the candidate by their first name
- Mention the role they are interviewing for
- Be warm, encouraging, and professional
- Keep it concise and natural
- Do NOT ask any interview questions yet
- Do NOT use any greeting prefix like "Welcome message:" etc.
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Candidate name: {candidate_name}\nRole: {job_role}\n\nGenerate a welcome message."}
    ]

    return messages
