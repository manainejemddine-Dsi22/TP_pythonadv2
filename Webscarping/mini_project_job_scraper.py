
import requests
from bs4 import BeautifulSoup
import csv
import matplotlib.pyplot as plt
from collections import Counter


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )
}


def scrape_indeed_jobs(query: str = "python developer", location: str = "remote") -> list[dict]:
    """Scrape job listings from Indeed for a given query and location."""
    url = f"https://www.indeed.com/jobs?q={query.replace(' ', '+')}&l={location.replace(' ', '+')}"
    print(f"Scraping: {url}")

    response = requests.get(url, headers=HEADERS)
    print(f"Status: {response.status_code}")

    if response.status_code != 200:
        print("Failed to fetch page. Indeed may be blocking automated requests.")
        return []

    soup = BeautifulSoup(response.content, "html.parser")

    jobs = []


    job_cards = soup.find_all("div", class_="job_seen_beacon")
    print(f"Job cards found: {len(job_cards)}")

    for card in job_cards:
        
        title_el = card.find("h2", class_="jobTitle")
        title = title_el.get_text(strip=True) if title_el else "N/A"

      
        company_el = card.find("span", {"data-testid": "company-name"})
        company = company_el.get_text(strip=True) if company_el else "N/A"

     
        location_el = card.find("div", {"data-testid": "text-location"})
        job_location = location_el.get_text(strip=True) if location_el else "N/A"

  
        snippet_el = card.find("div", class_="job-snippet") or card.find("ul")
        snippet = snippet_el.get_text(separator=" ", strip=True) if snippet_el else "N/A"

        jobs.append({
            "title": title,
            "company": company,
            "location": job_location,
            "summary": snippet,
        })

    return jobs


def save_to_csv(jobs: list[dict], filename: str = "jobs.csv") -> None:
    """Save scraped job listings to a CSV file."""
    if not jobs:
        print("No jobs to save.")
        return

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "company", "location", "summary"])
        writer.writeheader()
        writer.writerows(jobs)

    print(f"Saved {len(jobs)} jobs to {filename}")


def visualize_top_companies(jobs: list[dict], top_n: int = 10) -> None:
    """Bar chart of the companies with the most job postings."""
    if not jobs:
        print("No data to visualize.")
        return

    companies = [job["company"] for job in jobs if job["company"] != "N/A"]
    counter = Counter(companies)
    top = counter.most_common(top_n)

    if not top:
        print("No company data available.")
        return

    labels, counts = zip(*top)

    plt.figure(figsize=(12, 6))
    bars = plt.barh(labels[::-1], counts[::-1], color="teal", edgecolor="black")

    for bar, count in zip(bars, counts[::-1]):
        plt.text(
            bar.get_width() + 0.05,
            bar.get_y() + bar.get_height() / 2,
            str(count),
            va="center",
            fontsize=10,
        )

    plt.xlabel("Number of Listings", fontsize=12)
    plt.title(f"Top {top_n} Companies Hiring (Indeed)", fontsize=14)
    plt.tight_layout()
    plt.savefig("top_companies.png", dpi=150)
    plt.show()
    print("Chart saved as top_companies.png")


def main():
    
    jobs = scrape_indeed_jobs(query="python developer", location="remote")

    if not jobs:
       
        print("\nUsing sample data for demonstration (Indeed blocked the request).")
        jobs = [
            {"title": "Python Developer",    "company": "TechCorp",     "location": "Remote", "summary": "Build APIs with FastAPI and PostgreSQL."},
            {"title": "Backend Engineer",    "company": "StartupX",     "location": "Remote", "summary": "Python, Django, AWS experience needed."},
            {"title": "Data Engineer",       "company": "DataFlow Inc.", "location": "Remote", "summary": "Python, Spark, SQL pipelines."},
            {"title": "ML Engineer",         "company": "AI Labs",      "location": "Remote", "summary": "Python, TensorFlow, PyTorch."},
            {"title": "Software Engineer",   "company": "TechCorp",     "location": "Remote", "summary": "Full stack Python and React."},
            {"title": "DevOps Engineer",     "company": "CloudSys",     "location": "Remote", "summary": "Python scripts, Kubernetes, CI/CD."},
            {"title": "Python Developer",    "company": "StartupX",     "location": "Remote", "summary": "REST APIs, Flask, microservices."},
            {"title": "Backend Developer",   "company": "AI Labs",      "location": "Remote", "summary": "Python, FastAPI, Docker."},
            {"title": "Data Scientist",      "company": "DataFlow Inc.", "location": "Remote", "summary": "Python, pandas, scikit-learn."},
            {"title": "Software Developer",  "company": "TechCorp",     "location": "Remote", "summary": "Python backend services."},
        ]

    
    print(f"\n{'='*60}")
    print(f"{'TITLE':<35} {'COMPANY':<20} {'LOCATION'}")
    print(f"{'='*60}")
    for job in jobs:
        print(f"{job['title']:<35} {job['company']:<20} {job['location']}")


    save_to_csv(jobs, "jobs.csv")

  
    visualize_top_companies(jobs)


if __name__ == "__main__":
    main()
