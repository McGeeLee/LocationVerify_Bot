import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
ADMIN_IDS = list(map(int, os.getenv('ADMIN_IDS', '').split(','))) if os.getenv('ADMIN_IDS') else []

# Default location range (latitude, longitude, radius in meters)
DEFAULT_LOCATION = {
    'latitude': 34.78083,  # Example: Zhengzhou (or as originally set)
    'longitude': 113.81944,
    'radius': 1000  # 1 km
}