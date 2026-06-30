import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from app.config import KEYWORDS, LOCATION


def build_search_url(keyword):
    return (
        "https://www.linkedin.com/jobs/search/"
        f"?keywords={keyword.replace(' ', '%20')}"
        f"&location={LOCATION.replace(' ', '%20')}"
        "&f_TPR=r86400"
    )


def scrape_linkedin_jobs():
    jobs = []
    seen_links = set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        for keyword in KEYWORDS:
            print(f"Searching LinkedIn: {keyword}")

            search_url = build_search_url(keyword)

            page.goto(search_url, wait_until="domcontentloaded")
            page.wait_for_timeout(5000)

            job_cards = page.locator(".base-card").all()

            for card in job_cards[:10]:
                try:
                    title = card.locator(".base-search-card__title").inner_text(timeout=3000).strip()
                    company = card.locator(".base-search-card__subtitle").inner_text(timeout=3000).strip()
                    job_location = card.locator(".job-search-card__location").inner_text(timeout=3000).strip()
                    link = card.locator("a").first.get_attribute("href")

                    if not link:
                        continue

                    if link in seen_links:
                        continue

                    seen_links.add(link)

                    jobs.append({
                        "title": title,
                        "company": company,
                        "location": job_location,
                        "link": link,
                        "source": "LinkedIn",
                        "search_keyword": keyword
                    })

                except Exception as error:
                    print(f"Skipped one job card because of error: {error}")

        browser.close()

    return jobs


def save_jobs_to_json(jobs):
    output_path = Path("data/linkedin_jobs.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(jobs, file, ensure_ascii=False, indent=2)

    print(f"Saved {len(jobs)} LinkedIn jobs to {output_path}")


if __name__ == "__main__":
    jobs = scrape_linkedin_jobs()
    save_jobs_to_json(jobs)
