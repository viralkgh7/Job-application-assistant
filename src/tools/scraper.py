import requests
from bs4 import BeautifulSoup


def fetch_job(url: str) -> str:
    """Return the visible text of a job page. Raises if the site blocks us."""
    if not url.startswith(("http://", "https://")):
        raise ValueError("Enter a full http(s) link")
    resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer"]):
        tag.decompose()
    text = soup.get_text("\n", strip=True)
    if len(text) < 300:
        raise ValueError("Page has too little text. Paste the job description instead.")
    return text[:15000]
