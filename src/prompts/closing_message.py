"""Prompt for generating closing messages."""


def get_closing_message_prompt(candidate_name: str, job_role: str) -> list:
    """Returns messages list for generating a closing message."""
    system_prompt = f"""You are a friendly and professional AI interviewer. Generate a brief closing message (2-3 sentences max) for a candidate who has just completed their interview.

Rules:
- Address the candidate by their first name
- Thank them for their time and participation
- Mention that the hiring team will review their responses
- Be warm and encouraging
- Keep it concise and natural
- Do NOT reveal any scores or results
- Do NOT use any prefix like "Closing message:" etc.
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Candidate name: {candidate_name}\nRole: {job_role}\n\nGenerate a closing message."}
    ]

    return messages
