import os
import subprocess
import instaloader
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🙏 Welcome! Send me a YouTube or Instagram link to download.")

async def handle_youtube(url: str, update: Update):
    await update.message.reply_text("⏳ Downloading from YouTube...")
    try:
        output_file = "video.mp4"
        cmd = ["yt-dlp", "-f", "best[ext=mp4]", "-o", output_file, url]
        subprocess.run(cmd, check=True)
        with open(output_file, "rb") as f:
            await update.message.reply_video(f)
        os.remove(output_file)
    except Exception as e:
        await update.message.reply_text(f"❌ YouTube download failed: {e}")

async def handle_instagram(url: str, update: Update):
    await update.message.reply_text("⏳ Downloading from Instagram...")
    try:
        loader = instaloader.Instaloader(dirname_pattern="downloads", save_metadata=False)
        shortcode = url.split("/")[-2]
        post = instaloader.Post.from_shortcode(loader.context, shortcode)
        os.makedirs("downloads", exist_ok=True)
        loader.download_post(post, target="downloads")
        files = os.listdir("downloads")
        files = [f for f in files if post.shortcode in f]
        if not files:
            raise Exception("File not found after download.")
        filepath = os.path.join("downloads", files[0])
        if post.is_video:
            with open(filepath, "rb") as f:
                await update.message.reply_video(f)
        else:
            with open(filepath, "rb") as f:
                await update.message.reply_photo(f)
        for f in files:
            os.remove(os.path.join("downloads", f))
    except Exception as e:
        await update.message.reply_text(f"❌ Instagram download failed: {e}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if "youtube.com" in text or "youtu.be" in text:
        await handle_youtube(text, update)
    elif "instagram.com" in text:
        await handle_instagram(text, update)
    else:
        await update.message.reply_text("⚠️ Please send a valid YouTube or Instagram link.")

def main():
    if not TOKEN:
        print("❌ ERROR: Telegram Bot TOKEN not found. Set environment variable TOKEN.")
        return
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("🤖 Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
