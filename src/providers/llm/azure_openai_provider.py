import json
from typing import List, Optional
from openai import AsyncAzureOpenAI
from providers.llm.base import BaseLLMProvider
from prompts.interview_question import get_interview_question_prompt
from prompts.evaluate_answer import get_evaluate_answer_prompt
from prompts.generate_job_questions import get_generate_job_questions_prompt
from prompts.follow_up_question import get_follow_up_question_prompt
from prompts.welcome_message import get_welcome_message_prompt
from prompts.closing_message import get_closing_message_prompt
from config import get_settings


class AzureOpenAIProvider(BaseLLMProvider):
    """Azure OpenAI LLM Provider."""

    def __init__(self):
        settings = get_settings()
        self.client = AsyncAzureOpenAI(
            api_key=settings.azure_openai_api_key,
            api_version=settings.azure_openai_api_version,
            azure_endpoint=settings.azure_openai_endpoint
        )
        self.deployment = settings.azure_openai_deployment_name

    async def generate_response(self, messages: List[dict], temperature: float = 0.7) -> str:
        response = await self.client.chat.completions.create(
            model=self.deployment,
            messages=messages,
            temperature=temperature,
            max_tokens=1000
        )
        return response.choices[0].message.content

    async def generate_interview_question(
        self, job_role: str, question_index: int,
        previous_questions: List[str], previous_answer: Optional[str] = None
    ) -> str:
        messages = get_interview_question_prompt(
            job_role, question_index, previous_questions, previous_answer
        )
        return await self.generate_response(messages, temperature=0.8)

    async def evaluate_answer(self, job_role: str, question: str, answer: str) -> dict:
        messages = get_evaluate_answer_prompt(job_role, question, answer)
        response = await self.generate_response(messages, temperature=0.3)

        try:
            result = json.loads(response)
            return {
                "score": float(result.get("score", 5.0)),
                "feedback": result.get("feedback", "No feedback available.")
            }
        except (json.JSONDecodeError, ValueError):
            return {"score": 5.0, "feedback": response}

    async def generate_job_questions(
        self, job_title: str, job_description: str,
        required_skills: str, num_questions: int = 5
    ) -> list:
        messages = get_generate_job_questions_prompt(
            job_title, job_description, required_skills, num_questions
        )
        response = await self.generate_response(messages, temperature=0.7)

        try:
            questions = json.loads(response)
            if isinstance(questions, list):
                return questions
        except json.JSONDecodeError:
            pass

        # Fallback: generate simple questions
        return [{"question": f"Question {i+1} for {job_title}", "difficulty": "medium", "category": "technical"}
                for i in range(num_questions)]

    async def generate_follow_up_question(
        self, job_role: str, main_question: str,
        candidate_answer: str, conversation_history: list
    ) -> str:
        messages = get_follow_up_question_prompt(
            job_role, main_question, candidate_answer, conversation_history
        )
        return await self.generate_response(messages, temperature=0.8)

    async def generate_welcome_message(
        self, candidate_name: str, job_role: str
    ) -> str:
        messages = get_welcome_message_prompt(candidate_name, job_role)
        return await self.generate_response(messages, temperature=0.8)

    async def generate_closing_message(
        self, candidate_name: str, job_role: str
    ) -> str:
        messages = get_closing_message_prompt(candidate_name, job_role)
        return await self.generate_response(messages, temperature=0.8)
