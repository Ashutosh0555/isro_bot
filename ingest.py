import json
import re
import time
import collections
import requests
from bs4 import BeautifulSoup

BASE = "https://www.mosdac.gov.in/"
MAX_CHARS = 700

PAGES = {
    # satellite missions
    "INSAT-3DR": "insat-3dr",
    "INSAT-3D": "insat-3d",
    "KALPANA-1": "kalpana-1",
    "INSAT-3A": "insat-3a",
    "MeghaTropiques": "megha-tropiques",
    "SARAL-AltiKa": "saral-altika",
    "OCEANSAT-2": "oceansat-2",
    "OCEANSAT-3": "oceansat-3",
    "INSAT-3DS": "insat-3ds",
    "SCATSAT-1": "scatsat-1",
    # open data products
    "Bayesian based MT-SAPHIR rainfall": "bayesian-based-mt-saphir-rainfall",
    "GPS derived integrated water vapour": "gps-derived-integrated-water-vapour",
    "GSMap ISRO Rain": "gsmap-isro-rain",
    "METEOSAT8 cloud properties": "meteosat8-cloud-properties",
    "3D volumetric TERLS DWR product": "3d-volumetric-terls-dwrproduct",
    "Inland water height": "inland-water-height",
    "River discharge": "river-discharge",
    "Soil moisture": "soil-moisture-0",
    "SPADEX-1 HRC earth viewing data": "SPADEX1HRC",
    "SPADEX-1 MMX earth viewing data": "SPADEX1MMX",
    "Global ocean surface current": "global-ocean-surface-current",
    "High resolution sea surface salinity": "high-resolution-sea-surface-salinity",
    "Indian mainland coastal product": "indian-mainland-coastal-product",
    "Ocean subsurface": "ocean-subsurface",
    "Oceanic eddies detection": "oceanic-eddies-detection",
    "Sea ice occurrence probability": "sea-ice-occurrence-probability",
    "Wave based renewable energy": "wave-based-renewable-energy",
}

for _name, _slug in list(PAGES.items())[:10]:
    PAGES[f"{_name} introduction"] = f"{_slug}-introduction"

def is_menu(text):
    low = text.lower()
    return sum(1 for name in PAGES if name.lower() in low) >= 5


def extract_blocks(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    areas = soup.select("div.field-item") or [soup.body or soup]
    blocks, seen = [], set()
    for area in areas:
        for el in area.find_all(["p", "li"]):
            if el.find(["li", "ul", "ol"]):
                continue  # parent of a nested list, use the inner items only
            text = re.sub(r"\s+", " ", el.get_text(" ", strip=True))
            if len(text) >= 20 and text not in seen and not is_menu(text):
                seen.add(text)
                blocks.append(text)
    return blocks


def make_chunks(title, blocks):
    sentences = []
    for b in blocks:
        sentences += re.split(r"(?<=[.!?])\s+", b)
    chunks, cur = [], []
    for s in sentences:
        if cur and len(" ".join(cur) + " " + s) > MAX_CHARS:
            chunks.append(" ".join(cur))
            cur = [cur[-1]]  # one-sentence overlap
        cur.append(s)
    if cur:
        chunks.append(" ".join(cur))
    return [f"{title}: {c}" for c in chunks if len(c) >= 60]

def is_noise(text):
    if re.search(r"[\w.]+@[\w.]+\.\w+", text) or "ph:+" in text.lower():
        return True  # email addresses or phone numbers
    years = len(re.findall(r"\b(?:19|20)\d{2}\b", text))
    return years >= 6  # refrence lists of years are not useful for answering questions

def main():
    headers = {"User-Agent": "isro-bot-student-project"}
    pages = {}
    for title, slug in PAGES.items():
        url = BASE + slug
        try:
            res = requests.get(url, headers=headers, timeout=20)
            res.raise_for_status()
            pages[title] = (url, extract_blocks(res.content))
        except Exception as e:
            print(f"FAILED  {title}: {e}")
        time.sleep(1)  # be polite to the server

    # a block that appears on 3+ pages is site boilerplate, not content
    counts = collections.Counter(b for _, blocks in pages.values() for b in set(blocks))

    out = []
    seen_bodies = set()
    dropped = 0
    for title, (url, blocks) in pages.items():
        blocks = [b for b in blocks if counts[b] < 3]
        kept = 0
        for c in make_chunks(title, blocks):
            body = c.split(": ", 1)[1]
            if body in seen_bodies or is_noise(body):
                dropped += 1
                continue
            seen_bodies.add(body)
            out.append({"text": c, "source": url})
            kept += 1
        print(f"{kept:3d} chunks  {title}")
    print(f"Dropped as duplicate or noise: {dropped}")

    with open("mosdac_faq.json", encoding="utf-8") as f:
        for item in json.load(f):
            out.append({
                "text": f"MOSDAC FAQ: Q: {item['question']}\nA: {item['answer']}",
                "source": BASE + "faq-page",
            })

    with open("chunks.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"\nTotal chunks: {len(out)}")


main()