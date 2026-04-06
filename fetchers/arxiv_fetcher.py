import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta

def get_arxiv_papers(query=None, max_results=20):
    url = "http://export.arxiv.org/api/query"
    
    if query:
        search_query = f'ti:"{query}" OR abs:"{query}"'
    else:
        # fetch all recent CS/AI papers
        search_query = "cat:cs.AI OR cat:cs.LG OR cat:cs.CV OR cat:cs.CL"

    params = {
        "search_query": search_query,
        "start": 0,
        "max_results": max_results,
        "sortBy": "submittedDate",
        "sortOrder": "descending"
    }

    response = requests.get(url, params=params)
    root = ET.fromstring(response.content)

    papers = []
    namespace = "{http://www.w3.org/2005/Atom}"

    for entry in root.findall(f"{namespace}entry"):
        authors = [
            a.find(f"{namespace}name").text
            for a in entry.findall(f"{namespace}author")
        ]
        papers.append({
            "title": entry.find(f"{namespace}title").text.strip(),
            "summary": entry.find(f"{namespace}summary").text.strip(),
            "link": entry.find(f"{namespace}id").text.strip(),
            "published": entry.find(f"{namespace}published").text.strip(),
            "author": ", ".join(authors[:2]),
            "source": "arxiv"
        })

    return papers