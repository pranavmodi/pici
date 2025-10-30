import asyncio
import httpx
from typing import List, Dict, Any, Optional
from serpapi import GoogleSearch
import requests
from bs4 import BeautifulSoup

from backend.app.core.config import settings


class SearchService:
    def __init__(self):
        self.serpapi_key = settings.SERPAPI_API_KEY
        self.google_api_key = settings.GOOGLE_API_KEY
        self.google_cse_id = settings.GOOGLE_CSE_ID

    async def search_competitors(
        self,
        firm_location: str,
        practice_areas: List[str],
        search_radius: int = 50
    ) -> List[Dict[str, Any]]:
        """Search for competitor firms using multiple search strategies"""

        competitors = []

        # Strategy 1: SerpAPI Google Search
        if self.serpapi_key:
            serpapi_results = await self._search_with_serpapi(firm_location, practice_areas)
            competitors.extend(serpapi_results)

        # Strategy 2: Google Custom Search API
        if self.google_api_key and self.google_cse_id:
            google_results = await self._search_with_google_api(firm_location, practice_areas)
            competitors.extend(google_results)

        # Strategy 3: Legal directories search
        directory_results = await self._search_legal_directories(firm_location, practice_areas)
        competitors.extend(directory_results)

        # Remove duplicates and return top results
        return self._deduplicate_results(competitors)[:20]

    async def _search_with_serpapi(
        self,
        location: str,
        practice_areas: List[str]
    ) -> List[Dict[str, Any]]:
        """Search using SerpAPI"""

        results = []

        for practice_area in practice_areas[:3]:  # Limit to top 3 practice areas
            query = f"{practice_area} lawyer {location}"

            try:
                search = GoogleSearch({
                    "q": query,
                    "location": location,
                    "api_key": self.serpapi_key,
                    "num": 10
                })

                search_results = await asyncio.to_thread(search.get_dict)

                if "organic_results" in search_results:
                    for result in search_results["organic_results"]:
                        competitor_data = await self._extract_firm_data_from_result(result, practice_area)
                        if competitor_data:
                            results.append(competitor_data)

            except Exception as e:
                print(f"SerpAPI search error for '{query}': {e}")

        return results

    async def _search_with_google_api(
        self,
        location: str,
        practice_areas: List[str]
    ) -> List[Dict[str, Any]]:
        """Search using Google Custom Search API"""

        results = []

        for practice_area in practice_areas[:3]:
            query = f"{practice_area} attorney {location}"

            try:
                url = "https://www.googleapis.com/customsearch/v1"
                params = {
                    "key": self.google_api_key,
                    "cx": self.google_cse_id,
                    "q": query,
                    "num": 10
                }

                async with httpx.AsyncClient() as client:
                    response = await client.get(url, params=params)
                    search_data = response.json()

                if "items" in search_data:
                    for item in search_data["items"]:
                        competitor_data = await self._extract_firm_data_from_google_result(item, practice_area)
                        if competitor_data:
                            results.append(competitor_data)

            except Exception as e:
                print(f"Google API search error for '{query}': {e}")

        return results

    async def _search_legal_directories(
        self,
        location: str,
        practice_areas: List[str]
    ) -> List[Dict[str, Any]]:
        """Search legal directories like Avvo, Martindale-Hubbell, etc."""

        results = []

        # This is a simplified implementation
        # In a real application, you would implement specific scrapers for each directory
        directories = [
            "site:avvo.com",
            "site:martindale.com",
            "site:lawyers.com"
        ]

        for directory in directories:
            for practice_area in practice_areas[:2]:
                query = f"{directory} {practice_area} lawyer {location}"

                try:
                    # Use a simple HTTP request to search
                    search_url = f"https://www.google.com/search?q={query}"

                    # Note: This is a simplified approach
                    # In production, you should use proper APIs or implement rate limiting
                    # and respect robots.txt files

                except Exception as e:
                    print(f"Directory search error for '{query}': {e}")

        return results

    async def _extract_firm_data_from_result(
        self,
        result: Dict[str, Any],
        practice_area: str
    ) -> Optional[Dict[str, Any]]:
        """Extract firm data from a search result"""

        try:
            title = result.get("title", "")
            link = result.get("link", "")
            snippet = result.get("snippet", "")

            # Skip if this doesn't look like a law firm
            if not self._is_law_firm_result(title, snippet, link):
                return None

            # Extract firm name
            firm_name = self._extract_firm_name(title)

            # Get additional data by scraping the website
            website_data = await self._scrape_firm_website(link)

            return {
                "name": firm_name,
                "website": link,
                "description": snippet,
                "practice_areas": [practice_area],
                "location": website_data.get("location", ""),
                "phone": website_data.get("phone", ""),
                "email": website_data.get("email", ""),
                "source": "serpapi",
                "search_query": f"{practice_area} lawyer"
            }

        except Exception as e:
            print(f"Error extracting firm data: {e}")
            return None

    async def _extract_firm_data_from_google_result(
        self,
        item: Dict[str, Any],
        practice_area: str
    ) -> Optional[Dict[str, Any]]:
        """Extract firm data from Google Custom Search result"""

        try:
            title = item.get("title", "")
            link = item.get("link", "")
            snippet = item.get("snippet", "")

            if not self._is_law_firm_result(title, snippet, link):
                return None

            firm_name = self._extract_firm_name(title)
            website_data = await self._scrape_firm_website(link)

            return {
                "name": firm_name,
                "website": link,
                "description": snippet,
                "practice_areas": [practice_area],
                "location": website_data.get("location", ""),
                "phone": website_data.get("phone", ""),
                "email": website_data.get("email", ""),
                "source": "google_api",
                "search_query": f"{practice_area} attorney"
            }

        except Exception as e:
            print(f"Error extracting Google result data: {e}")
            return None

    def _is_law_firm_result(self, title: str, snippet: str, link: str) -> bool:
        """Check if a search result appears to be a law firm"""

        # Keywords that indicate this is a law firm
        firm_indicators = [
            "law firm", "attorney", "lawyer", "legal", "P.C.", "P.A.", "LLC", "LLP",
            "personal injury", "accident", "malpractice"
        ]

        # Keywords that indicate this is NOT a law firm
        exclude_indicators = [
            "directory", "review", "rating", "find", "search", "list",
            "wikipedia", "news", "blog", "article"
        ]

        text_to_check = f"{title} {snippet} {link}".lower()

        # Check for exclusion indicators first
        for exclude in exclude_indicators:
            if exclude in text_to_check:
                return False

        # Check for firm indicators
        for indicator in firm_indicators:
            if indicator in text_to_check:
                return True

        return False

    def _extract_firm_name(self, title: str) -> str:
        """Extract firm name from page title"""

        # Common patterns to clean up
        title = title.replace(" - Personal Injury Lawyer", "")
        title = title.replace(" | Law Firm", "")
        title = title.replace(" Attorney", "")
        title = title.replace(" Lawyer", "")

        # Take the first part before common separators
        separators = [" - ", " | ", " :: ", " • "]
        for sep in separators:
            if sep in title:
                title = title.split(sep)[0]

        return title.strip()

    async def _scrape_firm_website(self, url: str) -> Dict[str, Any]:
        """Scrape basic information from a firm's website"""

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url)

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')

                # Extract location information
                location = self._extract_location_from_page(soup)

                # Extract contact information
                phone = self._extract_phone_from_page(soup)
                email = self._extract_email_from_page(soup)

                # Extract practice areas
                practice_areas = self._extract_practice_areas_from_page(soup)

                return {
                    "location": location,
                    "phone": phone,
                    "email": email,
                    "practice_areas": practice_areas,
                    "page_title": soup.title.string if soup.title else "",
                    "meta_description": self._get_meta_description(soup)
                }

        except Exception as e:
            print(f"Error scraping website {url}: {e}")

        return {}

    def _extract_location_from_page(self, soup: BeautifulSoup) -> str:
        """Extract location information from page content"""

        # Look for common location patterns
        location_selectors = [
            'address',
            '[class*="address"]',
            '[class*="location"]',
            '[class*="contact"]'
        ]

        for selector in location_selectors:
            elements = soup.select(selector)
            for element in elements:
                text = element.get_text(strip=True)
                if self._looks_like_address(text):
                    return text

        return ""

    def _extract_phone_from_page(self, soup: BeautifulSoup) -> str:
        """Extract phone number from page content"""

        # Look for phone number patterns
        import re
        phone_pattern = r'(\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4})'

        text = soup.get_text()
        phone_match = re.search(phone_pattern, text)

        return phone_match.group(1) if phone_match else ""

    def _extract_email_from_page(self, soup: BeautifulSoup) -> str:
        """Extract email from page content"""

        import re
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'

        text = soup.get_text()
        email_match = re.search(email_pattern, text)

        return email_match.group(0) if email_match else ""

    def _extract_practice_areas_from_page(self, soup: BeautifulSoup) -> List[str]:
        """Extract practice areas from page content"""

        practice_areas = []

        # Common practice area keywords for PI firms
        pi_keywords = [
            "car accident", "auto accident", "motorcycle accident",
            "truck accident", "slip and fall", "medical malpractice",
            "wrongful death", "personal injury", "workers compensation",
            "premises liability", "product liability"
        ]

        text = soup.get_text().lower()

        for keyword in pi_keywords:
            if keyword in text:
                practice_areas.append(keyword.title())

        return practice_areas

    def _looks_like_address(self, text: str) -> bool:
        """Check if text looks like an address"""

        address_indicators = [
            "street", "st.", "avenue", "ave.", "road", "rd.", "blvd", "boulevard",
            "suite", "ste.", "floor", "unit"
        ]

        text_lower = text.lower()
        return any(indicator in text_lower for indicator in address_indicators)

    def _get_meta_description(self, soup: BeautifulSoup) -> str:
        """Get meta description from page"""

        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            return meta_desc.get('content', '')

        return ""

    def _deduplicate_results(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate results based on website URL and firm name"""

        seen_urls = set()
        seen_names = set()
        unique_results = []

        for result in results:
            url = result.get("website", "").lower()
            name = result.get("name", "").lower()

            # Skip if we've seen this URL or very similar name
            if url in seen_urls or name in seen_names:
                continue

            # Check for similar names (basic similarity)
            is_similar = False
            for seen_name in seen_names:
                if self._names_are_similar(name, seen_name):
                    is_similar = True
                    break

            if not is_similar:
                seen_urls.add(url)
                seen_names.add(name)
                unique_results.append(result)

        return unique_results

    def _names_are_similar(self, name1: str, name2: str) -> bool:
        """Check if two firm names are similar enough to be considered duplicates"""

        # Simple similarity check - remove common words and compare
        common_words = ["law", "firm", "attorney", "lawyer", "legal", "group", "pllc", "llc", "pc", "pa"]

        def clean_name(name):
            words = name.lower().split()
            return " ".join([word for word in words if word not in common_words])

        clean1 = clean_name(name1)
        clean2 = clean_name(name2)

        # If one name contains the other (after cleaning), consider them similar
        return clean1 in clean2 or clean2 in clean1