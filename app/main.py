from app.crawler.linkedin import scrape_linkedin_jobs
from app.crawler.seek import scrape_seek_jobs


def main():
    linkedin_jobs = scrape_linkedin_jobs()
    seek_jobs = scrape_seek_jobs()

    all_jobs = linkedin_jobs + seek_jobs

    print(f"LinkedIn Jobs: {len(linkedin_jobs)}")
    print(f"Seek Jobs: {len(seek_jobs)}")
    print(f"Total Jobs: {len(all_jobs)}")


if __name__ == "__main__":
    main()
