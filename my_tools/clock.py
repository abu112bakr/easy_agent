from datetime import datetime
from langchain_core.tools import tool

@tool
def get_system_time_custom() -> str:
    """Returns the current system date and time. using custom code""" #
    print("Using custom tool")
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")