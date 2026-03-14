import httpx
from bs4 import BeautifulSoup
from datetime import datetime, timezone
from typing import Optional
import json
import asyncio
import re


SAUDI_CAREER_PAGES = [
    {
        "name": "Saudi Aramco",
        "careers_url": "https://careers.aramco.com/search/",
        "base_url": "https://careers.aramco.com",
        "selectors": {
            "cards": ".job-listing, .search-results-item, [class*='job'], li.job-item, .card",
            "title": "h2 a, h3 a, .job-title a, a[href*='job'], .title a",
            "company_name": "Saudi Aramco",
        },
    },
    {
        "name": "NEOM",
        "careers_url": "https://careers.neom.com/careers/search?domain=neom.com",
        "base_url": "https://careers.neom.com",
        "selectors": {
            "cards": ".job-card, .career-card, [class*='job'], .opportunity, li[class*='job'], article",
            "title": "h2 a, h3 a, a[href*='careers'], .title, .job-title",
            "company_name": "NEOM",
        },
    },
    {
        "name": "SABIC",
        "careers_url": "https://jobs.sabic.com/search/?q=&locationsearch=Saudi+Arabia",
        "base_url": "https://jobs.sabic.com",
        "selectors": {
            "cards": ".job-listing, .jobTitle, tr.data-row, [class*='job'], .search-results-item",
            "title": "a.jobTitle-link, a[href*='job'], h3 a, .title a, span.jobTitle",
            "company_name": "SABIC",
        },
    },
    {
        "name": "STC",
        "careers_url": "https://careers.stc.com.sa/viewalljobs/",
        "base_url": "https://careers.stc.com.sa",
        "selectors": {
            "cards": ".job-listing, .data-row, [class*='job'], li.job-item, article, .card",
            "title": "a[href*='job'], h3 a, .job-title a, .title a",
            "company_name": "STC (stc)",
        },
    },
    {
        "name": "Red Sea Global",
        "careers_url": "https://careers.theredsea.sa/go/Job-Opportunities/7716923/",
        "base_url": "https://careers.theredsea.sa",
        "selectors": {
            "cards": ".data-row, .job-listing, [class*='job'], tr[class*='data'], article",
            "title": "a[href*='job'], .jobTitle a, h3 a, .title a, span.jobTitle a",
            "company_name": "Red Sea Global",
        },
    },
    {
        "name": "ACWA Power",
        "careers_url": "https://www.acwapower.com/careers/",
        "base_url": "https://www.acwapower.com",
        "selectors": {
            "cards": ".job-listing, [class*='career'], [class*='job'], article, .card",
            "title": "a[href*='career'], a[href*='job'], h3 a, .title a",
            "company_name": "ACWA Power",
        },
    },
    {
        "name": "Ma'aden",
        "careers_url": "https://www.maaden.com.sa/en/careers",
        "base_url": "https://www.maaden.com.sa",
        "selectors": {
            "cards": ".job-listing, [class*='career'], [class*='job'], article, .card, li",
            "title": "a[href*='career'], a[href*='job'], h3 a, h2 a",
            "company_name": "Ma'aden",
        },
    },
    {
        "name": "Almarai",
        "careers_url": "https://www.almarai.com/en/careers",
        "base_url": "https://www.almarai.com",
        "selectors": {
            "cards": ".job-listing, [class*='career'], [class*='job'], article, .card",
            "title": "a[href*='career'], a[href*='job'], h3 a, h2 a",
            "company_name": "Almarai",
        },
    },
    {
        "name": "Al Rajhi Bank",
        "careers_url": "https://www.alrajhibank.com.sa/en/alrajhi-group/careers",
        "base_url": "https://www.alrajhibank.com.sa",
        "selectors": {
            "cards": ".job-listing, [class*='career'], [class*='job'], article, .card",
            "title": "a[href*='career'], a[href*='job'], h3 a, h2 a",
            "company_name": "Al Rajhi Bank",
        },
    },
    {
        "name": "Saudi National Bank (SNB)",
        "careers_url": "https://www.snb.com/en/careers/",
        "base_url": "https://www.snb.com",
        "selectors": {
            "cards": ".job-listing, [class*='career'], [class*='job'], article, .card",
            "title": "a[href*='career'], a[href*='job'], h3 a, h2 a",
            "company_name": "Saudi National Bank",
        },
    },
    {
        "name": "ROSHN",
        "careers_url": "https://www.roshn.sa/en/careers",
        "base_url": "https://www.roshn.sa",
        "selectors": {
            "cards": ".job-listing, [class*='career'], [class*='job'], article, .card",
            "title": "a[href*='career'], a[href*='job'], h3 a, h2 a",
            "company_name": "ROSHN",
        },
    },
    {
        "name": "Elm",
        "careers_url": "https://www.elm.sa/en/careers",
        "base_url": "https://www.elm.sa",
        "selectors": {
            "cards": ".job-listing, [class*='career'], [class*='job'], article, .card",
            "title": "a[href*='career'], a[href*='job'], h3 a, h2 a",
            "company_name": "Elm",
        },
    },
]


