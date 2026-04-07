from datetime import datetime
import pytz
import subprocess
from langchain.tools import tool


@tool
def clock(timezone: str = None, format_24h: bool = False) -> str:
    """Get current date and time with timezone detection
    
    Args:
        timezone: Timezone (e.g., 'UTC', 'US/Eastern'). If not provided, uses system timezone
        format_24h: Use 24-hour format. Default is 12-hour AM/PM
    """
    try:
        # Determine timezone
        timezone_str = "Asia/Dhaka"  # Default fallback
        
        if timezone:
            timezone_str = timezone
        else:
            # Auto-detect system timezone
            try:
                # Try to get IANA timezone from /etc/timezone
                result = subprocess.run(["cat", "/etc/timezone"], capture_output=True, text=True, timeout=5)
                if result.stdout:
                    tz_candidate = result.stdout.strip()
                    # Reject UTC offsets like "+06", keep only valid IANA timezone names
                    if tz_candidate and not tz_candidate.startswith(('+', '-')):
                        timezone_str = tz_candidate
            except:
                pass
        
        # Determine time format
        time_format = "%H:%M:%S" if format_24h else "%I:%M:%S %p"
        
        tz = pytz.timezone(timezone_str)
        now = datetime.now(tz)
        
        return (
            f"Date: {now.strftime('%Y-%m-%d')}\n"
            f"Time: {now.strftime(time_format)}\n"
            f"Timezone: {timezone_str}\n"
            f"Day: {now.strftime('%A')}"
        )
    except Exception as e:
        return f"Error retrieving time: {str(e)}"