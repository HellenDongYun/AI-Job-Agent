import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from app.config import KEYWORDS, LOCATION


def build_search_url(keyword):
    keyword = keyword.replace(" ", "%20")

    return (
        f"https://www.seek.co.nz/jobs?"
        f"keywords={keyword}"
        f"&where={LOCATION.replace(' ', '%20')}"
    )


def scrape_seek_jobs():

    jobs = []
    seen_links = set()

    with sync_playwright() as p:

        browser = p.chromium.launch(headless=False)

        page = browser.new_page()

        for keyword in KEYWORDS:

            print(f"Searching Seek: {keyword}")

            page.goto(build_search_url(keyword))

            page.wait_for_timeout(5000)

            print("Page loaded")

        browser.close()

    return jobs


def save_jobs(jobs):

    output = Path("data/seek_jobs.json")

    output.parent.mkdir(exist_ok=True)

    with open(output, "w", encoding="utf-8") as f:

        json.dump(jobs, f, ensure_ascii=False, indent=2)

    print("Saved")


if __name__ == "__main__":

    jobs = scrape_seek_jobs()

    save_jobs(jobs)
