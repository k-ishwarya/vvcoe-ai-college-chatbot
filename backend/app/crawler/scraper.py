"""
VVCOE Website Crawler
Automatically discovers and crawls internal pages from the VVCOE website.
"""

import asyncio
import logging
import re
import time
from datetime import datetime, timezone
from typing import Optional, Set
from urllib.parse import urljoin, urlparse, urlunparse
from urllib.robotparser import RobotFileParser

import httpx
from bs4 import BeautifulSoup

from app.core.config import settings

logger = logging.getLogger(__name__)


class VVCOECrawler:
    """Web crawler that automatically discovers VVCOE website pages."""

    SKIP_EXTENSIONS = {
        ".jpg", ".jpeg", ".png", ".gif", ".svg", ".ico", ".webp",
        ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
        ".zip", ".rar", ".tar", ".gz", ".mp4", ".mp3", ".avi",
        ".css", ".js", ".json", ".xml", ".woff", ".woff2", ".ttf", ".eot"
    }

    CATEGORY_KEYWORDS = {
        "admissions": ["admission", "apply", "application", "eligibility", "entrance", "jee", "neet"],
        "courses": ["course", "program", "curriculum", "syllabus", "b.e", "b.tech", "m.tech", "mba", "mca"],
        "departments": ["department", "cse", "ece", "mech", "civil", "eee", "it", "aids", "aiml"],
        "placements": ["placement", "career", "recruitment", "company", "package", "job"],
        "hostel": ["hostel", "accommodation", "dormitory", "room", "boarding"],
        "transport": ["transport", "bus", "shuttle", "commute"],
        "scholarships": ["scholarship", "financial", "aid", "fee", "waiver"],
        "facilities": ["facility", "lab", "library", "sports", "canteen", "infrastructure"],
        "contact": ["contact", "address", "phone", "email", "reach", "location"],
        "about": ["about", "history", "vision", "mission", "principal", "management"],
        "faculty": ["faculty", "staff", "professor", "lecturer", "hod", "head"],
        "events": ["event", "seminar", "workshop", "fest", "cultural", "sports"],
        "research": ["research", "publication", "journal", "project", "innovation"],
    }

    def __init__(
        self,
        base_url: str = None,
        max_pages: int = None,
        max_depth: int = None,
        delay: float = None,
        stop_event: asyncio.Event = None,
    ):
        self.base_url = (base_url or settings.CRAWL_BASE_URL).rstrip("/")
        self.max_pages = max_pages or settings.CRAWL_MAX_PAGES
        self.max_depth = max_depth or settings.CRAWL_MAX_DEPTH
        self.delay = delay or settings.CRAWL_DELAY_SECONDS
        self.stop_event = stop_event or asyncio.Event()
        self.domain = urlparse(self.base_url).netloc
        self.visited: Set[str] = set()
        self.failed: Set[str] = set()
        self.results = []
        self.robot_parser = RobotFileParser()
        self.stats = {
            "discovered": 0,
            "processed": 0,
            "failed": 0,
            "skipped": 0,
            "duplicate": 0,
        }

    def _normalize_url(self, url: str) -> str:
        """Normalize URL to avoid duplicates."""
        parsed = urlparse(url)
        # Remove fragments and trailing slashes
        normalized = urlunparse((
            parsed.scheme,
            parsed.netloc.lower(),
            parsed.path.rstrip("/") or "/",
            "",  # params
            parsed.query,
            "",  # fragment
        ))
        return normalized

    def _is_internal(self, url: str) -> bool:
        """Check if URL belongs to VVCOE domain."""
        parsed = urlparse(url)
        return "vvcoe.org" in parsed.netloc or parsed.netloc == ""

    def _should_skip(self, url: str) -> bool:
        """Check if URL should be skipped."""
        parsed = urlparse(url)
        path = parsed.path.lower()
        # Skip by extension
        for ext in self.SKIP_EXTENSIONS:
            if path.endswith(ext):
                return True
        # Skip common non-content patterns
        skip_patterns = ["#", "javascript:", "mailto:", "tel:", "whatsapp:"]
        for pattern in skip_patterns:
            if pattern in url.lower():
                return True
        return False

    def _setup_robot_parser(self):
        """Load robots.txt rules."""
        try:
            robots_url = f"{self.base_url}/robots.txt"
            self.robot_parser.set_url(robots_url)
            self.robot_parser.read()
            logger.info("Loaded robots.txt")
        except Exception as e:
            logger.warning(f"Could not load robots.txt: {e}")

    def _can_fetch(self, url: str) -> bool:
        """Check robots.txt permission."""
        try:
            return self.robot_parser.can_fetch("*", url)
        except Exception:
            return True  # Allow if uncertain

    def _detect_category(self, url: str, title: str, content: str) -> str:
        """Auto-detect content category from URL and content."""
        text = f"{url} {title} {content[:500]}".lower()
        for category, keywords in self.CATEGORY_KEYWORDS.items():
            if any(kw in text for kw in keywords):
                return category
        return "general"

    def _extract_links(self, soup: BeautifulSoup, current_url: str) -> list[str]:
        """Extract all internal links from a page."""
        links = []
        for anchor in soup.find_all("a", href=True):
            href = anchor["href"].strip()
            if not href or href.startswith("#"):
                continue
            full_url = urljoin(current_url, href)
            normalized = self._normalize_url(full_url)
            if self._is_internal(normalized) and not self._should_skip(normalized):
                links.append(normalized)
        return links

    def _extract_content(self, soup: BeautifulSoup) -> dict:
        """Extract meaningful content from HTML."""
        # Remove noise elements
        for tag in soup(["script", "style", "nav", "footer", "header",
                          "noscript", "iframe", "form", "button", "input"]):
            tag.decompose()

        # Extract title
        title = ""
        if soup.title:
            title = soup.title.get_text(strip=True)
        elif soup.find("h1"):
            title = soup.find("h1").get_text(strip=True)

        # Extract main content areas
        main_content = ""
        content_selectors = [
            "main", "article", "[role='main']",
            ".content", ".main-content", "#content", "#main",
            ".container", ".page-content", ".entry-content"
        ]
        content_element = None
        for selector in content_selectors:
            content_element = soup.select_one(selector)
            if content_element:
                break

        if not content_element:
            content_element = soup.body or soup

        # Extract structured content
        parts = []
        for tag in content_element.find_all(["h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "td", "th"]):
            text = tag.get_text(separator=" ", strip=True)
            if len(text) > 10:  # Skip very short snippets
                if tag.name in ["h1", "h2", "h3"]:
                    parts.append(f"\n## {text}\n")
                elif tag.name in ["h4", "h5", "h6"]:
                    parts.append(f"\n### {text}\n")
                elif tag.name == "li":
                    parts.append(f"• {text}")
                else:
                    parts.append(text)

        main_content = "\n".join(parts)

        # Clean whitespace
        main_content = re.sub(r"\n{3,}", "\n\n", main_content)
        main_content = re.sub(r"[ \t]+", " ", main_content)
        main_content = main_content.strip()

        return {"title": title, "content": main_content}

    async def crawl_page(self, client: httpx.AsyncClient, url: str, depth: int) -> Optional[dict]:
        """Crawl a single page and return extracted data."""
        if self.stop_event.is_set():
            return None

        if url in self.visited:
            self.stats["duplicate"] += 1
            return None

        if not self._can_fetch(url):
            logger.info(f"Blocked by robots.txt: {url}")
            self.stats["skipped"] += 1
            return None

        self.visited.add(url)

        try:
            response = await client.get(url, timeout=15.0, follow_redirects=True)
            if response.status_code != 200:
                logger.warning(f"HTTP {response.status_code}: {url}")
                self.stats["failed"] += 1
                self.failed.add(url)
                return None

            content_type = response.headers.get("content-type", "")
            if "text/html" not in content_type:
                self.stats["skipped"] += 1
                return None

            soup = BeautifulSoup(response.text, "lxml")
            extracted = self._extract_content(soup)

            if len(extracted["content"]) < 100:
                logger.debug(f"Skipping thin content: {url}")
                self.stats["skipped"] += 1
                return None

            links = self._extract_links(soup, url)
            category = self._detect_category(url, extracted["title"], extracted["content"])

            self.stats["processed"] += 1
            self.stats["discovered"] = len(self.visited) + len(links)

            return {
                "url": url,
                "title": extracted["title"],
                "content": extracted["content"],
                "category": category,
                "depth": depth,
                "links": links,
                "crawled_at": datetime.now(timezone.utc).isoformat(),
            }

        except httpx.TimeoutException:
            logger.warning(f"Timeout crawling: {url}")
            self.stats["failed"] += 1
            self.failed.add(url)
        except Exception as e:
            logger.error(f"Error crawling {url}: {e}")
            self.stats["failed"] += 1
            self.failed.add(url)

        return None

    async def crawl(self, progress_callback=None) -> list[dict]:
        """Main crawl loop - BFS from base URL."""
        self._setup_robot_parser()
        self.results = []
        queue = [(self.base_url, 0)]  # (url, depth)
        queued_urls: Set[str] = {self.base_url}

        headers = {
            "User-Agent": "VVCOE-AI-Chatbot-Crawler/1.0 (Educational Purpose; Contact: admin@vvcoe.org)",
            "Accept": "text/html,application/xhtml+xml",
            "Accept-Language": "en-US,en;q=0.9",
        }

        limits = httpx.Limits(max_connections=5, max_keepalive_connections=5)
        timeout = httpx.Timeout(15.0)

        async with httpx.AsyncClient(headers=headers, limits=limits, timeout=timeout) as client:
            while queue and len(self.results) < self.max_pages and not self.stop_event.is_set():
                current_url, current_depth = queue.pop(0)
                logger.info(f"Crawling [{current_depth}]: {current_url}")

                result = await self.crawl_page(client, current_url, current_depth)

                if result:
                    self.results.append(result)
                    if progress_callback:
                        await progress_callback(self.stats, result)

                    # Enqueue discovered links
                    if current_depth < self.max_depth:
                        for link in result.get("links", []):
                            if link not in queued_urls and link not in self.visited:
                                queued_urls.add(link)
                                queue.append((link, current_depth + 1))
                                self.stats["discovered"] = len(queued_urls)

                await asyncio.sleep(self.delay)

        logger.info(f"Crawl complete. Processed: {self.stats['processed']}, Failed: {self.stats['failed']}")
        return self.results
