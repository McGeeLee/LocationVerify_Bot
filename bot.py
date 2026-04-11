import logging
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import (
    Application, CommandHandler, MessageHandler, 
    ContextTypes, filters
)
from config import BOT_TOKEN, ADMIN_IDS, DEFAULT_LOCATION
from database import Database
from utils import is_in_range, format_location_message, calculate_distance

# Version
__version__ = "2.0.0"

# Initialize database
db = Database()

# Set up logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

def is_admin(user_id: int) -> bool:
    """Check if the user is an admin"""
    return user_id in ADMIN_IDS

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command handler"""
    user = update.effective_user
    
    # Get global settings
    settings = db.get_global_location_settings()
    
    welcome_text = (
        f"👋 Hello {user.first_name}!\n\n"
        "🤖 I am a location verification bot\n\n"
        "📍 Main features:\n"
        "• Verify if your location is within a specified range\n"
        "\n"
    )
    
    welcome_text += (
        "📌 How to use:\n"
        "• Tap the button below to share your location\n"
    )
    
    # Create location share keyboard
    keyboard = [
        [KeyboardButton("📍 Share location", request_location=True)]
    ]
    reply_markup = ReplyKeyboardMarkup(
        keyboard, 
        resize_keyboard=True,
        one_time_keyboard=True
    )
    
    await update.message.reply_text(welcome_text, reply_markup=reply_markup)

async def check_location(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Request location verification"""
    settings = db.get_global_location_settings()
    
    if not settings:
        await update.message.reply_text(
            "❌ Location range has not been set. Please contact an admin to use the /setlocation command."
        )
        return
    
    keyboard = [
        [KeyboardButton("📍 Share location", request_location=True)]
    ]
    reply_markup = ReplyKeyboardMarkup(
        keyboard, 
        resize_keyboard=True,
        one_time_keyboard=True
    )
    
    await update.message.reply_text(
        "📍 Please share your location for verification.\n\n",
        reply_markup=reply_markup
    )

