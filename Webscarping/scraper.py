

import requests
from bs4 import BeautifulSoup
import matplotlib.pyplot as plt


def main():
    url = "https://news.ycombinator.com/item?id=42919502"
    print(f"Scraping: {url}")

   
    response = requests.get(url)
    print(f"Status: {response.status_code}")


    soup = BeautifulSoup(response.content, "html.parser")


    elements = soup.find_all(class_="ind", indent=0)

  
    comments = [e.find_next(class_="comment") for e in elements]
    print(f"Comments found: {len(comments)}")

    keywords = {
        "python":     0,
        "javascript": 0,
        "typescript": 0,
        "go":         0,
        "c#":         0,
        "java":       0,
        "rust":       0,
    }

 
    for comment in comments:
      
        comment_text = comment.get_text().lower()

       
        words = comment_text.split(" ")

   
        words = {w.strip(".,/:;!@") for w in words}

      
        for k in keywords:
            if k in words:
                keywords[k] += 1

    print(keywords)

  
    plt.figure(figsize=(10, 6))
    bars = plt.bar(keywords.keys(), keywords.values(), color="steelblue", edgecolor="black")

    for bar, val in zip(bars, keywords.values()):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.3,
            str(val),
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="bold",
        )

    plt.xlabel("Programming Language", fontsize=13)
    plt.ylabel("# of Job Post Mentions", fontsize=13)
    plt.title("Programming Languages in HN 'Who is Hiring?' (Feb 2025)", fontsize=14)
    plt.tight_layout()
    plt.savefig("language_mentions.png", dpi=150)
    plt.show()
    print("Chart saved as language_mentions.png")


if __name__ == "__main__":
    main()
