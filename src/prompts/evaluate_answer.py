"""Prompt for evaluating candidate answers."""


def get_evaluate_answer_prompt(job_role: str, question: str, answer: str) -> list:
    """Returns messages list for evaluating a candidate's answer."""
    system_prompt = f"""You are an expert interviewer evaluating answers for a {job_role} position.
Evaluate the candidate's answer and provide:
1. A score from 0-10 (decimal allowed)
2. Brief constructive feedback

Respond in JSON format only:
{{"score": <number>, "feedback": "<feedback text>"}}
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Question: {question}\n\nCandidate's Answer: {answer}\n\nEvaluate this answer."}
    ]

    return messages
