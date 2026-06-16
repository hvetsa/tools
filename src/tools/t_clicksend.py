"""
ClickSend API Client Module

A Python module for interacting with the ClickSend API.
Documentation: https://developers.clicksend.com/
"""

import requests
from typing import Generator, Dict, Any, Optional
from requests.auth import HTTPBasicAuth


class ClickSend:
    """ClickSend API client for accessing ClickSend services."""
    
    BASE_URL = "https://api.clicksend.com/v3"
    
    def __init__(self, api_key: str):
        """
        Initialize ClickSend API client.
        
        Args:
            api_key (str): Your ClickSend API key
        """
        self.api_key = api_key
        self.auth = HTTPBasicAuth(self.api_key, "")
        self.session = requests.Session()
        self.session.auth = self.auth
        self.session.headers.update({
            "Content-Type": "application/json"
        })
    
    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Make an HTTP request to the ClickSend API.
        
        Args:
            method (str): HTTP method (GET, POST, PUT, DELETE)
            endpoint (str): API endpoint (without base URL)
            params (dict, optional): Query parameters
            json_data (dict, optional): JSON body data
            
        Returns:
            dict: Response JSON data
            
        Raises:
            requests.exceptions.HTTPError: If the request fails
        """
        url = f"{self.BASE_URL}{endpoint}"
        response = self.session.request(
            method=method,
            url=url,
            params=params,
            json=json_data
        )
        response.raise_for_status()
        return response.json()
    
    def get_list_contacts(
        self,
        list_id: int,
        page: int = 1,
        limit: int = 100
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
            "limit": min(limit, 100)  # ClickSend max is 100 per page
        }
        return self._make_request("GET", endpoint, params=params)
    
    def get_all_list_contacts(
        self,
        list_id: int,
        limit: int = 100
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
            response = self.get_list_contacts(
                list_id=list_id,
                page=page,
                limit=limit
            )
            
            # Extract contacts from response
            data = response.get("data", {})
            contacts = data.get("data", [])
            
            if not contacts:
                break
            
            for contact in contacts:
                yield contact
            
            # Check if there are more pages
            pagination = data.get("pagination", {})
            if pagination.get("page") >= pagination.get("pages", 1):
                break
            
            page += 1
    
    def close(self):
        """Close the session."""
        self.session.close()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
