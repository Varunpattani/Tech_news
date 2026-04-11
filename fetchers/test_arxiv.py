import requests
import xml.etree.ElementTree as ET

print("🔥 FILE STARTED")
def get_arxiv_papers(query=None, max_results=5, debug=True):
    print("📄 Fetching ArXiv papers...\n")

    url = "http://export.arxiv.org/api/query"

    if query:
        search_query = f'ti:"{query}" OR abs:"{query}"'
    else:
        search_query = "cat:cs.AI OR cat:cs.LG OR cat:cs.CV OR cat:cs.CL"

    params = {
        "search_query": search_query,
        "start": 0,
        "max_results": max_results,
        "sortBy": "submittedDate",
        "sortOrder": "descending"
    }

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; ArxivTestScript/1.0)"
    }

    try:
        response = requests.get(url, params=params, headers=headers, timeout=15)

        print("🔍 Status Code:", response.status_code)
        print("🔍 Content-Type:", response.headers.get("Content-Type"), "\n")

        # Save raw response for debugging
        with open("debug_response.txt", "w", encoding="utf-8") as f:
            f.write(response.text)

        if response.status_code != 200:
            print("❌ HTTP Error")
            return []

        if "xml" not in response.headers.get("Content-Type", ""):
            print("❌ Not XML response. Check debug_response.txt")
            return []

        try:
            root = ET.fromstring(response.text.encode("utf-8"))
        except ET.ParseError as e:
            print("❌ XML Parse Error:", e)
            print("👉 Check debug_response.txt")
            return []

        namespace = "{http://www.w3.org/2005/Atom}"
        papers = []

        for entry in root.findall(f"{namespace}entry"):
            title = entry.find(f"{namespace}title").text.strip()
            summary = entry.find(f"{namespace}summary").text.strip()
            link = entry.find(f"{namespace}id").text.strip()

            authors = [
                a.find(f"{namespace}name").text
                for a in entry.findall(f"{namespace}author")
            ]

            papers.append({
                "title": title,
                "summary": summary,
                "link": link,
                "author": ", ".join(authors[:2])
            })

        print(f"✅ Successfully fetched {len(papers)} papers\n")

        return papers

    except Exception as e:
        print("⚠️ Error:", e)
        return []


# 🚀 Run independently
if __name__ == "__main__":
    papers = get_arxiv_papers(query="AI", max_results=5)

    print("\n📚 RESULTS:\n")
    for i, paper in enumerate(papers, 1):
        print(f"{i}. {paper['title']}")
        print(f"   👤 {paper['author']}")
        print(f"   🔗 {paper['link']}\n")