import requests
import os
from langchain_core.tools import tool
from dotenv import load_dotenv
from . import token_store  # 👈 import the shared module from the same package
from . import login_and_get_token

load_dotenv()

#Requires the user to be logged in first 
#    so that the auth token is available.
@tool
def show_all_tasks() -> str:
    """Fetches all tasks from the API.  Returns a list of all tasks with their 
    details including taskId, name, description, status, and creator."""

    global auth_token
    print("I am inside get_all_tasks tool. Checking for auth token...")
    print(token_store.auth_token)  
    # Check if token exists before making the call
    if not token_store.auth_token:
        print("⚠️  No token found. Logging in automatically...")
        login_and_get_token.invoke({})   # 👈 triggers the login tool directly
        #return "Error: No auth token found. Please run login_and_get_token first."

    base_url = os.getenv("API_BASE_URL", "http://localhost:8080")

    headers = {
        "accept": "*/*",
        "Authorization": f"Bearer {token_store.auth_token}"   # 👈 uses the saved token
    }

    response = requests.get(
        f"{base_url}/task",
        headers=headers
    )

    response.raise_for_status()

    tasks = response.json()   # response is a JSON array

    # Print to console for debugging
    print("=" * 60)
    print(f"📋 Total tasks fetched: {len(tasks)}")
    print("=" * 60)
    for task in tasks:
        print(f"  [{task['taskId']}] {task['taskName']} — {task['taskStatus']} (by {task['createdBy']})")
    print("=" * 60)

    return str(tasks)   # return full list back to the agent