class CompanyScraper:
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9,ar;q=0.8",
    }

    async def search_all_companies(self, keywords: str) -> list[dict]:
        tasks = [self._scrape_company(company, keywords) for company in SAUDI_CAREER_PAGES]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        jobs = []
        for r in results:
            if isinstance(r, list):
                jobs.extend(r)
        return jobs

    async def search_company(self, company_name: str, keywords: str) -> list[dict]:
        company = next((c for c in SAUDI_CAREER_PAGES if c["name"].lower() == company_name.lower()), None)
        if not company:
            return []
        return await self._scrape_company(company, keywords)

    async def _scrape_company(self, company: dict, keywords: str) -> list[dict]:
        jobs = []
        try:
            async with httpx.AsyncClient(headers=self.HEADERS, timeout=30, follow_redirects=True) as client:
                response = await client.get(company["careers_url"])
                if response.status_code != 200:
                    jobs.append(self._fallback_job(company, keywords))
                    return jobs

                soup = BeautifulSoup(response.text, "html.parser")

            # Try to find job links from page
            all_links = soup.find_all("a", href=True)
            kw_lower = [k.lower() for k in keywords.split()]
            seen_urls = set()

            for link in all_links:
                href = link.get("href", "")
                text = link.get_text(strip=True)
                if not text or len(text) < 3 or len(text) > 200:
                    continue

                is_job_link = any(x in href.lower() for x in ["job", "career", "position", "opening", "vacanc", "apply"])
                has_keyword = any(k in text.lower() for k in kw_lower) if kw_lower else True

                if is_job_link and text and (has_keyword or not kw_lower[0]):
                    full_url = href if href.startswith("http") else f"{company['base_url']}{href}"
                    if full_url in seen_urls:
                        continue
                    seen_urls.add(full_url)

                    jobs.append({
                        "title": text[:200],
                        "company": company["selectors"]["company_name"],
                        "location": "Saudi Arabia",
                        "country": "Saudi Arabia",
                        "url": full_url,
                        "platform": f"company_{company['name'].lower().replace(' ', '_')}",
                        "posted_date": datetime.now(timezone.utc),
                        "description": f"Job at {company['name']} - Apply directly on company website",
                    })

            # Also try structured selectors
            for selector in company["selectors"]["cards"].split(", "):
                cards = soup.select(selector.strip())
                for card in cards[:20]:
                    for title_sel in company["selectors"]["title"].split(", "):
                        title_el = card.select_one(title_sel.strip())
                        if title_el:
                            text = title_el.get_text(strip=True)
                            href = title_el.get("href", "") or ""
                            if not href:
                                parent_a = title_el.find_parent("a")
                                if parent_a:
                                    href = parent_a.get("href", "")

                            if text and len(text) > 3:
                                full_url = href if href.startswith("http") else f"{company['base_url']}{href}"
                                if full_url not in seen_urls:
                                    seen_urls.add(full_url)
                                    has_kw = any(k in text.lower() for k in kw_lower)
                                    if has_kw or not keywords:
                                        jobs.append({
                                            "title": text[:200],
                                            "company": company["selectors"]["company_name"],
                                            "location": "Saudi Arabia",
                                            "country": "Saudi Arabia",
                                            "url": full_url,
                                            "platform": f"company_{company['name'].lower().replace(' ', '_')}",
                                            "posted_date": datetime.now(timezone.utc),
                                        })
                            break

            if not jobs:
                jobs.append(self._fallback_job(company, keywords))

        except Exception:
            jobs.append(self._fallback_job(company, keywords))

        return jobs[:15]

    def _fallback_job(self, company: dict, keywords: str) -> dict:
        return {
            "title": f"{keywords} - Careers at {company['name']}",
            "company": company["selectors"]["company_name"],
            "location": "Saudi Arabia",
            "country": "Saudi Arabia",
            "url": company["careers_url"],
            "platform": f"company_{company['name'].lower().replace(' ', '_')}",
            "posted_date": datetime.now(timezone.utc),
            "description": f"Visit {company['name']} careers page to find {keywords} positions. Apply directly at: {company['careers_url']}",
        }


def get_all_company_career_urls() -> list[dict]:
    return [
        {"name": c["name"], "url": c["careers_url"]}
        for c in SAUDI_CAREER_PAGES
    ]
