"""
ClickSend API Client Module

A Python module for interacting with the ClickSend API.
Documentation: https://developers.clicksend.com/
"""

import sys
import time
from typing import Any, Dict, Generator, Optional

import requests
from requests.auth import HTTPBasicAuth


class ClickSend:
    """ClickSend API client for accessing ClickSend services."""

    BASE_URL = "https://rest.clicksend.com/v3"

    def __init__(
        self,
        username: str,
        api_key: str,
        max_retries: int = 5,
        initial_backoff: float = 1.0,
        request_delay: float = 0.1,
    ):
        """
        Initialize ClickSend API client.

        Args:
            username (str): Your ClickSend username
            api_key (str): Your ClickSend API key
            max_retries (int): Maximum number of retries for rate-limited requests (default: 5)
            initial_backoff (float): Initial backoff in seconds for exponential backoff (default: 1.0)
            request_delay (float): Delay between requests in seconds (default: 0.1)
        """
        self.username = username
        self.api_key = api_key
        self.auth = HTTPBasicAuth(self.username, self.api_key)
        self.session = requests.Session()
        self.session.auth = self.auth
        self.session.headers.update({"Content-Type": "application/json"})
        self.max_retries = max_retries
        self.initial_backoff = initial_backoff
        self.request_delay = request_delay
        self.last_request_time = 0

    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Make an HTTP request to the ClickSend API with retry logic for rate limiting.

        Args:
            method (str): HTTP method (GET, POST, PUT, DELETE)
            endpoint (str): API endpoint (without base URL)
            params (dict, optional): Query parameters
            json_data (dict, optional): JSON body data

        Returns:
            dict: Response JSON data

        Raises:
            requests.exceptions.HTTPError: If the request fails after retries
        """
        url = f"{self.BASE_URL}{endpoint}"
        backoff = self.initial_backoff

        for attempt in range(self.max_retries + 1):
            # Add delay between requests to be respectful of rate limits
            elapsed = time.time() - self.last_request_time
            if elapsed < self.request_delay:
                time.sleep(self.request_delay - elapsed)

            self.last_request_time = time.time()

            try:
                response = self.session.request(
                    method=method, url=url, params=params, json=json_data
                )

                # Handle rate limiting (429)
                if response.status_code == 429:
                    if attempt < self.max_retries:
                        # Check for Retry-After header
                        retry_after = response.headers.get("Retry-After")
                        if retry_after:
                            wait_time = float(retry_after)
                        else:
                            wait_time = backoff

                        print(
                            f"Rate limited (429). Retrying after {wait_time}s "
                            f"(attempt {attempt + 1}/{self.max_retries})...",
                            file=sys.stderr,
                        )
                        time.sleep(wait_time)
                        backoff *= 2  # Exponential backoff
                        continue
                    else:
                        # Final attempt failed
                        response.raise_for_status()

                response.raise_for_status()
                return response.json()

            except requests.exceptions.RequestException as e:
                if attempt < self.max_retries:
                    print(
                        f"Request failed: {e}. Retrying after {backoff}s "
                        f"(attempt {attempt + 1}/{self.max_retries})...",
                        file=sys.stderr,
                    )
                    time.sleep(backoff)
                    backoff *= 2
                else:
                    raise

    def get_list_contacts(
        self, list_id: int, page: int = 1, limit: int = 100
    ) -> Dict[str, Any]:
        """
        Retrieve contacts from a specific list.

        Args:
            list_id (int): The ID of the contact list
            page (int): Page number (default: 1)
            limit (int): Number of contacts per page (default: 100, max: 100)

        Returns:
            dict: Response containing contacts and pagination info
        """
        endpoint = f"/lists/{list_id}/contacts"
        params = {
            "page": page,
            "limit": min(limit, 100),  # ClickSend max is 100 per page
        }
        return self._make_request("GET", endpoint, params=params)

    def get_all_list_contacts(
        self, list_id: int, limit: int = 100
    ) -> Generator[Dict[str, Any], None, None]:
        """
        Paginated retrieval of all contacts for a given list.

        Args:
            list_id (int): The ID of the contact list
            limit (int): Number of contacts per page (default: 100, max: 100)

        Yields:
            dict: Individual contact objects
        """
        page = 1

        while True:
            response = self.get_list_contacts(list_id=list_id, page=page, limit=limit)

            # Extract contacts from response
            data = response.get("data", {})
            contacts = data.get("data", [])

            if not contacts:
                break

            for contact in contacts:
                yield contact

            print(f"  Page {page} - Fetched {len(contacts)} contacts", file=sys.stderr)

            # Check if there are more pages
            # If we got fewer contacts than requested, we're on the last page
            if len(contacts) < limit:
                break

            # Try to check pagination info from response
            pagination = data.get("pagination", response.get("pagination", {}))
            if pagination:
                current_page = pagination.get("page")
                total_pages = pagination.get("pages")
                if current_page and total_pages and current_page >= total_pages:
                    break
                print(
                    f"    Pagination info: page {current_page}/{total_pages}",
                    file=sys.stderr,
                )

            page += 1

    def get_lists(self, page: int = 1, limit: int = 100) -> Dict[str, Any]:
        """
        Retrieve contact lists.

        Args:
            page (int): Page number (default: 1)
            limit (int): Number of lists per page (default: 100, max: 100)

        Returns:
            dict: Response containing lists and pagination info
        """
        endpoint = "/lists"
        params = {
            "page": page,
            "limit": min(limit, 100),  # ClickSend max is 100 per page
        }
        return self._make_request("GET", endpoint, params=params)

    def get_all_lists(self, limit: int = 100) -> Generator[Dict[str, Any], None, None]:
        """
        Paginated retrieval of all contact lists.

        Args:
            limit (int): Number of lists per page (default: 100, max: 100)

        Yields:
            dict: Individual list objects
        """
        page = 1

        while True:
            response = self.get_lists(page=page, limit=limit)

            # Extract lists from response
            data = response.get("data", {})
            lists = data.get("data", [])

            if not lists:
                break

            for contact_list in lists:
                yield contact_list

            print(f"  Page {page} - Fetched {len(lists)} lists", file=sys.stderr)

            # Check if there are more pages
            # If we got fewer lists than requested, we're on the last page
            if len(lists) < limit:
                break

            # Try to check pagination info from response
            pagination = data.get("pagination", response.get("pagination", {}))
            if pagination:
                current_page = pagination.get("page")
                total_pages = pagination.get("pages")
                if current_page and total_pages and current_page >= total_pages:
                    break
                print(
                    f"    Pagination info: page {current_page}/{total_pages}",
                    file=sys.stderr,
                )

            page += 1

    def find_list_id(self, identifier: str) -> int:
        """
        Find a list ID by numeric ID or email ID.

        Args:
            identifier (str): Either a numeric list_id or list_email_id

        Returns:
            int: The numeric list_id

        Raises:
            ValueError: If the list cannot be found
        """
        # Try to parse as integer first
        try:
            return int(identifier)
        except ValueError:
            pass

        # Search for list by email_id
        for contact_list in self.get_all_lists():
            if contact_list.get("list_email_id") == identifier:
                return contact_list.get("list_id")

        raise ValueError(f"List not found with ID or email ID: {identifier}")

    def close(self):
        """Close the session."""
        self.session.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
