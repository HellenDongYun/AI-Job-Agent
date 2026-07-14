import json
from pathlib import Path
from urllib.parse import quote

from playwright.sync_api import Page, sync_playwright

from app.config import (
    KEYWORDS,
    LOCATION,
    MAX_KEYWORDS,
    MAX_JOBS_PER_KEYWORD,
    JUNIOR_INCLUDE_TERMS,
    SENIOR_EXCLUDE_TERMS,
)


def build_search_url(keyword: str) -> str:
    """
    Build a LinkedIn public job-search URL.

    f_TPR=r86400 means jobs posted within the last 24 hours.
    """
    return (
        "https://www.linkedin.com/jobs/search/"
        f"?keywords={quote(keyword)}"
        f"&location={quote(LOCATION)}"
        "&f_TPR=r86400"
    )


def contains_any_term(text: str, terms: list[str]) -> bool:
    """
    Return True when the supplied text contains at least one term.

    Comparison is case-insensitive.
    """
    normalized_text = text.lower()

    return any(
        term.lower() in normalized_text
        for term in terms
    )


def get_job_description(search_page: Page, link: str) -> str:
    """
    Open one LinkedIn job detail page in a new browser tab and extract its JD.

    LinkedIn may change its HTML structure, so several possible selectors
    are checked in order.
    """
    detail_page = None

    try:
        detail_page = search_page.context.new_page()

        print(f"Opening LinkedIn job detail: {link}")

        detail_page.goto(
            link,
            wait_until="domcontentloaded",
            timeout=30000,
        )

        detail_page.wait_for_timeout(4000)

        print(f"Detail page title: {detail_page.title()}")
        print(f"Detail page URL: {detail_page.url}")

        description_selectors = [
            ".show-more-less-html__markup",
            ".description__text",
            ".jobs-description__content",
            ".jobs-box__html-content",
            '[data-test-id="job-description"]',
        ]

        for selector in description_selectors:
            description_locator = detail_page.locator(selector)

            if description_locator.count() == 0:
                continue

            description = (
                description_locator
                .first
                .inner_text(timeout=8000)
                .strip()
            )

            if description:
                print(
                    "LinkedIn JD found using selector: "
                    f"{selector}"
                )
                return description

        print("LinkedIn JD selector did not match.")

        # Debug files help us inspect the page when the selector changes.
        debug_folder = Path("data/debug")
        debug_folder.mkdir(parents=True, exist_ok=True)

        detail_page.screenshot(
            path="data/debug/linkedin_detail.png",
            full_page=True,
        )

        html = detail_page.content()

        with open(
            "data/debug/linkedin_detail.html",
            "w",
            encoding="utf-8",
        ) as file:
            file.write(html)

        return ""

    except Exception as error:
        print(f"Failed to get LinkedIn job description: {error}")
        return ""

    finally:
        if detail_page is not None:
            detail_page.close()


def is_suitable_junior_job(
    title: str,
    description: str,
) -> bool:
    """
    Decide whether a job is suitable for a junior or graduate applicant.

    Rules:
    1. Reject explicitly senior titles.
    2. Accept titles containing junior/graduate indicators.
    3. Otherwise check the full JD for junior/graduate indicators.
    """
    if contains_any_term(title, SENIOR_EXCLUDE_TERMS):
        return False

    if contains_any_term(title, JUNIOR_INCLUDE_TERMS):
        return True

    if contains_any_term(description, JUNIOR_INCLUDE_TERMS):
        return True

    return False


def scrape_linkedin_jobs() -> list[dict]:
    """
    Search LinkedIn jobs, collect job details and keep suitable junior roles.
    """
    jobs = []
    seen_links = set()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=False
        )

        page = browser.new_page()

        for keyword in KEYWORDS[:MAX_KEYWORDS]:
            print(f"\nSearching LinkedIn: {keyword}")

            page.goto(
                build_search_url(keyword),
                wait_until="domcontentloaded",
                timeout=30000,
            )

            page.wait_for_timeout(5000)

            job_cards = page.locator(".base-card")

            total_cards = job_cards.count()

            print(
                f"Found {total_cards} LinkedIn cards "
                f"for keyword: {keyword}"
            )

            cards_to_check = min(
                total_cards,
                MAX_JOBS_PER_KEYWORD,
            )

            for index in range(cards_to_check):
                card = job_cards.nth(index)

                try:
                    title_locator = card.locator(
                        ".base-search-card__title"
                    ).first

                    title = (
                        title_locator
                        .inner_text(timeout=5000)
                        .strip()
                    )

                    link = (
                        card.locator("a")
                        .first
                        .get_attribute("href")
                    )

                    if not link:
                        print(
                            f"Skipped because link is missing: {title}"
                        )
                        continue

                    clean_link = link.split("?")[0]

                    if clean_link in seen_links:
                        print(f"Skipped duplicate: {title}")
                        continue

                    seen_links.add(clean_link)

                    company = ""

                    company_locator = card.locator(
                        ".base-search-card__subtitle"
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
                        ".job-search-card__location"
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
                            "Excluded non-junior LinkedIn job: "
                            f"{title}"
                        )
                        continue

                    jobs.append({
                        "title": title,
                        "company": company,
                        "location": job_location,
                        "link": clean_link,
                        "source": "LinkedIn",
                        "search_keyword": keyword,
                        "job_description": job_description,
                    })

                    print(
                        f"Added suitable LinkedIn job: {title}"
                    )

                except Exception as error:
                    print(
                        "Skipped one LinkedIn job card "
                        f"because of error: {error}"
                    )

        browser.close()

    return jobs


def save_jobs_to_json(jobs: list[dict]) -> None:
    """
    Save LinkedIn jobs to a JSON file.
    """
    output_path = Path("data/linkedin_jobs.json")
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
        f"\nSaved {len(jobs)} LinkedIn jobs "
        f"to {output_path}"
    )


if __name__ == "__main__":
    linkedin_jobs = scrape_linkedin_jobs()
    save_jobs_to_json(linkedin_jobs)
