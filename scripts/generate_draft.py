#!/usr/bin/env python3
"""
SRE Newsletter Draft Generator
Generates newsletter drafts using Claude API based on rotating topics.
Drafts are saved to /drafts/ for human review before publishing to LinkedIn.
"""

import anthropic
import json
import os
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent
TOPICS_FILE = ROOT / "topics.json"
DRAFTS_DIR = ROOT / "drafts"
PUBLISHED_DIR = ROOT / "published"


def load_topics() -> dict:
    with open(TOPICS_FILE) as f:
        return json.load(f)


def pick_topic(topics: dict, override: str = None) -> dict:
    """Pick topic by override ID or rotate based on published count."""
    rotation = topics["rotation"]
    if override:
        for t in rotation:
            if t["id"] == override:
                return t
        raise ValueError(f"Topic '{override}' not found in topics.json")

    # Count published drafts per topic to find least-covered
    published = list(PUBLISHED_DIR.glob("*.md"))
    topic_counts = {t["id"]: 0 for t in rotation}
    for f in published:
        for t in rotation:
            if t["id"] in f.name:
                topic_counts[t["id"]] += 1

    # Pick topic with fewest published issues
    return min(rotation, key=lambda t: topic_counts[t["id"]])


def research_recent_postmortems(client: anthropic.Anthropic, topic: dict) -> str:
    """Ask Claude to surface recent postmortems related to the topic."""
    prompt = f"""You are an SRE researcher. Find and summarize 2-3 real, recent public postmortems or incident reports
from major tech companies (Google, Meta, Amazon/AWS, Netflix, Microsoft, Cloudflare, Shopify, etc.)
that relate to the topic of: **{topic['title']}** — specifically the angle: "{topic['angle']}"

Keywords to focus on: {', '.join(topic['keywords'])}

For each postmortem, provide:
- Company & Incident name
- Date (approximate is fine)
- What went wrong in 2-3 sentences (plain English, no jargon)
- The {topic['title']} lesson from it
- Source/reference

Prioritize incidents from the last 18 months if possible. Keep each summary under 150 words.
Output as structured text, not JSON."""

    message = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}]
    )
    return message.content[0].text


def generate_newsletter(client: anthropic.Anthropic, topic: dict, postmortems: str, issue_number: int) -> str:
    """Generate a full newsletter draft in simple, accessible SRE style."""

    style_guide = """
WRITING STYLE - follow this exactly:
- Write like you're explaining to a smart friend who is not a deep expert
- Use short sentences. No walls of text.
- Simple words. If you write "observability" explain what it means right after
- Use analogies (e.g. "think of it like your car dashboard")
- Use real numbers and real examples - no vague statements
- Sections: Hook -> What happened (real incident) -> What this means for you -> Practical takeaway -> One tool/resource
- Tone: Honest, slightly witty, never preachy
- Length: 400-600 words total (LinkedIn reads best at this length)
- Use emojis sparingly (1-2 max, only where they add clarity)
- End with a question to spark comments
- Format for LinkedIn: Use line breaks generously. Short paragraphs. Bold key phrases.
- Do NOT use markdown headers with # - use bold text instead
"""

    prompt = f"""You are writing Issue #{issue_number} of "SRE Realities" — a LinkedIn newsletter for SREs, DevOps engineers,
and platform engineers. The audience ranges from junior SREs to staff engineers.

Topic this issue: **{topic['title']}**
Angle: {topic['angle']}

Here are real postmortems to draw from:
---
{postmortems}
---

{style_guide}

Write the full newsletter draft now. Start with a punchy hook (1-2 lines max).
Do not write a subject line or title separately — weave it into the hook.
End the newsletter with: "--- Draft generated {datetime.now().strftime('%Y-%m-%d')} | Review before posting ---"
"""

    message = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )
    return message.content[0].text


def get_next_issue_number() -> int:
    all_files = list(DRAFTS_DIR.glob("issue-*.md")) + list(PUBLISHED_DIR.glob("issue-*.md"))
    if not all_files:
        return 1
    numbers = []
    for f in all_files:
        try:
            num = int(f.name.split("-")[1])
            numbers.append(num)
        except (IndexError, ValueError):
            pass
    return max(numbers) + 1 if numbers else 1


def save_draft(content: str, topic: dict, issue_number: int) -> Path:
    date_str = datetime.now().strftime("%Y-%m-%d")
    filename = f"issue-{issue_number:03d}-{date_str}-{topic['id']}.md"
    filepath = DRAFTS_DIR / filename

    metadata = f"""---
issue: {issue_number}
topic: {topic['title']}
angle: {topic['angle']}
date_generated: {date_str}
status: draft
platform: LinkedIn Newsletter
---

"""
    filepath.write_text(metadata + content)
    return filepath


def main():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY environment variable not set")
        sys.exit(1)

    topic_override = sys.argv[1] if len(sys.argv) > 1 else None

    client = anthropic.Anthropic(api_key=api_key)

    print("Loading topics...")
    topics = load_topics()

    print("Selecting topic...")
    topic = pick_topic(topics, override=topic_override)
    print(f"  -> Topic: {topic['title']} — {topic['angle']}")

    issue_number = get_next_issue_number()
    print(f"  -> Issue #{issue_number}")

    print("Researching recent postmortems...")
    postmortems = research_recent_postmortems(client, topic)
    print(f"  -> Found postmortem research ({len(postmortems)} chars)")

    print("Generating newsletter draft...")
    draft = generate_newsletter(client, topic, postmortems, issue_number)
    print(f"  -> Draft generated ({len(draft)} chars)")

    filepath = save_draft(draft, topic, issue_number)
    print(f"\nDraft saved to: {filepath}")
    print("\n--- PREVIEW (first 300 chars) ---")
    print(draft[:300])
    print("...\n")
    print("Next steps:")
    print(f"  1. Review the draft at: {filepath}")
    print("  2. Edit as needed")
    print("  3. Move to /published/ when ready to post")
    print("  4. Copy to LinkedIn Newsletter and post manually")


if __name__ == "__main__":
    main()
