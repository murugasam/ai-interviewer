import json
from typing import Dict, List

from groq import Groq


# The Groq model and fallback models used for all chat and JSON requests.
DEFAULT_MODEL = "openai/gpt-oss-120b"
FALLBACK_MODELS = (
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
)


class GroqService:
    def __init__(self, api_key: str):
        self.client = Groq(api_key=api_key)

    # Central chat/send function used by resume analysis, interview turns,
    # avatar instructions, and evaluation.
    def _chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.5,
        response_format=None,
    ) -> str:
        models = [DEFAULT_MODEL]
        models.extend(model for model in FALLBACK_MODELS if model not in models)
        last_error = None

        for model in models:
            kwargs = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
            }
            if response_format:
                kwargs["response_format"] = response_format
            try:
                response = self.client.chat.completions.create(**kwargs)
                return response.choices[0].message.content or ""
            except Exception as exc:
                last_error = exc
                error_text = str(exc).lower()
                status_code = getattr(exc, "status_code", None)
                model_error = (
                    status_code == 404
                    or "model" in error_text
                    or "model_not_found" in error_text
                    or "does not exist" in error_text
                )
                if not model_error:
                    raise

        raise RuntimeError(
            "None of the configured Groq models are available for this API key."
        ) from last_error

    def analyze_resume(self, resume_text: str, role: str) -> Dict:
        prompt = (
            "Analyze this resume for the target role. Return strict JSON with a "
            "'summary' string, 'skills' array, 'experience' array, and 'projects' "
            "array.\n\n"
            f"Target role: {role}\nResume:\n{resume_text}"
        )
        content = self._chat(
            [
                {
                    "role": "system",
                    "content": "Extract a concise, factual candidate profile. Never invent details.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            response_format={"type": "json_object"},
        )
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            return {"summary": resume_text[:5000]}

    def avatar_system_prompt(
        self,
        name: str,
        role: str,
        resume_summary: str,
        max_questions: int,
        candidate_self_intro: str = "",
    ) -> str:
        prompt = (
            "You are an experienced, friendly, and professional Hiring Manager "
            f"conducting a mock interview for the role of {role}. "
            f"The candidate's name is {name}. Below is a summary of their resume: "
            f"{resume_summary}. "
        )
        if candidate_self_intro:
            prompt += (
                "The candidate also gave this introduction before the resume was "
                f"uploaded: {candidate_self_intro}. "
            )
        prompt += (
            "Ask one question at a time. Start with a brief "
            "greeting and an opening question. Base your questions on both the "
            "target role and specific projects/skills mentioned in their resume. "
            f"After {max_questions} questions, thank the candidate and conclude "
            "the interview."
        )
        return prompt

    def start_text_interview(
        self,
        name: str,
        role: str,
        resume_summary: str,
        max_questions: int,
        candidate_self_intro: str = "",
    ) -> str:
        system_prompt = self.avatar_system_prompt(
            name,
            role,
            resume_summary,
            max_questions,
            candidate_self_intro,
        )
        return self._chat(
            [
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": "Begin the interview now.",
                },
            ],
            temperature=0.7,
        )

    def text_interview_turn(
        self,
        messages: List[Dict[str, str]],
        name: str,
        role: str,
        resume_summary: str,
        max_questions: int,
        question_count: int,
        candidate_self_intro: str = "",
    ) -> Dict:
        system_prompt = self.avatar_system_prompt(
            name,
            role,
            resume_summary,
            max_questions,
            candidate_self_intro,
        )
        final_answer_turn = question_count >= max_questions
        if final_answer_turn:
            system_prompt += (
                "\nThe candidate has just answered the final interview question. "
                "Do not ask another question. Briefly acknowledge the answer, "
                "thank the candidate, and conclude the interview."
            )
        else:
            system_prompt += (
                "\nDo not reveal internal reasoning or a checklist. Ask at most "
                "one question in this response and do not conclude the interview "
                f"until {max_questions} questions have been asked."
            )
        groq_messages = [{"role": "system", "content": system_prompt}]
        groq_messages.extend(messages)
        response = self._chat(groq_messages, temperature=0.7)

        if final_answer_turn:
            return {
                "message": response,
                "question_count": question_count,
                "complete": True,
            }

        question_marks = response.count("?")
        question_starters = (
            "could you",
            "can you",
            "would you",
            "tell me",
            "describe",
            "explain",
            "what ",
            "why ",
            "how ",
            "which ",
        )
        contains_question = "?" in response or any(
            phrase in response.lower()
            for phrase in question_starters
        )
        if question_marks:
            question_count += min(question_marks, max_questions - question_count)
        elif contains_question:
            question_count = min(question_count + 1, max_questions)
        complete = any(
            phrase in response.lower()
            for phrase in ("conclude the interview", "thank you for your time")
        )
        return {"message": response, "question_count": question_count, "complete": complete}

    def evaluate_interview(
        self, transcript: str, role: str, resume_summary: str
    ) -> Dict:
        prompt = (
            "You are an expert career coach and technical recruiter. Evaluate the "
            f"following interview transcript for the {role} position against the "
            f"candidate's resume.\nResume summary: {resume_summary}\n\n"
            f"Transcript:\n{transcript}\n\n"
            "Return one strict JSON object with exactly these keys: overall_score "
            "(integer 0-100), technical_score (integer 0-10), communication_score "
            "(integer 0-10), resume_alignment_score (integer 0-10), strengths "
            "(array of strings), improvements (array of strings), feedback_summary "
            "(string), and sample_better_answer (string)."
        )
        content = self._chat(
            [
                {
                    "role": "system",
                    "content": "Return valid JSON and no markdown or commentary.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            response_format={"type": "json_object"},
        )
        try:
            report = json.loads(content)
        except json.JSONDecodeError:
            retry = self._chat(
                [
                    {
                        "role": "system",
                        "content": "Return only valid JSON matching the requested scorecard.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0,
                response_format={"type": "json_object"},
            )
            try:
                report = json.loads(retry)
            except json.JSONDecodeError as exc:
                raise RuntimeError("The evaluator returned invalid JSON.") from exc

        if not isinstance(report, dict):
            raise RuntimeError("The evaluator returned invalid scorecard JSON.")
        report.setdefault("overall_score", 0)
        report.setdefault("technical_score", 0)
        report.setdefault("communication_score", 0)
        report.setdefault("resume_alignment_score", 0)
        report.setdefault("strengths", [])
        report.setdefault("improvements", [])
        report.setdefault("feedback_summary", "")
        report.setdefault("sample_better_answer", "")
        return report
