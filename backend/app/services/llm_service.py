
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

if not OPENROUTER_API_KEY:
    raise RuntimeError("OPENROUTER_API_KEY is not set")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
    timeout=60.0,
    max_retries=1,
)

MODEL = "openrouter/free"

# Resource limits
MAX_SECTIONS = 10
MAX_SECTION_CHARS = 1800
MAX_CONTEXT_CHARS = 20000
MAX_QUERY_CHARS = 3000
MAX_OUTPUT_TOKENS = 1200


def generate_legal_answer(query: str, sections: list):

    if not query or not query.strip():
        raise ValueError("Query cannot be empty")

    if not sections:
        return "No relevant BNS sections were retrieved."

    query = query.strip()[:MAX_QUERY_CHARS]

    # Limit the number and size of retrieved sections
    selected_sections = sections[:MAX_SECTIONS]

    context_parts = []
    total_chars = 0

    for section in selected_sections:

        text = str(section.get("text", ""))[:MAX_SECTION_CHARS]

        section_context = (
            f"Section {section.get('section', 'N/A')}\n"
            f"Heading: {section.get('heading', 'N/A')}\n"
            f"Page: {section.get('page', 'N/A')}\n"
            f"Text:\n{text}"
        )

        remaining = MAX_CONTEXT_CHARS - total_chars

        if remaining <= 0:
            break

        section_context = section_context[:remaining]

        context_parts.append(section_context)
        total_chars += len(section_context)

    context = "\n\n".join(context_parts)

    prompt = f"""
You are an Indian legal information assistant.

Answer the user's legal situation using ONLY the
Bharatiya Nyaya Sanhita provisions supplied below.

Do not invent sections, laws, penalties, or facts.

USER SITUATION:
{query}

RETRIEVED BNS SECTIONS:
{context}

Instructions:
1. Identify the most relevant BNS sections.
2. Explain why each section may be relevant.
3. Distinguish closely related sections when necessary.
4. Do not claim a section definitely applies when facts are insufficient.
5. Use only the supplied statutory text.
6. Mention section numbers.
7. If no retrieved section adequately addresses the situation,
   state that clearly.

Return your answer in this structure:

Most relevant sections:
- Section X — Heading
  Reason: ...

Other potentially relevant sections:
- Section Y — Heading
  Reason: ...

Explanation:
...

This is informational legal assistance, not a substitute
for advice from a qualified lawyer.
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.1,
        max_tokens=MAX_OUTPUT_TOKENS,
    )

    return response.choices[0].message.content
