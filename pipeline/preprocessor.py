# Data Preprocessor
# Cleans and normalizes documents before they get chunked
# Removes HTML tags, junk characters, and normalizes text
# Makes sure every document has all required fields

import re
from datetime import datetime


def clean_text(text):
    """
    Clean a piece of text:
    - Remove HTML tags
    - Remove emojis and special unicode characters
    - Normalize whitespace (multiple spaces → single space)
    - Strip leading/trailing whitespace
    """

    if not text:
        return ""

    # step 1: remove HTML tags (RSS feeds often have <p>, <a>, <img> etc.)
    text = re.sub(r'<[^>]+>', '', text)

    # step 2: remove HTML entities like &amp; &nbsp; &#39;
    text = re.sub(r'&[a-zA-Z]+;', ' ', text)
    text = re.sub(r'&#\d+;', ' ', text)

    # step 3: remove emojis and special unicode (keep basic punctuation)
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)

    # step 4: normalize whitespace
    text = re.sub(r'\s+', ' ', text)

    # step 5: strip
    return text.strip()


def clean_doc(doc):
    """
    Clean and validate a single document.

    Makes sure:
    - title and summary are clean text
    - summary is capped at 500 chars
    - all 5 required fields exist
    - published date is valid

    Returns the cleaned document (dict).
    """

    # clean title
    title = clean_text(doc.get('title', ''))
    if not title:
        title = 'Untitled'

    # clean summary — cap at 500 chars to keep chunks reasonable
    summary = clean_text(doc.get('summary', ''))
    if not summary:
        summary = title  # fallback: use title if no summary
    if len(summary) > 500:
        # cut at the last sentence boundary within 500 chars
        cut = summary[:500]
        last_period = cut.rfind('.')
        if last_period > 200:  # only cut at sentence if we keep enough text
            summary = cut[:last_period + 1]
        else:
            summary = cut + '...'

    # validate published date
    published = doc.get('published', '')
    if not published:
        published = datetime.now().isoformat()

    # validate link
    link = doc.get('link', '')
    if not link or not link.strip():
        link = ''

    # validate source
    source = doc.get('source', 'unknown').lower().strip()

    return {
        'title': title,
        'summary': summary,
        'link': link,
        'published': published,
        'source': source
    }


def clean_docs(documents):
    """
    Clean a list of documents.
    Skips any documents that have no title AND no summary.

    Returns a list of cleaned documents.
    """

    cleaned = []
    skipped = 0

    for doc in documents:
        cleaned_doc = clean_doc(doc)

        # skip completely empty documents
        if cleaned_doc['title'] == 'Untitled' and cleaned_doc['summary'] == 'Untitled':
            skipped += 1
            continue

        cleaned.append(cleaned_doc)

    if skipped > 0:
        print(f"  Preprocessor: skipped {skipped} empty documents")

    return cleaned


# --- test it ---
if __name__ == "__main__":
    test_docs = [
        {
            "title": "<b>New AI Tool</b> &amp; Updates 🚀",
            "summary": "<p>This is a <a href='#'>great tool</a> for developers. &nbsp; It uses   multiple   spaces.</p>",
            "link": "https://example.com",
            "published": "2026-04-06",
            "source": "RSS"
        },
        {
            "title": "",
            "summary": "",
            "link": "",
            "published": "",
            "source": ""
        }
    ]

    results = clean_docs(test_docs)
    for doc in results:
        print(f"Title:   {doc['title']}")
        print(f"Summary: {doc['summary']}")
        print(f"Source:  {doc['source']}")
        print()
