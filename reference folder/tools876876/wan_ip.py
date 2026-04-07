import urllib.request
import urllib.error
import json
from langchain.tools import tool


@tool
def wan_ip() -> str:
    """Retrieve WAN IP address with geolocation information, including country, region, city, latitude, longitude, ISP, and timezone. Note: doesn't retrieve private or local IP address."""
    try:
        response = urllib.request.urlopen("http://ip-api.com/json/", timeout=10)
        data = json.loads(response.read().decode("utf-8"))

        if data["status"] == "success":
            return (
                f"IP: {data['query']}\n"
                f"Country: {data['country']}\n"
                f"Region: {data['regionName']}\n"
                f"City: {data['city']}\n"
                f"Latitude: {data['lat']}\n"
                f"Longitude: {data['lon']}\n"
                f"ISP: {data['isp']}\n"
                f"Timezone: {data['timezone']}"
            )
        else:
            return f"Error: {data.get('message', 'Unknown error')}"
    except (urllib.error.URLError, json.JSONDecodeError, Exception) as e:
        return f"Error retrieving location info: {str(e)}"