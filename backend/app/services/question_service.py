import json
import os
import re

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

if not OPENROUTER_API_KEY:
    raise RuntimeError("OPENROUTER_API_KEY is not set")


client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)


MODEL = "openrouter/free"


def clean_json_response(content: str) -> str:
    """
    Remove common markdown formatting around JSON.
    """

    if not content:
        return ""

    content = content.strip()

    # Remove ```json ... ```
    content = re.sub(
        r"^```(?:json)?\s*",
        "",
        content,
        flags=re.IGNORECASE,
    )

    content = re.sub(
        r"\s*```$",
        "",
        content,
        flags=re.IGNORECASE,
    )

    content = content.strip()

    # Extract outer JSON object if the model
    # added surrounding text.
    start = content.find("{")
    end = content.rfind("}")

    if start != -1 and end != -1:
        content = content[start:end + 1]

    return content


def generate_follow_up_question(
    query: str,
    legal_analysis: str,
    sections: list,
):
    """
    Generate one targeted follow-up question based on:

    1. User's current situation
    2. Retrieved BNS provisions
    3. Existing legal analysis

    This service does NOT provide legal advice.
    """

    context = "\n\n".join(
        [
            (
                f"Section {section['section']}\n"
                f"Heading: {section['heading']}\n"
                f"Page: {section['page']}\n"
                f"Text:\n{section['text']}"
            )
            for section in sections
        ]
    )

    prompt = f"""
You are the fact-gathering component of an
Indian legal information system.

Your job is to identify whether one additional
fact would materially improve the legal analysis.

You are NOT providing legal advice.

USER SITUATION:
{query}

CURRENT LEGAL ANALYSIS:
{legal_analysis}

RETRIEVED BNS PROVISIONS:
{context}

Your task:

1. Examine the user's situation.

2. Examine the retrieved BNS provisions.

3. Examine the current legal analysis.

4. Identify the most important factual uncertainty.

5. Determine whether resolving that uncertainty
   could materially change which BNS provision is
   most relevant.

6. If an important uncertainty exists, ask exactly
   ONE clear follow-up question.

7. If no important uncertainty remains, indicate
   that no further question is necessary.

IMPORTANT RULES:

- Do not invent facts.
- Do not assume facts that the user has not provided.
- Do not ask about irrelevant details.
- Do not ask multiple questions in one question.
- Do not repeat information already provided.
- Do not ask the user to identify a legal section.
- Do not give legal advice.
- Do not determine guilt or innocence.
- Prefer questions that distinguish between
  closely related provisions.
- Use simple language that an ordinary user can understand.

For example:

If the retrieved provisions include Theft and Snatching,
and the user's description does not establish how the
property was taken, ask whether it was suddenly, quickly,
or forcibly grabbed.

If the distinction depends on whether there was a threat,
ask whether the person was threatened.

If the distinction depends on entrusted property,
ask whether the property had previously been entrusted
to the other person.

Return ONLY valid JSON.

If another question is useful, return:

{{
    "needs_follow_up": true,
    "question": "One clear question",
    "reason": "Brief explanation of why this fact matters",
    "options": [
        "Possible answer",
        "Possible answer",
        "I'm not sure"
    ]
}}

If no further question is necessary, return:

{{
    "needs_follow_up": false,
    "question": "",
    "reason": "",
    "options": []
}}

Do not use markdown.
Do not wrap the JSON in code fences.
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        temperature=0.1,
    )

    content = response.choices[0].message.content

    print(
        "\n========== FOLLOW-UP QUESTION =========="
    )
    print(content)
    print(
        "========================================\n"
    )

    if not content:
        return {
            "needs_follow_up": False,
            "question": "",
            "reason": "",
            "options": [],
        }

    content = clean_json_response(content)

    try:
        result = json.loads(content)

    except json.JSONDecodeError as error:

        print(
            "Follow-up question JSON parsing failed:"
        )
        print(error)

        return {
            "needs_follow_up": False,
            "question": "",
            "reason": "",
            "options": [],
        }

    return {
        "needs_follow_up": bool(
            result.get(
                "needs_follow_up",
                False,
            )
        ),

        "question": result.get(
            "question",
            "",
        ),

        "reason": result.get(
            "reason",
            "",
        ),

        "options": result.get(
            "options",
            [],
        ),
    }