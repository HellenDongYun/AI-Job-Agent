import json
from pathlib import Path
from urllib.parse import quote

from playwright.sync_api import Page, sync_playwright

from app.config import (
    KEYWORDS,
    LOCATION,
    SEARCH_DAYS,
    MAX_KEYWORDS,
    MAX_JOBS_PER_KEYWORD,
    JUNIOR_INCLUDE_TERMS,
    SENIOR_EXCLUDE_TERMS,
)


def build_search_url(keyword: str) -> str:
    """
    Build a Seek search URL.

    daterange=1 means jobs listed within the last day.
    """
    return (
        "https://www.seek.co.nz/jobs?"
        f"keywords={quote(keyword)}"
        f"&where={quote(LOCATION)}"
        f"&daterange={SEARCH_DAYS}"
    )


def contains_any_term(text: str, terms: list[str]) -> bool:
    """
    Check whether text contains at least one term.

    The comparison is case-insensitive.
    """
    normalized_text = text.lower()

    return any(
        term.lower() in normalized_text
        for term in terms
    )


def is_suitable_junior_job(
    title: str,
    description: str = "",
) -> bool:
    """
    Decide whether a job is suitable for a junior or graduate applicant.

    Rules:
    1. Reject titles containing senior-level terms.
    2. Accept titles containing junior-level terms.
    3. Otherwise, inspect the job description for junior-level indicators.
    """
    if contains_any_term(title, SENIOR_EXCLUDE_TERMS):
        return False

    if contains_any_term(title, JUNIOR_INCLUDE_TERMS):
        return True

    if contains_any_term(description, JUNIOR_INCLUDE_TERMS):
        return True

    return False


def get_job_description(page: Page, link: str) -> str:
    """
    Open a Seek job detail page and extract the full job description.
    """
    detail_page = None

    try:
        detail_page = page.context.new_page()

        print(f"Opening Seek job detail: {link}")

        detail_page.goto(
            link,
            wait_until="domcontentloaded",
            timeout=30000,
        )

        detail_page.wait_for_timeout(5000)

        selectors = [
            '[data-automation="jobAdDetails"]',
            '[data-automation="jobDescription"]',
            'div[data-automation="jobAdDetails"]',
            'section[data-automation="jobAdDetails"]',
        ]

        for selector in selectors:
            locator = detail_page.locator(selector)

            if locator.count() == 0:
                continue

            description = (
                locator
                .first
                .inner_text(timeout=8000)
                .strip()
            )

            if description:
                print(f"Seek JD found using selector: {selector}")
                return description

        print(f"No description found for: {link}")
        return ""

    except Exception as error:
        print(f"Failed to get job description: {error}")
        return ""

    finally:
        if detail_page is not None:
            detail_page.close()


def scrape_seek_jobs() -> list[dict]:
    """
    Search Seek, collect job descriptions and keep suitable junior roles.
    """
    jobs = []
    seen_links = set()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=False
        )
        context = browser.new_context()

        page = context.new_page()

        for keyword in KEYWORDS[:MAX_KEYWORDS]:
            print(f"\nSearching Seek: {keyword}")

            page.goto(
                build_search_url(keyword),
                wait_until="domcontentloaded",
                timeout=30000,
            )

            page.wait_for_timeout(5000)

            job_cards = page.locator(
                'article[data-automation="normalJob"]'
            )

            total_cards = job_cards.count()

            print(
                f"Found {total_cards} Seek cards "
                f"for keyword: {keyword}"
            )

            cards_to_check = min(
                total_cards,
                MAX_JOBS_PER_KEYWORD,
            )

            for index in range(cards_to_check):
                card = job_cards.nth(index)

                try:
                    title_element = card.locator(
                        '[data-automation="jobTitle"]'
                    ).first

                    title = (
                        title_element
                        .inner_text(timeout=5000)
                        .strip()
                    )

                    relative_link = title_element.get_attribute("href")

                    if not relative_link:
                        print(f"Skipped because link is missing: {title}")
                        continue

                    if relative_link.startswith("/"):
                        link = (
                            "https://www.seek.co.nz"
                            + relative_link
                        )
                    else:
                        link = relative_link

                    clean_link = link.split("?")[0]

                    if clean_link in seen_links:
                        print(f"Skipped duplicate: {title}")
                        continue

                    seen_links.add(clean_link)

                    company = ""

                    company_locator = card.locator(
                        '[data-automation="jobCompany"]'
                    )

                    if company_locator.count() > 0:
                        company = (
                            company_locator
                            .first
                            .inner_text(timeout=5000)
                            .strip()
                        )

                    job_location = ""

                    location_locator = card.locator(
                        '[data-automation="jobLocation"]'
                    )

                    if location_locator.count() > 0:
                        job_location = (
                            location_locator
                            .first
                            .inner_text(timeout=5000)
                            .strip()
                        )

                    job_description = get_job_description(
                        page,
                        clean_link,
                    )

                    if not is_suitable_junior_job(
                        title,
                        job_description,
                    ):
                        print(
                            f"Excluded non-junior job: {title}"
                        )
                        continue

                    jobs.append({
                        "title": title,
                        "company": company,
                        "location": job_location,
                        "link": clean_link,
                        "source": "Seek",
                        "search_keyword": keyword,
                        "job_description": job_description,
                    })

                    print(f"Added junior job: {title}")

                except Exception as error:
                    print(
                        "Skipped one Seek job card "
                        f"because of error: {error}"
                    )
                    
        context.close()            
        browser.close()

    return jobs


def save_jobs_to_json(jobs: list[dict]) -> None:
    """
    Save Seek jobs to a JSON file.
    """
    output_path = Path("data/seek_jobs.json")

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(
        output_path,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            jobs,
            file,
            ensure_ascii=False,
            indent=2,
        )

    print(
        f"\nSaved {len(jobs)} Seek jobs "
        f"to {output_path}"
    )


if __name__ == "__main__":
    seek_jobs = scrape_seek_jobs()
    save_jobs_to_json(seek_jobs)
