import httpx
from bs4 import BeautifulSoup
from datetime import datetime, timezone
from typing import Optional
import json
import asyncio


SAUDI_COMPANIES = [
    "Aramco", "Saudi Aramco", "SABIC", "STC", "stc", "NEOM", "Almarai",
    "Saudi Electricity Company", "Ma'aden", "Maaden", "ACWA Power",
    "Saudi Airlines", "Saudia", "Al Rajhi Bank", "SNB", "Saudi National Bank",
    "Riyad Bank", "SABB", "Alinma Bank", "Red Sea Global", "Roshn",
    "Saudi Telecom", "Mobily", "Zain KSA", "Baan", "Jarir",
    "Abdul Latif Jameel", "Olayan Group", "Dallah", "Binladin Group",
    "Saudi Binladin", "Al Faisaliah", "Panda", "Extra", "Jahez",
    "Elm", "Thiqah", "Lean", "Tamkeen", "Takamol",
]


class JobScraper:
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    async def search(
        self,
        keywords: str,
        location: Optional[str] = None,
        country: Optional[str] = None,
        job_type: Optional[str] = None,
        platform: Optional[str] = None,
    ) -> list[dict]:
        from services.company_scraper import CompanyScraper

        tasks = []

        if platform and platform != "all":
            if platform == "companies":
                company_scraper = CompanyScraper()
                return await company_scraper.search_all_companies(keywords)
            platforms = [platform]
        else:
            platforms = ["indeed_sa", "bayt", "linkedin_sa", "companies"]

        for p in platforms:
            if p == "indeed_sa":
                tasks.append(self._search_indeed_sa(keywords, location))
            elif p == "remoteok":
                tasks.append(self._search_remoteok(keywords))
            elif p == "arbeitnow":
                tasks.append(self._search_arbeitnow(keywords))
            elif p == "bayt":
                tasks.append(self._search_bayt(keywords, location))
            elif p == "linkedin_sa":
                tasks.append(self._search_linkedin_sa(keywords, location))
            elif p == "companies":
                company_scraper = CompanyScraper()
                tasks.append(company_scraper.search_all_companies(keywords))

        results = await asyncio.gather(*tasks, return_exceptions=True)
        jobs = []
        for r in results:
            if isinstance(r, list):
                jobs.extend(r)

        # Deduplicate by URL
        seen = set()
        unique_jobs = []
        for j in jobs:
            if j["url"] not in seen:
                seen.add(j["url"])
                unique_jobs.append(j)

        return unique_jobs

    async def _search_indeed_sa(self, keywords: str, location: Optional[str] = None) -> list[dict]:
        all_jobs = []
        seen_urls = set()
        queries = [keywords]
        for company in SAUDI_COMPANIES[:15]:
            queries.append(f"{keywords} {company}")

        for query in queries[:5]:
            try:
                q = query.replace(" ", "+")
                loc = (location or "Riyadh").replace(" ", "+")
                url = f"https://sa.indeed.com/jobs?q={q}&l={loc}&fromage=14"

                async with httpx.AsyncClient(headers=self.HEADERS, timeout=30, follow_redirects=True) as client:
                    response = await client.get(url)
                    if response.status_code != 200:
                        continue

                soup = BeautifulSoup(response.text, "html.parser")
                cards = soup.select(".job_seen_beacon, .jobsearch-ResultsList .result, .tapItem, [data-jk]")

                for card in cards[:15]:
                    title_el = card.select_one("h2 a, .jobTitle a, a.jcs-JobTitle, h2 span")
                    company_el = card.select_one(".companyName, [data-testid='company-name'], .company, span.css-63koeb")
                    location_el = card.select_one(".companyLocation, [data-testid='text-location'], .location")

                    if not title_el:
                        continue

                    href = ""
                    link = card.select_one("a[href]")
                    if link:
                        href = link.get("href", "")
                    job_url = f"https://sa.indeed.com{href}" if href.startswith("/") else (href or f"https://sa.indeed.com/jobs?q={q}")

                    if job_url in seen_urls:
                        continue
                    seen_urls.add(job_url)

                    all_jobs.append({
                        "title": title_el.get_text(strip=True),
                        "company": company_el.get_text(strip=True) if company_el else "Unknown",
                        "location": location_el.get_text(strip=True) if location_el else "Saudi Arabia",
                        "country": "Saudi Arabia",
                        "url": job_url,
                        "platform": "indeed_sa",
                        "posted_date": datetime.now(timezone.utc),
                    })
            except Exception:
                continue

        return all_jobs

    async def _search_bayt(self, keywords: str, location: Optional[str] = None) -> list[dict]:
        try:
            q = keywords.replace(" ", "-").lower()
            url = f"https://www.bayt.com/en/saudi-arabia/jobs/{q}-jobs/"

            async with httpx.AsyncClient(headers=self.HEADERS, timeout=30, follow_redirects=True) as client:
                response = await client.get(url)
                if response.status_code != 200:
                    return []

            soup = BeautifulSoup(response.text, "html.parser")
            jobs = []
            cards = soup.select("[data-js-aid='jobListing'], .has-pointer-d, li[data-job-id]")

            for card in cards[:20]:
                title_el = card.select_one("h2 a, .jb-title a, a[data-js-aid='jobTitle']")
                company_el = card.select_one(".jb-company, [data-js-aid='company'], .t-default")
                location_el = card.select_one(".jb-loc, [data-js-aid='location']")

                if not title_el:
                    continue

                href = title_el.get("href", "")
                job_url = f"https://www.bayt.com{href}" if href.startswith("/") else href

                jobs.append({
                    "title": title_el.get_text(strip=True),
                    "company": company_el.get_text(strip=True) if company_el else "Unknown",
                    "location": location_el.get_text(strip=True) if location_el else "Saudi Arabia",
                    "country": "Saudi Arabia",
                    "url": job_url,
                    "platform": "bayt",
                    "posted_date": datetime.now(timezone.utc),
                })
            return jobs
        except Exception:
            return []

    async def _search_linkedin_sa(self, keywords: str, location: Optional[str] = None) -> list[dict]:
        try:
            q = keywords.replace(" ", "%20")
            url = f"https://www.linkedin.com/jobs/search?keywords={q}&location=Saudi%20Arabia&f_TPR=r604800"

            async with httpx.AsyncClient(headers=self.HEADERS, timeout=30, follow_redirects=True) as client:
                response = await client.get(url)
                if response.status_code != 200:
                    return []

            soup = BeautifulSoup(response.text, "html.parser")
            jobs = []
            cards = soup.select(".base-card, .job-search-card, li")

            for card in cards[:20]:
                title_el = card.select_one("h3, .base-search-card__title")
                company_el = card.select_one("h4, .base-search-card__subtitle")
                location_el = card.select_one(".job-search-card__location, .base-search-card__metadata")
                link_el = card.select_one("a.base-card__full-link, a[href*='linkedin.com/jobs']")

                if not title_el or not link_el:
                    continue

                job_url = link_el.get("href", "")

                jobs.append({
                    "title": title_el.get_text(strip=True),
                    "company": company_el.get_text(strip=True) if company_el else "Unknown",
                    "location": location_el.get_text(strip=True) if location_el else "Saudi Arabia",
                    "country": "Saudi Arabia",
                    "url": job_url,
                    "platform": "linkedin",
                    "posted_date": datetime.now(timezone.utc),
                })
            return jobs
        except Exception:
            return []

    async def _search_remoteok(self, keywords: str) -> list[dict]:
        try:
            url = "https://remoteok.com/api"
            async with httpx.AsyncClient(headers=self.HEADERS, timeout=30) as client:
                response = await client.get(url)
                if response.status_code != 200:
                    return []

            data = response.json()
            if isinstance(data, list) and len(data) > 0:
                data = data[1:]

            jobs = []
            kw_lower = keywords.lower().split()
            for item in data[:100]:
                title = item.get("position", "")
                tags = [t.lower() for t in item.get("tags", [])]
                desc = item.get("description", "").lower()

                if not any(k in title.lower() or k in desc or k in tags for k in kw_lower):
                    continue

                job_location = item.get("location", "Remote") or "Remote"

                jobs.append({
                    "title": title,
                    "company": item.get("company", "Unknown"),
                    "location": job_location,
                    "country": "Remote / Saudi Arabia",
                    "description": item.get("description", "")[:2000],
                    "url": item.get("url", f"https://remoteok.com/remote-jobs/{item.get('id', '')}"),
                    "platform": "remoteok",
                    "salary_min": self._parse_salary(item.get("salary_min")),
                    "salary_max": self._parse_salary(item.get("salary_max")),
                    "posted_date": datetime.now(timezone.utc),
                    "keywords": json.dumps(item.get("tags", [])),
                })
                if len(jobs) >= 15:
                    break
            return jobs
        except Exception:
            return []

    async def _search_arbeitnow(self, keywords: str) -> list[dict]:
        try:
            url = "https://www.arbeitnow.com/api/job-board-api"
            async with httpx.AsyncClient(headers=self.HEADERS, timeout=30) as client:
                response = await client.get(url)
                if response.status_code != 200:
                    return []

            data = response.json()
            items = data.get("data", [])
            jobs = []
            kw_lower = keywords.lower().split()

            for item in items:
                title = item.get("title", "")
                desc = item.get("description", "").lower()
                tags = [t.lower() for t in item.get("tags", [])]
                loc = item.get("location", "").lower()

                if not any(k in title.lower() or k in desc or k in tags for k in kw_lower):
                    continue

                if "saudi" in loc or "riyadh" in loc or "jeddah" in loc or "dammam" in loc or "remote" in loc:
                    jobs.append({
                        "title": title,
                        "company": item.get("company_name", "Unknown"),
                        "location": item.get("location", ""),
                        "country": "Saudi Arabia",
                        "description": item.get("description", "")[:2000],
                        "url": item.get("url", ""),
                        "platform": "arbeitnow",
                        "job_type": "remote" if item.get("remote", False) else "onsite",
                        "posted_date": datetime.now(timezone.utc),
                        "keywords": json.dumps(item.get("tags", [])),
                    })
                    if len(jobs) >= 15:
                        break
            return jobs
        except Exception:
            return []

    def _parse_salary(self, val) -> int | None:
        if val is None:
            return None
        try:
            return int(val)
        except (ValueError, TypeError):
            return None
