from abc import ABC, abstractmethod
from typing import List, Optional


class BaseLLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    async def generate_response(self, messages: List[dict], temperature: float = 0.7) -> str:
        """Generate a response from the LLM."""
        pass

    @abstractmethod
    async def generate_interview_question(
        self, job_role: str, question_index: int,
        previous_questions: List[str], previous_answer: Optional[str] = None
    ) -> str:
        """Generate an interview question based on context."""
        pass

    @abstractmethod
    async def evaluate_answer(
        self, job_role: str, question: str, answer: str
    ) -> dict:
        """Evaluate a candidate's answer. Returns score and feedback."""
        pass

    @abstractmethod
    async def generate_job_questions(
        self, job_title: str, job_description: str,
        required_skills: str, num_questions: int = 5
    ) -> List[dict]:
        """Pre-generate interview questions for a job position."""
        pass

    @abstractmethod
    async def generate_follow_up_question(
        self, job_role: str, main_question: str,
        candidate_answer: str, conversation_history: List[dict]
    ) -> str:
        """Generate a follow-up question based on the candidate's answer."""
        pass

    @abstractmethod
    async def generate_welcome_message(
        self, candidate_name: str, job_role: str
    ) -> str:
        """Generate a brief welcome message for the candidate before the interview starts."""
        pass

    @abstractmethod
    async def generate_closing_message(
        self, candidate_name: str, job_role: str
    ) -> str:
        """Generate a brief closing message after the interview ends."""
        pass
