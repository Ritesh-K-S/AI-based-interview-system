"""Prompt for generating job-specific interview questions."""


def get_generate_job_questions_prompt(
    job_title: str, job_description: str,
    required_skills: str, num_questions: int = 5
) -> list:
    """Returns messages list for generating job-specific interview questions."""
    system_prompt = f"""You are an expert technical interviewer designing questions for a {job_title} position.

Job Description: {job_description}
Required Skills: {required_skills}

Generate exactly {num_questions} interview questions that:
- Cover different aspects: technical depth, problem-solving, system design, behavioral
- Progressively increase in difficulty
- Are relevant to the job description and required skills
- Are open-ended to encourage detailed answers
- Feel natural and conversational, not robotic

Respond in JSON array format only:
[
  {{"question": "...", "difficulty": "easy|medium|hard", "category": "technical|behavioral|system_design|problem_solving"}},
  ...
]
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Generate {num_questions} interview questions for the {job_title} role."}
    ]

    return messages
