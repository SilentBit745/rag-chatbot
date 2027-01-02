
import requests
import xml.etree.ElementTree as ET
import os
import time

os.makedirs("docs", exist_ok=True)

url = "https://export.arxiv.org/api/query"
params = {
    "search_query": "cat:cs.AI OR cat:cs.LG",
    "start": 0,
    "max_results": 50,
    "sortBy": "relevance"
}

response = requests.get(url, params=params, timeout=60)
root = ET.fromstring(response.text)

ns = {"a": "http://www.w3.org/2005/Atom"}

papers = root.findall("a:entry", ns)

for i, paper in enumerate(papers, 1):
    pdf_url = paper.find("a:id", ns).text.replace(
        "/abs/", "/pdf/"
    ) + ".pdf"

    filename = f"docs/paper_{i:02d}.pdf"

    try:
        r = requests.get(pdf_url, timeout=60)
        r.raise_for_status()

        if not r.content.startswith(b"%PDF"):
            print(f"Skipped paper {i}: not a PDF")
            continue

        with open(filename, "wb") as f:
            f.write(r.content)

        print(f"Downloaded {i}/50")

    except Exception as e:
        print(f"Failed paper {i}: {e}")

    time.sleep(1)

print("Download complete!")
