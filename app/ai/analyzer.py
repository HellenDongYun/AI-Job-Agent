from pathlib import Path


def get_resume_path():
    resume = Path("resume/Hellen.pdf")

    if not resume.exists():
        raise FileNotFoundError("Resume not found. Please check the file name in resumes folder.")

    return resume


if __name__ == "__main__":
    print(get_resume_path())
