from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models.credential import Credential
from utils.security import decrypt_value


class AutoApplier:
    """
    Handles automated job applications.
    For platforms with APIs (like some job boards), it submits applications directly.
    For others, it prepares application data and can use browser automation.
    """

    async def apply(self, user, job, db: AsyncSession) -> dict:
        credential = await self._get_credential(user.id, job.platform, db)

        if job.platform == "remoteok":
            return await self._apply_redirect(job, credential)
        elif job.platform == "indeed":
            return await self._apply_redirect(job, credential)
        elif job.platform == "arbeitnow":
            return await self._apply_redirect(job, credential)
        else:
            return await self._apply_redirect(job, credential)

    async def _get_credential(self, user_id: int, platform: str | None, db: AsyncSession) -> dict | None:
        if not platform:
            return None
        result = await db.execute(
            select(Credential).where(
                Credential.user_id == user_id,
                Credential.platform == platform,
            )
        )
        cred = result.scalar_one_or_none()
        if cred:
            return {
                "id": cred.id,
                "email": cred.email,
                "password": decrypt_value(cred.encrypted_password),
                "platform": cred.platform,
            }
        return None

    async def _apply_redirect(self, job, credential: dict | None) -> dict:
        """
        For jobs that require visiting the site to apply.
        Logs the application URL and credential used.
        In production, this would use Selenium/Playwright for browser automation.
        """
        notes = f"Application link: {job.url}"
        if credential:
            notes += f"\nUse account: {credential['email']} on {credential['platform']}"
            return {
                "credential_id": credential["id"],
                "notes": notes,
                "method": "redirect",
                "url": job.url,
            }
        return {
            "credential_id": None,
            "notes": notes + "\nNo saved credential for this platform - manual login needed",
            "method": "redirect",
            "url": job.url,
        }

    async def _apply_with_browser(self, job, credential: dict, cv_path: str, cover_letter: str) -> dict:
        """
        Browser-based auto-application using Selenium.
        This is a placeholder for platform-specific automation.
        Each platform would need its own form-filling logic.
        """
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            from selenium.webdriver.common.by import By
            import time

            options = Options()
            options.add_argument("--headless")
            options.add_argument("--no-sandbox")

            driver = webdriver.Chrome(options=options)
            driver.get(job.url)
            time.sleep(3)

            page_text = driver.page_source
            driver.quit()

            return {
                "credential_id": credential.get("id"),
                "notes": f"Visited {job.url} - browser automation attempted",
                "method": "browser",
            }
        except Exception as e:
            return {
                "credential_id": credential.get("id") if credential else None,
                "notes": f"Browser automation failed: {str(e)}. Manual application needed at {job.url}",
                "method": "manual",
            }
