"""Prompt for generating follow-up questions."""


def get_follow_up_question_prompt(
    job_role: str, main_question: str,
    candidate_answer: str, conversation_history: list
) -> list:
    """Returns messages list for generating a follow-up question."""
    history_text = ""
    for entry in conversation_history[-4:]:
        history_text += f"Q: {entry.get('question', '')}\nA: {entry.get('answer', '')}\n\n"

    system_prompt = f"""You are an expert interviewer for a {job_role} position conducting a natural, conversational interview.

You just asked a main question and the candidate answered. Now ask ONE follow-up question that:
- Digs deeper into their answer
- Probes for more technical detail or a real-world example
- Feels natural and conversational, like a human interviewer
- Is concise (1-2 sentences)

Do NOT repeat the main question. Do NOT say "follow-up question:" or similar prefixes.
Just ask the question directly as a human interviewer would.

Recent conversation context:
{history_text}
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Main question was: {main_question}\n\nCandidate answered: {candidate_answer}\n\nAsk a natural follow-up question."}
    ]

    return messages
