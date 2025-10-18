import os
import ffmpeg
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
import tempfile

BOT_TOKEN = os.getenv("BOT_TOKEN")  # مهم تحط المتغير في Railway

async def convert_to_voice(input_path: str, output_path: str):
    stream = ffmpeg.input(input_path)
    stream = ffmpeg.output(
        stream, output_path,
        **{"c:a": "libopus", "b:a": "64k", "ar": "48000", "ac": "1"}
    )
    ffmpeg.run(stream, overwrite_output=True, quiet=True)

async def handle_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    file = await message.document.get_file() if message.document else (
        await message.video.get_file() if message.video else (
            await message.audio.get_file() if message.audio else None
        )
    )
    if not file:
        await message.reply_text("ارسل لي مقطع فيديو أو صوت.")
        return

    tmp_dir = tempfile.mkdtemp()
    input_path = os.path.join(tmp_dir, "input")
    output_path = os.path.join(tmp_dir, "voice.ogg")
    await file.download_to_drive(input_path)

    await message.reply_text("جاري التحويل ...")
    await convert_to_voice(input_path, output_path)
    await message.reply_voice(voice=open(output_path, "rb"))

    try:
        os.remove(input_path)
        os.remove(output_path)
        os.rmdir(tmp_dir)
    except Exception:
        pass

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.VIDEO | filters.AUDIO | filters.Document.ALL, handle_media))
    app.run_polling()

if __name__ == "__main__":
    main()
