from typing import Any

from app.llm.base import BaseLLM


class DemoEngine(BaseLLM):
    name = "demo-engine"
    mode = "demo"

    async def complete_json(
        self, system: str, payload: dict[str, Any], schema_hint: str = ""
    ) -> dict[str, Any]:
        task = payload.get("task", "")
        if task == "cover_letter":
            profile = payload.get("profile", {})
            job = payload.get("job", {})
            name = profile.get("full_name", "Candidate")
            role = job.get("title", "the role")
            company = job.get("company", "your team")
            skills = ", ".join(profile.get("skills", [])[:5])
            return {
                "content": (
                    f"Dear {company} hiring team,\n\n"
                    f"I am applying for the {role} position. My background includes {skills}. "
                    f"I have built Python APIs, React interfaces, and agent workflows, and I am excited "
                    f"to bring that experience to {company}.\n\n"
                    f"Thank you for your consideration.\n\nSincerely,\n{name}"
                ),
                "tone": payload.get("tone", "professional"),
                "mode": "demo",
            }
        if task == "extract":
            text = payload.get("text", "")
            return {
                "title": "Software Engineer",
                "company": "Unknown",
                "requirements": [],
                "preferred_skills": [],
                "mode": "demo",
                "text_length": len(text),
            }
        return {"mode": "demo", "task": task, "result": "deterministic demo output"}