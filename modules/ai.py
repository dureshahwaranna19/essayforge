import json
from groq import Groq

DEFAULT_MODEL = "openai/gpt-oss-120b"

RUBRIC = {
    "Topic understanding and relevance": 10,
    "Thesis and central argument": 10,
    "Outline and organization": 10,
    "Critical analysis": 20,
    "Evidence and examples": 15,
    "Coherence and paragraph development": 10,
    "Grammar and sentence construction": 10,
    "Vocabulary and expression": 5,
    "Introduction and conclusion": 10,
}

class GroqCoach:
    def __init__(self, api_key="", model=DEFAULT_MODEL):
        self.api_key = api_key
        self.model = model
        self.client = Groq(api_key=api_key) if api_key else None

    @property
    def available(self):
        return self.client is not None

    def ask_json(self, system, user, max_tokens=3500):
        if not self.client:
            raise RuntimeError("Groq API key is missing. Add GROQ_API_KEY in Streamlit secrets.")
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system + "\nReturn valid JSON only. Do not use markdown fences."},
                {"role": "user", "content": user},
            ],
            temperature=0.2,
            max_completion_tokens=max_tokens,
            response_format={"type": "json_object"},
        )
        raw = response.choices[0].message.content
        try:
            return json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"AI returned invalid JSON: {exc}") from exc

    def evaluate(self, text, task_type, topic=""):
        rubric_text = "\n".join(f"- {k}: {v} marks" for k, v in RUBRIC.items())
        system = f"""
You are a rigorous CSS/CCE English essay examiner and writing pedagogue.
Be candid, specific, fair and evidence-based. Do not flatter. Do not invent facts,
statistics, quotations, citations or official exam marks. Distinguish language quality
from factual accuracy. If evidence cannot be verified from the submitted text, label
it 'unverified' rather than assuming it is true.
For a short introduction or paragraph, do NOT pretend it is a complete essay. Score
only the relevant dimensions and explain that the full-essay rubric is not applicable.
Full-essay rubric (100-point internal training rubric, NOT official FPSC/SPSC):
{rubric_text}
Return JSON with keys:
task_type, overall_score (number or null), score_note, strengths (array),
priority_weaknesses (array of objects with issue, quoted_text, why_it_hurts, fix),
grammar_errors (array of objects with original, correction, rule),
argument_analysis (array), evidence_issues (array), structure_feedback (array),
rewrite_tasks (array), next_practice (array), examiner_verdict (string).
Keep feedback practical. Quote only short excerpts from the user's text.
"""
        user = f"Task type: {task_type}\nTopic: {topic or 'Not specified'}\n\nStudent submission:\n{text}"
        return self.ask_json(system, user, max_tokens=4500)

    def generate_topics(self, category, difficulty, count=5):
        system = """You are a CSS/CCE essay topic curator. Generate realistic analytical essay prompts.
Do not claim a topic appeared in an official past paper unless verified. Return JSON:
{"topics":[{"title":"","category":"","difficulty":"","essay_type":"","central_question":"","dimensions":[],"preparation_task":""}]}"""
        user = f"Generate {count} topics. Category: {category}. Difficulty: {difficulty}. Keep topics debatable and suitable for competitive essay practice."
        return self.ask_json(system, user, max_tokens=2500)

    def coach_task(self, mode, topic, draft):
        system = """You are a demanding but constructive writing mentor. Do not write the student's work for them.
Use Socratic questions, targeted hints, and one manageable revision task. Return JSON:
{"diagnosis":"","questions":[],"hints":[],"exercise":"","success_criteria":[]}"""
        return self.ask_json(system, f"Mode: {mode}\nTopic: {topic}\nStudent work:\n{draft}", max_tokens=1800)

    def article_questions(self, article_text):
        system = """You are a critical reading coach. Do not summarize the article for the student.
Return JSON: {"central_claim_question":"","evidence_question":"","assumptions_question":"",
"counterargument_question":"","essay_application_question":""}"""
        return self.ask_json(system, article_text[:12000], max_tokens=1000)
