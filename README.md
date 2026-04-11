```markdown
# Location Verification Bot

A Telegram bot that checks whether a user's shared location falls within an administrator-defined range. All users share a single global verification area.

## Features

✅ **Global location verification** – Admin sets one verification range; all users use the same setting  
✅ **Real-time distance calculation** – Accurate distance from the user’s location to the verification center  
✅ **Detailed verification records** – Automatically stores all verification history  
✅ **Admin statistics** – View pass rates and historical data  
✅ **User-friendly interface** – Simple location sharing button  

## Tech Stack

- Python 3.8+
- python-telegram-bot 20.7
- geopy 2.3.0
- SQLite3 (built‑in database)

## Installation

### Configure the bot

Edit `config.py` and set your Telegram Bot Token and admin ID(s):

```python
# Configuration file
BOT_TOKEN = 'Your Telegram Bot Token'   # Get it from @BotFather
ADMIN_IDS = 'admin IDs'  # List of admin IDs – get them from @userinfobot
```

### Run the bot

```bash
python bot.py
```

## Usage

### Regular users

1. Send `/start` to begin using the bot  
2. Tap the **📍 Share location** button and share your real-time location  
3. The bot will automatically verify if your location is within the set range  

### Admin commands

Admins can use the following commands:

- `/setlocation <latitude> <longitude> <radius(meters)>` – Set the global verification range  
  - Example: `/setlocation 40.7128 -74.0060 1000`  
- `/settings` – View the current global location settings  
- `/stats` – View verification statistics  
  - Includes total checks, pass rate, and checks in the last 24 hours  
- `/adminhelp` – Show admin command help  

## Database

The bot uses an SQLite database (`bot_data.db`) to store:

1. **Global location settings** – The verification area set by the admin  
2. **User verification records** – All location verification history  

The database is created automatically on first run.

## Default settings

If no location range has been set when the bot starts, it will use the following default values:

- Latitude: 40.7128 (New York City)  
- Longitude: -74.0060  
- Radius: 1000 meters  

Admins can change these settings at any time using `/setlocation`.

## Notes

- Maximum allowed radius is 50 km  
- All users share the same location verification range  
- Only users listed in `ADMIN_IDS` can set the verification range  
- Verification results show the exact distance from the center point  

## Error handling

- Incorrect coordinate format triggers a detailed error message  
- If no range is set, users are prompted to contact an admin  
- Non‑admin users are denied access to admin commands  

## License

This project is licensed under the MIT License – see the [LICENSE](LICENSE) file for details.

## Changelog

### v2.0.0
- Full English translation of all bot messages and documentation
- Code comments and logs converted to English
- Version bumped from 1.0.0 to 2.0.0

### v1.0.0
- Initial release
- Global location verification
- Admin configuration and statistics
- User location sharing and verification
```