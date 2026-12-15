import pymupdf
import re
import json
from pathlib import Path

PDF_PATH = "data/BNS.pdf"
OUTPUT_PATH = "output/bns_sections.json"
ACT_NAME = "Bharatiya Nyaya Sanhita, 2023"
MAX_SECTION = 358

def extract_pages(pdf_path):
    doc = pymupdf.open(pdf_path)
    pages = []

    for page_number, page in enumerate(doc, start=1):
        pages.append({
            "page": page_number,
            "text": page.get_text("text")
        })

    doc.close()
    return pages

def clean_text(text):
    text = text.replace("\r", "")
    text = re.sub(r"(?m)^\s*\d{1,3}\s*$", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def find_act_start(pages):
    for page in pages:
        text = page["text"]

        if (
            "THE BHARATIYA NYAYA SANHITA, 2023" in text
            and "BE it enacted by Parliament" in text
        ):
            return page["page"]

    raise ValueError(
        "Could not find beginning of the actual BNS Act."
    )

def build_full_text(pages, start_page):
    parts = []

    for page in pages:
        if page["page"] < start_page:
            continue

        text = clean_text(page["text"])

        if text:
            parts.append(
                f"\n[PAGE:{page['page']}]\n{text}"
            )

    return "\n".join(parts)

def remove_back_matter(full_text):
    markers = [
        "STATEMENT OF OBJECTS AND REASONS",
        "NOTES ON CLAUSES",
        "MEMORANDUM REGARDING DELEGATED LEGISLATION",
        "MEMORANDUM REGARDING FINANCIAL IMPLICATIONS"
    ]

    positions = [
        full_text.find(marker)
        for marker in markers
        if full_text.find(marker) != -1
    ]

    if positions:
        cutoff = min(positions)

        print(
            f"Back matter detected at character position {cutoff}."
        )

        return full_text[:cutoff]

    return full_text

def extract_heading(section_text, section_number):
    text = re.sub(
        rf"^\s*{section_number}\.\s*",
        "",
        section_text,
        count=1
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    ).strip()

    match = re.search(
        r"(.*?)\s*[—–-]{1,2}\s*(?=(?:\(\d+\)|Whoever\b|A person\b|The\b|Nothing\b|Any\b|Wherever\b|In\b|If\b|For\b|Every\b|No\b|Such\b|When\b))",
        text
    )

    if match:
        return match.group(1).strip(" .—–-")

    return text.split("—", 1)[0].strip(" .—–-")

def extract_sections(full_text):
    pattern = re.compile(
        r"(?m)^[ \t]*(\d{1,3})\.(?=[ \t]|[—–-])"
    )

    matches = list(pattern.finditer(full_text))
    sections = []

    for i, match in enumerate(matches):
        section_number = int(match.group(1))

        if not 1 <= section_number <= MAX_SECTION:
            continue

        start = match.start()

        if i + 1 < len(matches):
            end = matches[i + 1].start()
        else:
            end = len(full_text)

        section_text = full_text[start:end].strip()

        page_matches = re.findall(
            r"\[PAGE:(\d+)\]",
            full_text[:start]
        )

        page = (
            int(page_matches[-1])
            if page_matches
            else None
        )

        section_text = re.sub(
            r"\[PAGE:\d+\]",
            "",
            section_text
        )

        section_text = clean_text(section_text)

        heading = extract_heading(
            section_text,
            section_number
        )

        sections.append({
            "act": ACT_NAME,
            "section": section_number,
            "heading": heading,
            "page": page,
            "text": section_text,
            "source_version": "As on 6th October, 2025"
        })

    return sections

def remove_duplicate_sections(sections):
    section_map = {}

    for section in sections:
        number = section["section"]

        if number not in section_map:
            section_map[number] = section
        else:
            existing = section_map[number]

            print(
                f"WARNING: Duplicate section {number} detected."
            )
            print(f"Existing page: {existing['page']}")
            print(f"New page: {section['page']}")

            if (
                existing["page"] is not None
                and section["page"] is not None
                and section["page"] < existing["page"]
            ):
                section_map[number] = section

    return [
        section_map[number]
        for number in sorted(section_map)
    ]

def validate_sections(sections):
    print("\n========== VALIDATION ==========")

    numbers = [
        s["section"]
        for s in sections
    ]

    print(
        f"Sections detected: {len(numbers)}"
    )

    missing = [
        n
        for n in range(1, MAX_SECTION + 1)
        if n not in numbers
    ]

    if missing:
        print(
            f"WARNING: {len(missing)} sections missing."
        )
        print("Missing:", missing)
    else:
        print("✓ All 358 sections detected.")

    duplicates = sorted({
        n for n in numbers
        if numbers.count(n) > 1
    })

    if duplicates:
        print(
            "WARNING: Duplicate sections:",
            duplicates
        )
    else:
        print(
            "✓ No duplicate section numbers."
        )

    if numbers != sorted(numbers):
        print(
            "WARNING: Sections are not in numerical order."
        )
    else:
        print(
            "✓ Sections are in numerical order."
        )

    empty_sections = [
        s["section"]
        for s in sections
        if not s["text"].strip()
    ]

    if empty_sections:
        print(
            "WARNING: Empty sections:",
            empty_sections
        )
    else:
        print("✓ No empty sections.")

    missing_headings = [
        s["section"]
        for s in sections
        if not s["heading"].strip()
    ]

    if missing_headings:
        print(
            "WARNING: Sections without headings:",
            missing_headings
        )
    else:
        print(
            "✓ All sections have headings."
        )

    previous_page = None
    page_errors = []

    for section in sections:
        page = section["page"]

        if page is None:
            continue

        if (
            previous_page is not None
            and page < previous_page
        ):
            page_errors.append({
                "section": section["section"],
                "page": page,
                "previous_page": previous_page
            })

        previous_page = page

    if page_errors:
        print(
            "WARNING: Page order problems:"
        )

        for error in page_errors:
            print(
                f"Section {error['section']}: "
                f"page {error['page']} < "
                f"previous page {error['previous_page']}"
            )
    else:
        print(
            "✓ Page numbers are in order."
        )

    print(
        "================================"
    )

def save_json(data, output_path):
    Path(output_path).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=2
        )

def main():
    print("Opening BNS PDF...")

    pages = extract_pages(
        PDF_PATH
    )

    print(
        f"Total PDF pages: {len(pages)}"
    )

    print(
        "\nFinding actual Act text..."
    )

    start_page = find_act_start(
        pages
    )

    print(
        f"Actual Act starts around page {start_page}"
    )

    print(
        "\nBuilding document text..."
    )

    full_text = build_full_text(
        pages,
        start_page
    )

    print(
        f"Extracted characters: "
        f"{len(full_text):,}"
    )

    print(
        "\nRemoving back matter..."
    )

    full_text = remove_back_matter(
        full_text
    )

    print(
        f"Characters after cutoff: "
        f"{len(full_text):,}"
    )

    print(
        "\nExtracting sections..."
    )

    sections = extract_sections(
        full_text
    )

    print(
        f"Raw sections detected: "
        f"{len(sections)}"
    )

    print(
        "\nRemoving duplicates..."
    )

    sections = remove_duplicate_sections(
        sections
    )

    print(
        f"Final sections: "
        f"{len(sections)}"
    )

    validate_sections(
        sections
    )

    save_json(
        sections,
        OUTPUT_PATH
    )

    print(
        f"\n✓ Saved to: {OUTPUT_PATH}"
    )

if __name__ == "__main__":
    main()