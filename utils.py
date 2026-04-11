from geopy.distance import geodesic
from typing import Tuple

def calculate_distance(point1: Tuple[float, float], point2: Tuple[float, float]) -> float:
    """Calculate the distance between two points in meters"""
    return geodesic(point1, point2).meters

def is_in_range(user_location: Tuple[float, float], 
                target_location: Tuple[float, float], 
                radius: float) -> bool:
    """Check if the user's location is within the target range"""
    distance = calculate_distance(user_location, target_location)
    return distance <= radius

def format_location_message(latitude: float, longitude: float, is_in_range: bool, distance: float = None) -> str:
    """Format the location verification result message"""
    status = "✅ Within range" if is_in_range else "❌ Out of range"
    message = f"📍 Location verification result:\n\n"
    message += f"• Latitude: {latitude:.6f}\n"
    message += f"• Longitude: {longitude:.6f}\n"
    message += f"• Status: {status}\n"
    
    if distance is not None:
        message += f"• Distance from center: {distance:.2f} meters\n"
    
    return message