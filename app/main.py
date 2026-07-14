import json
from pathlib import Path

from app.crawler.linkedin import scrape_linkedin_jobs
from app.crawler.seek import scrape_seek_jobs


def remove_duplicate_jobs(jobs: list[dict]) -> list[dict]:
    unique_jobs = []
    seen_jobs = set()

    for job in jobs:
        title = job.get("title", "").strip().lower()
        company = job.get("company", "").strip().lower()

        unique_key = (title, company)

        if unique_key in seen_jobs:
            continue

        seen_jobs.add(unique_key)
        unique_jobs.append(job)

    return unique_jobs


def save_all_jobs(jobs: list[dict]) -> None:
    output_path = Path("data/all_jobs.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            jobs,
            file,
            ensure_ascii=False,
            indent=2,
        )

    print(f"Saved {len(jobs)} combined jobs to {output_path}")


def main() -> None:
    print("\nStarting LinkedIn crawler...")
    linkedin_jobs = scrape_linkedin_jobs()

    print("\nStarting Seek crawler...")
    seek_jobs = scrape_seek_jobs()

    all_jobs = linkedin_jobs + seek_jobs
    unique_jobs = remove_duplicate_jobs(all_jobs)

    print("\nJob collection summary")
    print(f"LinkedIn jobs: {len(linkedin_jobs)}")
    print(f"Seek jobs: {len(seek_jobs)}")
    print(f"Before deduplication: {len(all_jobs)}")
    print(f"After deduplication: {len(unique_jobs)}")

    save_all_jobs(unique_jobs)


if __name__ == "__main__":
    main()
