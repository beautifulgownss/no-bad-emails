from __future__ import annotations

from typing import Dict, List
from urllib.parse import parse_qs, urlparse

from bs4 import BeautifulSoup


def link_and_utm_check(html: str | None) -> Dict[str, object]:
    """
    Scan HTML <a> tags for invalid URLs and missing UTMs.
    Returns summary counts and a list of issue dictionaries.
    """
    if not html or not html.strip():
        return {"links_total": 0, "links_with_issues": 0, "issues": []}

    soup = BeautifulSoup(html, "html.parser")
    anchors = [a for a in soup.find_all("a") if a.has_attr("href")]

    issues: List[Dict[str, str]] = []
    links_total = len(anchors)
    links_with_issues = 0

    placeholder_values = {"", "#", "javascript:void(0)", "javascript:;", "javascript:"}

    for anchor in anchors:
        href_raw = anchor.get("href") or ""
        href = href_raw.strip()
        anchor_text = anchor.get_text(strip=True) or ""
        link_has_issue = False

        lowered = href.lower()

        if lowered in placeholder_values:
            issues.append(
                {
                    "source": "link_and_utm_check",
                    "type": "invalid_url",
                    "href": href_raw,
                    "text": anchor_text,
                    "severity": "warning",
                    "details": "Link href is empty or a placeholder.",
                }
            )
            link_has_issue = True
        else:
            try:
                parsed = urlparse(href)
            except ValueError:
                parsed = None
                issues.append(
                    {
                        "source": "link_and_utm_check",
                        "type": "invalid_url",
                        "href": href_raw,
                        "text": anchor_text,
                        "severity": "warning",
                        "details": "Link href could not be parsed as a URL.",
                    }
                )
                link_has_issue = True

            if parsed:
                scheme = (parsed.scheme or "").lower()
                if scheme in ("http", "https"):
                    href_for_filter = href.lower()
                    if "unsubscribe" not in href_for_filter and "#unsubscribe" not in href_for_filter:
                        qs = parse_qs(parsed.query)
                        missing = [
                            param
                            for param in ("utm_source", "utm_campaign")
                            if not qs.get(param)
                        ]
                        if missing:
                            issues.append(
                                {
                                    "source": "link_and_utm_check",
                                    "type": "missing_utm",
                                    "href": href_raw,
                                    "text": anchor_text,
                                    "severity": "warning",
                                    "details": f"Missing UTM params: {', '.join(missing)}",
                                }
                            )
                            link_has_issue = True

        if link_has_issue:
            links_with_issues += 1

    return {
        "links_total": links_total,
        "links_with_issues": links_with_issues,
        "issues": issues,
    }
