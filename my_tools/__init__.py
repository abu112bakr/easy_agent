from .l_clock import get_system_time  # ← imports the instance, not the class
from .clock import get_system_time_custom  # ← imports the function tool
from .l_ddg_tool import ddg_search
from .mail_tool import send_email
from .loogin_tool import login_and_get_token
from .show_task_tool import show_all_tasks # as get_all_tasks  # renamed for clarity
from .memory_tool import save_user_info, read_user_info  # ← import memory tools


all_tools = [get_system_time, get_system_time_custom, ddg_search, send_email, login_and_get_token, show_all_tasks, save_user_info, read_user_info]  # ← list of tool instances/functions