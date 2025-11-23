from __future__ import annotations

from typing import Dict, List

from bs4 import BeautifulSoup


def alt_text_check(html: str | None) -> Dict[str, object]:
    """
    Scan HTML for <img> tags and flag missing or empty alt attributes.
    """
    if not html or not html.strip():
        return {"images_total": 0, "images_missing_alt": 0, "issues": []}

    soup = BeautifulSoup(html, "html.parser")
    images = soup.find_all("img")

    issues: List[Dict[str, str]] = []
    images_total = len(images)
    images_missing_alt = 0

    for image in images:
        raw_alt = image.get("alt")
        alt_value = raw_alt if raw_alt is not None else ""
        src_value = image.get("src") or ""

        if raw_alt is None or alt_value.strip() == "":
            details = (
                "Image missing alt attribute."
                if raw_alt is None
                else "Image alt text is empty."
            )

            issues.append(
                {
                    "source": "alt_text_check",
                    "type": "missing_alt_text",
                    "src": src_value,
                    "alt": alt_value,
                    "severity": "warning",
                    "details": details,
                }
            )
            images_missing_alt += 1

    return {
        "images_total": images_total,
        "images_missing_alt": images_missing_alt,
        "issues": issues,
    }