async def handle_location(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle user's shared location"""
    user = update.effective_user
    location = update.message.location
    
    # Get global location settings
    settings = db.get_global_location_settings()
    if not settings:
        await update.message.reply_text(
            "❌ Location range has not been set. Please contact an admin to use the /setlocation command."
        )
        return
    
    user_coords = (location.latitude, location.longitude)
    target_coords = (settings['latitude'], settings['longitude'])
    
    # Check if within range
    in_range = is_in_range(user_coords, target_coords, settings['radius'])
    distance = calculate_distance(user_coords, target_coords)
    
    # Save verification record
    db.save_user_check(
        user_id=user.id,
        username=user.username or user.first_name,
        latitude=location.latitude,
        longitude=location.longitude,
        is_in_range=in_range
    )
    
    # Send result
    message = format_location_message(
        location.latitude, 
        location.longitude, 
        in_range, 
        distance
    )
    
    # Add range info
    message += f"\n📏 Set range: {settings['radius']} meters"
    
    await update.message.reply_text(message)

async def set_location_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Set global location range command"""
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ You do not have permission to perform this action")
        return
    
    if len(context.args) != 3:
        help_text = (
            "📌 Set global location range\n\n"
            "Usage: /setlocation <latitude> <longitude> <radius(meters)>\n\n"
            "Example: /setlocation 40.7128 -74.0060 1000\n\n"
            "📍 This sets the verification range centered at the given coordinates with a radius of 1000 meters.\n"
            "⚠️ This setting applies to all users, regardless of which chat they use the bot in."
        )
        await update.message.reply_text(help_text)
        return
    
    try:
        latitude = float(context.args[0])
        longitude = float(context.args[1])
        radius = int(context.args[2])
        
        # Validate coordinate range
        if not (-90 <= latitude <= 90) or not (-180 <= longitude <= 180):
            await update.message.reply_text("❌ Invalid coordinate range\nLatitude: -90 to 90\nLongitude: -180 to 180")
            return
        
        if radius <= 0:
            await update.message.reply_text("❌ Radius must be a positive number")
            return
        
        if radius > 50000:  # Limit max radius to 50 km
            await update.message.reply_text("❌ Radius cannot exceed 50,000 meters (50 km)")
            return
        
        # Save global setting
        user = update.effective_user
        db.set_global_location_settings(
            latitude, longitude, radius, 
            user.id, 
            user.username or user.first_name
        )
        
        await update.message.reply_text(
            f"✅ Global location range set successfully!\n\n"
            f"📋 New verification area:\n"
            f"• Center: {latitude:.6f}, {longitude:.6f}\n"
            f"• Radius: {radius} meters\n\n"
            f"🌍 This setting applies to all users.\n"
            f"📍 All location verifications will be based on this range."
        )
        
    except ValueError:
        await update.message.reply_text("❌ Invalid parameter format. Please enter valid numbers.")

async def settings_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """View current global settings"""
    settings = db.get_global_location_settings()
    
    if not settings:
        message = (
            "📋 Current location settings:\n\n"
            "❌ No location range has been set.\n\n"
            "An admin can use the /setlocation command to set one.\n"
            "Example: /setlocation 40.7128 -74.0060 1000"
        )
    else:
        message = (
            "🌍 Global location settings:\n\n"
            f"• Center latitude: {settings['latitude']:.6f}\n"
            f"• Center longitude: {settings['longitude']:.6f}\n"
            f"• Radius: {settings['radius']} meters\n"
            f"• Set by: {settings['set_by_username'] or 'admin'}\n"
            f"• Last updated: {settings['updated_at'][:16] if settings['updated_at'] else 'Unknown'}\n\n"
            "📍 All user location verifications are based on this range."
        )
    
    await update.message.reply_text(message)

async def admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """View statistics"""
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ You do not have permission to perform this action")
        return
    
    settings = db.get_global_location_settings()
    stats = db.get_verification_stats()
    
    if not settings:
        await update.message.reply_text("❌ No location range has been set")
        return
    
    if stats['total_checks'] > 0:
        pass_rate = (stats['passed_checks'] / stats['total_checks']) * 100
    else:
        pass_rate = 0
    
    message = (
        "📊 Global verification statistics\n\n"
        f"📍 Current settings:\n"
        f"• Center: {settings['latitude']:.6f}, {settings['longitude']:.6f}\n"
        f"• Radius: {settings['radius']} meters\n\n"
        f"📈 Verification data:\n"
        f"• Total checks: {stats['total_checks']}\n"
        f"• Successful checks: {stats['passed_checks']}\n"
        f"• Success rate: {pass_rate:.1f}%\n"
        f"• Last 24 hours: {stats['recent_checks']} checks\n\n"
        f"🌍 Global scope – all users share the same settings."
    )
    
    await update.message.reply_text(message)

async def admin_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin help command"""
    if not is_admin(update.effective_user.id):
        return
    
    help_text = (
        "👨‍💼 Admin commands:\n\n"
        "• /setlocation <lat> <lon> <radius> - Set global location range\n"
        "• /settings - View current settings\n"
        "• /stats - View verification statistics\n"
        "• /adminhelp - Show this help message\n\n"
        "📍 Example:\n"
        "/setlocation 40.7128 -74.0060 500\n\n"
        "⚠️ Note: The global location range applies to all users, whether they use the bot in private chat or groups."
    )
    
    await update.message.reply_text(help_text)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text messages"""
    message_text = update.message.text
    
    if message_text == "📍 Share location":
        await check_location(update, context)
    else:
        await update.message.reply_text(
            "Please use /start to see available commands, or /check to start location verification."
        )

def main():
    """Start the bot"""
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("check", check_location))
    application.add_handler(CommandHandler("setlocation", set_location_command))
    application.add_handler(CommandHandler("settings", settings_command))
    application.add_handler(CommandHandler("stats", admin_stats))
    application.add_handler(CommandHandler("adminhelp", admin_help))
    application.add_handler(MessageHandler(filters.LOCATION, handle_location))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Start
    print("🤖 Global location verification bot has started (v2.0.0)...")
    application.run_polling()

if __name__ == '__main__':
    main()