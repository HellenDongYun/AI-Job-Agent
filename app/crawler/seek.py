import json
from pathlib import Path
from urllib.parse import quote

from playwright.sync_api import sync_playwright
from app.config import KEYWORDS, LOCATION, SEARCH_DAYS


def build_search_url(keyword):
    return (
        "https://www.seek.co.nz/jobs?"
        f"keywords={quote(keyword)}"
        f"&where={quote(LOCATION)}"
        f"&daterange={SEARCH_DAYS}"
    )


def get_job_description(page, link):
    try:
        detail_page = page.context.new_page()
        detail_page.goto(link, wait_until="domcontentloaded")
        detail_page.wait_for_timeout(5000)

        selectors = [
            '[data-automation="jobAdDetails"]',
            '[data-automation="jobDescription"]',
            'div[data-automation="jobAdDetails"]',
            'section[data-automation="jobAdDetails"]',
        ]

        description = ""

        for selector in selectors:
            if detail_page.locator(selector).count() > 0:
                description = detail_page.locator(selector).first.inner_text(timeout=8000).strip()
                if description:
                    break

        if not description:
            print(f"No description found for: {link}")

        detail_page.close()
        return description

    except Exception as error:
        print(f"Failed to get job description: {error}")
        return ""


def scrape_seek_jobs():
    jobs = []
    seen_links = set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        for keyword in KEYWORDS:
            print(f"Searching Seek: {keyword}")

            page.goto(build_search_url(keyword), wait_until="domcontentloaded")
            page.wait_for_timeout(5000)

            job_cards = page.locator('article[data-automation="normalJob"]').all()

            for card in job_cards[:5]:
                try:
                    title_element = card.locator('[data-automation="jobTitle"]').first
                    title = title_element.inner_text(timeout=3000).strip()

                    relative_link = title_element.get_attribute("href")

                    if not relative_link:
                        continue

                    if relative_link.startswith("/"):
                        link = "https://www.seek.co.nz" + relative_link
                    else:
                        link = relative_link

                    if link in seen_links:
                        continue

                    seen_links.add(link)

                    company = ""
                    if card.locator('[data-automation="jobCompany"]').count() > 0:
                        company = card.locator(
                            '[data-automation="jobCompany"]'
                        ).first.inner_text(timeout=3000).strip()

                    job_location = ""
                    if card.locator('[data-automation="jobLocation"]').count() > 0:
                        job_location = card.locator(
                            '[data-automation="jobLocation"]'
                        ).first.inner_text(timeout=3000).strip()

                    job_description = get_job_description(page, link)

                    jobs.append({
                        "title": title,
                        "company": company,
                        "location": job_location,
                        "link": link,
                        "source": "Seek",
                        "search_keyword": keyword,
                        "job_description": job_description
                    })

                except Exception as error:
                    print(f"Skipped one Seek job card because of error: {error}")

        browser.close()

    return jobs


def save_jobs_to_json(jobs):
    output_path = Path("data/seek_jobs.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(jobs, file, ensure_ascii=False, indent=2)

    print(f"Saved {len(jobs)} Seek jobs to {output_path}")


if __name__ == "__main__":
    jobs = scrape_seek_jobs()
    save_jobs_to_json(jobs)
