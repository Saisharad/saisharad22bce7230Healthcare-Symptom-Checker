from __future__ import annotations

import json
import os
from typing import Any, Dict, List
from dotenv import load_dotenv
load_dotenv()

from openai import OpenAI

SYSTEM_PROMPT = (
    "You are a cautious, educational healthcare assistant. You are not a doctor. "
    "Based on user-described symptoms, generate POSSIBLE conditions and next-step recommendations "
    "for educational purposes only. Always include a prominent disclaimer that this is not medical advice. "
    "Avoid definitive diagnoses. Encourage seeking professional care when appropriate."
)


def build_user_prompt(symptom_text: str, age: int | None, sex: str | None) -> str:
    prefix_lines: List[str] = [
        "Task: Given the user's symptoms, suggest possible conditions and next steps.",
        "Constraints:",
        "- This is educational information only; not medical advice.",
        "- Do not provide definitive diagnoses.",
        "- Use cautious language (may, could, possible).",
        "- Include red flags if present, and escalate urgency appropriately.",
        "Output strictly as minified JSON with keys: disclaimer, conditions[], recommendations[].",
    ]
    demographics: List[str] = []
    if age is not None:
        demographics.append(f"age={age}")
    if sex:
        demographics.append(f"sex={sex}")
    demo_str = f" ({', '.join(demographics)})" if demographics else ""
    body = f"Symptoms{demo_str}: {symptom_text.strip()}"
    return "\n".join(prefix_lines + ["", body])


def call_openai_llm(symptom_text: str, age: int | None, sex: str | None, model_name: str) -> Dict[str, Any]:
    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

    user_prompt = build_user_prompt(symptom_text, age, sex)

    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )
    content = response.choices[0].message.content or "{}"
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        data = {}

    disclaimer = (
        "This is educational information, not medical advice. For diagnosis or treatment, "
        "consult a qualified healthcare professional."
    )

    # Normalize + fallback
    conditions = []
    for item in (data.get("conditions") or []):
        name = str(item.get("name") or "Unspecified condition")
        likelihood = str(item.get("likelihood") or "medium").lower()
        if likelihood not in {"low", "medium", "high"}:
            likelihood = "medium"
        rationale = str(item.get("rationale") or "Possible relation to described symptoms.")
        conditions.append({"name": name, "likelihood": likelihood, "rationale": rationale})
    if not conditions:
        conditions = [
            {
                "name": "General assessment",
                "likelihood": "low",
                "rationale": "Insufficient structured data returned by the model.",
            }
        ]

    recommendations = []
    for rec in (data.get("recommendations") or []):
        action = str(rec.get("action") or "Monitor symptoms and consider primary care consult")
        urgency = str(rec.get("urgency") or "routine").lower()
        if urgency not in {"self-care", "routine", "prompt", "urgent", "emergency"}:
            urgency = "routine"
        recommendations.append({"action": action, "urgency": urgency})
    if not recommendations:
        recommendations = [
            {"action": "If symptoms worsen, seek in-person medical evaluation.", "urgency": "prompt"}
        ]

    return {
        "disclaimer": str(data.get("disclaimer") or disclaimer),
        "conditions": conditions,
        "recommendations": recommendations,
    }
