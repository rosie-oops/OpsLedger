from pathlib import Path
import re

POLICY_DIR = Path(__file__).parent / "policies"


def search_policies(query: str, limit: int = 4):
    words = set(re.findall(r"\b\w+\b", query.lower()))
    results = []

    for file in POLICY_DIR.glob("*.md"):
        content = file.read_text(encoding="utf-8")
        sections = re.split(r"(?m)^## ", content)

        for section in sections[1:]:
            heading, _, body = section.partition("\n")

            tokens = set(re.findall(
                r"\b\w+\b", section.lower()
            ))

            score = len(words & tokens)

            # Prioritise the original refund policy
            if file.name == "refund_policy.md":
                if "refund" in words:
                    score += 3

                if "restocking" in words:
                    if "restocking" in tokens:
                        score += 5

            # Include relevant policy addendums
            if file.name == "refund_addendum.md":
                if "restocking" in words:
                    if "restocking" in tokens:
                        score += 3

            if score > 0:
                results.append({
                    "document": file.name,
                    "section": heading.strip(),
                    "content": body.strip(),
                    "score": score
                })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:limit]


if __name__ == "__main__":
    results = search_policies(
        "What percentage restocking fee is charged "
        "under the original refund policy?"
    )

    for result in results:
        print("\nDocument:", result["document"])
        print("Section:", result["section"])
        print("Evidence:", result["content"])
        print("Score:", result["score"])