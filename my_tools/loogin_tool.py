import requests
import os
from langchain_core.tools import tool
from dotenv import load_dotenv
from . import token_store  # 👈 import the shared module from the same package


load_dotenv()

# Global variable to store the token
auth_token = None

@tool
def login_and_get_token() -> str:
    """Logs into the API using credentials from environment variables and retrieves a JWT auth token. 
    The token is saved globally for use in subsequent API calls."""
    
    global auth_token
    
    username = os.getenv("API_USERNAME")
    password = os.getenv("API_PASSWORD")
    base_url = os.getenv("API_BASE_URL", "http://localhost:8080")
    
    if not username or not password:
        return "Error: API_USERNAME or API_PASSWORD not found in environment variables."
    
    payload = {
        "username": username,
        "password": password
    }
    
    headers = {
        "accept": "*/*",
        "Content-Type": "application/json"
    }
    
    response = requests.post(
        f"{base_url}/loogin",   # keeping your endpoint name
        json=payload,
        headers=headers
    )
    
    response.raise_for_status()  # raises error for 4xx/5xx
    
    token = response.text.strip()  # JWT returned as plain text
    auth_token = token             # save to global variable
    token_store.auth_token = token  # also save to shared module for cross-tool access
    

    # ✅ Print the full token to console
    print("=" * 60)
    print("🔑 JWT Token received:")
    print(token)
    print("=" * 60)
    
    return f"Login successful. Token saved: {token[:20]}..."  # partial for safety


# How to use saved token in other tools:
# from your_tools_file import auth_token   # import the global

# @tool
# def call_protected_endpoint() -> str:
#     """Calls a protected API endpoint using the saved JWT token."""

#     if not auth_token:
#         return "Error: No token found. Please run login_and_get_token first."

#     headers = {
#         "Authorization": f"Bearer {auth_token}",
#         "Content-Type": "application/json"
#     }

#     response = requests.get(
#         "http://localhost:8080/some-protected-route",
#         headers=headers
#     )

#     response.raise_for_status()
#     return response.json()