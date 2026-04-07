from datetime import datetime
from langchain_core.tools import BaseTool

class SystemTimeTool(BaseTool):
    name: str = "get_system_time"
    description: str = "Returns the current system date and time using langchain community code."
    

    def _run(self, *args, **kwargs) -> str:
        print("Using lanchain community tool")
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

get_system_time = SystemTimeTool()