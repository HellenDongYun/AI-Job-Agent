# Search Configuration

LOCATION = "New Zealand"

# Search jobs posted within the last day
SEARCH_DAYS = 1

# Development settings
# During testing, only search one keyword and one job.
# Change these numbers later when the crawler works correctly.
MAX_KEYWORDS = 1
MAX_JOBS_PER_KEYWORD = 5


# Search keywords focused on graduate and junior roles
KEYWORDS = [
    # Graduate roles
    "Graduate Software Engineer",
    "Graduate Software Developer",
    "Graduate Developer",
    "Graduate Full Stack Developer",
    "Graduate Backend Developer",
    "Graduate Frontend Developer",
    "Graduate Cloud Engineer",

    # Junior roles
    "Junior Software Engineer",
    "Junior Software Developer",
    "Junior Full Stack Developer",
    "Junior Backend Developer",
    "Junior Frontend Developer",
    "Junior .NET Developer",
    "Junior C# Developer",
    "Junior Python Developer",
    "Junior React Developer",
    "Junior Cloud Engineer",
    "Junior DevOps Engineer",

    # Other entry-level titles
    "Entry Level Software Engineer",
    "Entry Level Software Developer",
    "Associate Software Engineer",
    "Associate Developer",
    "Trainee Software Developer"
]


# A job is more likely to be suitable if its title or description
# contains one of these terms.
JUNIOR_INCLUDE_TERMS = [
    "junior",
    "graduate",
    "entry level",
    "entry-level",
    "associate",
    "trainee",
    "intern",
    "internship",
    "early career",
    "recent graduate",
    "recent graduates",
    "new graduate",
    "summer student",
    "summer intern",
    "summer internship",
    "student developer",
    "student software developer",
    "student opportunity",
    "students welcome",
    "current student",
    "final year student",
    "0-1 years",
    "0–1 years",
    "0-2 years",
    "0–2 years",
    "1-2 years",
    "1–2 years",
    "no previous experience",
    "no prior experience",
]


# Exclude jobs containing these senior-level terms
SENIOR_EXCLUDE_TERMS = [
    "senior",
    "lead",
    "principal",
    "staff engineer",
    "engineering manager",
    "technical lead",
    "tech lead",
    "architect",
    "head of",
    "director",
    "chief",
    "team lead"
]
