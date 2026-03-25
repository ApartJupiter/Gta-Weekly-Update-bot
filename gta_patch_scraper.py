"""
GTA Online Weekly Patch Update Scraper — Core Module
Importable by app.py (Streamlit UI) or run standalone.

Install dependencies:
    pip install requests beautifulsoup4 groq streamlit
"""

import os
import requests
from bs4 import BeautifulSoup
from groq import Groq

# ── Config ────────────────────────────────────────────────────────────────────

URL = "https://www.ign.com/wikis/gta-5/GTA_Online_Weekly_Updates"
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
MODEL = "llama-3.3-70b-versatile"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )
}

# ── Scraper ───────────────────────────────────────────────────────────────────

def scrape_patch_notes(url: str = URL) -> str:
    """
    Fetches the IGN GTA Online Weekly Updates page and extracts
    the main article text (headings + paragraphs + list items).
    Returns a plain-text string ready to be sent to the LLM.
    Raises requests.HTTPError on bad status codes.
    """
    response = requests.get(url, headers=HEADERS, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    content_area = (
        soup.find("div", class_="wiki-section")
        or soup.find("div", {"id": "wiki-content"})
        or soup.find("article")
        or soup.find("main")
    )

    if not content_area:
        content_area = soup

    lines = []
    for tag in content_area.find_all(["h1", "h2", "h3", "h4", "p", "li"]):
        text = tag.get_text(separator=" ", strip=True)
        if text and len(text) > 10:
            prefix = "## " if tag.name in ("h1", "h2") else (
                "### " if tag.name in ("h3", "h4") else (
                    "- " if tag.name == "li" else ""
                )
            )
            lines.append(f"{prefix}{text}")

    raw_text = "\n".join(lines)

    if len(raw_text) > 12_000:
        raw_text = raw_text[:12_000] + "\n\n[... content trimmed ...]"

    return raw_text


# ── LLM Summariser ────────────────────────────────────────────────────────────

def summarise_with_groq(raw_text: str, api_key: str = GROQ_API_KEY) -> str:
    """
    Sends the scraped text to Groq LLaMA and returns a structured
    markdown summary of the latest GTA Online weekly update.
    """
    client = Groq(api_key=api_key)

    system_prompt = (
        "You are a gaming news assistant specialising in GTA Online updates. "
        "Your job is to read raw scraped wiki text and produce a clear, "
        "structured summary of the LATEST weekly update / patch notes. "
        "Focus on: new vehicles, discounts, bonus RP/GTA$, time-limited events, "
        "Podium Vehicle, Lucky Wheel prizes, new content, and any gameplay changes. "
        "Use markdown bullet points and clear headings. Be concise but complete."
    )

    user_prompt = (
        "Below is raw text scraped from the IGN GTA Online Weekly Updates wiki page. "
        "Extract and summarise only the MOST RECENT weekly update. "
        "If multiple weeks are present, clearly label which week is the latest.\n\n"
        f"--- SCRAPED CONTENT ---\n{raw_text}\n--- END ---"
    )

    chat_completion = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_prompt},
        ],
        temperature=0.3,
        max_tokens=1024,
    )

    return chat_completion.choices[0].message.content


# ── Convenience wrapper (used by UI) ─────────────────────────────────────────

def get_latest_patch_summary(api_key: str = GROQ_API_KEY) -> dict:
    """
    Full pipeline: scrape → summarise.
    Returns a dict with keys: 'raw', 'summary', 'char_count'
    Raises on any network or API error.
    """
    raw = scrape_patch_notes()
    summary = summarise_with_groq(raw, api_key=api_key)
    return {
        "raw": raw,
        "summary": summary,
        "char_count": len(raw),
    }


# ── Standalone entry point ────────────────────────────────────────────────────

if __name__ == "__main__":
    result = get_latest_patch_summary()
    print("  GTA ONLINE — LATEST WEEKLY UPDATE SUMMARY")
    print(result["summary"])

    with open("patch_summary.txt", "w", encoding="utf-8") as f:
        f.write(result["summary"])