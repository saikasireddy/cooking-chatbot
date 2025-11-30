"""
HTTP client for communicating with the FastAPI backend.
Handles authentication, profile management, pantry management, and meal planning.
"""

import os
import requests
from typing import List, Dict, Optional, Any
from datetime import datetime


API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")


class APIClient:
    """Client for FastAPI backend communication."""

    def __init__(self, token: Optional[str] = None):
        """
        Initialize API client.

        Args:
            token: Optional JWT token for authentication
        """
        self.token = token
        self.base_url = API_BASE_URL

    def set_token(self, token: str):
        """Set authentication token."""
        self.token = token

    def get_headers(self) -> Dict[str, str]:
        """Get HTTP headers with authentication."""
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _handle_error(self, response: requests.Response) -> Dict[str, Any]:
        """
        Handle API errors gracefully.

        Args:
            response: HTTP response object

        Returns:
            Dictionary with error information
        """
        try:
            return response.json()
        except:
            return {"detail": f"HTTP {response.status_code}: {response.text}"}

    # ===== Authentication =====

    def register(self, email: str, password: str, full_name: str) -> Dict[str, Any]:
        """
        Register a new user.

        Args:
            email: User email
            password: User password
            full_name: User's full name

        Returns:
            User info or error dictionary
        """
        url = f"{self.base_url}/auth/register"
        data = {
            "email": email,
            "password": password,
            "full_name": full_name
        }

        response = requests.post(url, json=data)

        if response.status_code == 201:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": self._handle_error(response)}

    def login(self, email: str, password: str) -> Dict[str, Any]:
        """
        Login user and get JWT token.

        Args:
            email: User email
            password: User password

        Returns:
            Token info or error dictionary
        """
        url = f"{self.base_url}/auth/login"
        data = {
            "username": email,
            "password": password
        }

        response = requests.post(url, data=data)

        if response.status_code == 200:
            result = response.json()
            self.token = result.get("access_token")
            return {"success": True, "data": result}
        else:
            return {"success": False, "error": self._handle_error(response)}

    def get_current_user(self) -> Dict[str, Any]:
        """
        Get current authenticated user info.

        Returns:
            User info or error dictionary
        """
        url = f"{self.base_url}/auth/me"
        response = requests.get(url, headers=self.get_headers())

        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": self._handle_error(response)}

    # ===== Profile Management =====

    def get_profile(self) -> Dict[str, Any]:
        """
        Get user's profile.

        Returns:
            Profile data or error dictionary
        """
        url = f"{self.base_url}/profile"
        response = requests.get(url, headers=self.get_headers())

        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": self._handle_error(response)}

    def update_profile(self, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update user's profile.

        Args:
            profile_data: Profile fields to update

        Returns:
            Updated profile or error dictionary
        """
        url = f"{self.base_url}/profile"
        response = requests.put(url, json=profile_data, headers=self.get_headers())

        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": self._handle_error(response)}

    def calculate_targets(
        self,
        age: int,
        sex: str,
        height_cm: float,
        weight_kg: float,
        activity_level: str,
        goal: str
    ) -> Dict[str, Any]:
        """
        Calculate recommended calorie targets.

        Args:
            age: Age in years
            sex: 'M' or 'F'
            height_cm: Height in centimeters
            weight_kg: Weight in kilograms
            activity_level: 'low', 'moderate', or 'high'
            goal: 'lose', 'maintain', or 'gain'

        Returns:
            Calculated targets or error dictionary
        """
        url = f"{self.base_url}/profile/calculate-targets"
        params = {
            "age": age,
            "sex": sex,
            "height_cm": height_cm,
            "weight_kg": weight_kg,
            "activity_level": activity_level,
            "goal": goal
        }

        response = requests.post(url, params=params, headers=self.get_headers())

        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": self._handle_error(response)}

    # ===== Pantry Management =====

    def get_pantry(self) -> Dict[str, Any]:
        """
        Get user's pantry items.

        Returns:
            List of pantry items or error dictionary
        """
        url = f"{self.base_url}/pantry"
        response = requests.get(url, headers=self.get_headers())

        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": self._handle_error(response)}

    def add_pantry_item(self, ingredient: str, quantity: float, unit: str) -> Dict[str, Any]:
        """
        Add a single item to pantry.

        Args:
            ingredient: Ingredient name
            quantity: Quantity
            unit: Unit (g, ml, pieces, etc.)

        Returns:
            Created item or error dictionary
        """
        url = f"{self.base_url}/pantry"
        data = {
            "ingredient": ingredient,
            "quantity": quantity,
            "unit": unit
        }

        response = requests.post(url, json=data, headers=self.get_headers())

        if response.status_code == 201:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": self._handle_error(response)}

    def bulk_add_pantry_items(self, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Add multiple items to pantry.

        Args:
            items: List of items with ingredient, quantity, unit

        Returns:
            Created items or error dictionary
        """
        url = f"{self.base_url}/pantry/bulk"
        response = requests.post(url, json=items, headers=self.get_headers())

        if response.status_code == 201:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": self._handle_error(response)}

    def delete_pantry_item(self, item_id: int) -> Dict[str, Any]:
        """
        Delete a pantry item.

        Args:
            item_id: Item ID

        Returns:
            Success status or error dictionary
        """
        url = f"{self.base_url}/pantry/{item_id}"
        response = requests.delete(url, headers=self.get_headers())

        if response.status_code == 204:
            return {"success": True, "message": "Item deleted"}
        else:
            return {"success": False, "error": self._handle_error(response)}

    def clear_pantry(self) -> Dict[str, Any]:
        """
        Clear all pantry items.

        Returns:
            Success status or error dictionary
        """
        url = f"{self.base_url}/pantry"
        response = requests.delete(url, headers=self.get_headers())

        if response.status_code == 204:
            return {"success": True, "message": "Pantry cleared"}
        else:
            return {"success": False, "error": self._handle_error(response)}

    # ===== Meal Planning =====

    def create_meal_plan(
        self,
        mode: str = "hybrid",
        strict_pantry: bool = True,
        days: int = 1,
        meals: Optional[List[str]] = None,
        delta_calories: float = 50.0
    ) -> Dict[str, Any]:
        """
        Create a meal plan.

        Args:
            mode: 'greedy', 'hybrid', or 'llm_only'
            strict_pantry: Use only pantry ingredients
            days: Number of days
            meals: List of meals to plan (breakfast, lunch, dinner)
            delta_calories: Calorie tolerance

        Returns:
            Meal plan or error dictionary
        """
        url = f"{self.base_url}/planning/plan"
        data = {
            "mode": mode,
            "strict_pantry": strict_pantry,
            "days": days,
            "meals": meals or ["breakfast", "lunch", "dinner"],
            "delta_calories": delta_calories
        }

        response = requests.post(url, json=data, headers=self.get_headers())

        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": self._handle_error(response)}

    def get_plan_history(self, limit: int = 10) -> Dict[str, Any]:
        """
        Get user's meal plan history.

        Args:
            limit: Maximum number of plans to retrieve

        Returns:
            List of meal plans or error dictionary
        """
        url = f"{self.base_url}/planning/history"
        params = {"limit": limit}
        response = requests.get(url, params=params, headers=self.get_headers())

        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": self._handle_error(response)}

    def delete_plan_history(self) -> Dict[str, Any]:
        """
        Delete all meal plan history for the current user.

        Returns:
            Success status or error dictionary
        """
        url = f"{self.base_url}/planning/history"
        response = requests.delete(url, headers=self.get_headers())

        if response.status_code == 204:
            return {"success": True, "message": "All meal plan history deleted"}
        else:
            return {"success": False, "error": self._handle_error(response)}


# Global client instance
_client = None


def get_client(token: Optional[str] = None) -> APIClient:
    """Get or create API client instance."""
    global _client
    if _client is None:
        _client = APIClient(token=token)
    elif token:
        _client.set_token(token)
    return _client
