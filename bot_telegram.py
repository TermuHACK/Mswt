import asyncio
import psutil
import config
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

async def run_telegram():
    app = ApplicationBuilder().token(config.TELEGRAM_TOKEN).build()

    async def auth(update):
        return str(update.effective_user.id) == str(config.TELEGRAM_OWNER)

    async def stat(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not await auth(update): return await update.message.reply_text("⛔ Denied")
        await update.message.reply_text(f"CPU: {psutil.cpu_percent()}% | RAM: {psutil.virtual_memory().percent}%")

    async def sh(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not await auth(update): return await update.message.reply_text("⛔ Denied")
        cmd = " ".join(context.args)
        if not cmd: return await update.message.reply_text("Usage: /sh <cmd>")
        msg = await update.message.reply_text("⏳...")
        proc = await asyncio.create_subprocess_shell(cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
        stdout, _ = await proc.communicate()
        out = stdout.decode(errors="replace") or "Done."
        await msg.edit_text(f"```\n{out[:4000]}\n```", parse_mode="Markdown")

    app.add_handler(CommandHandler("stat", stat))
    app.add_handler(CommandHandler("sh", sh))

    if getattr(config, "TELEGRAM_WEBHOOK_URL", ""):
        print(f"[TG] Starting webhook at {config.TELEGRAM_WEBHOOK_URL}")
        await app.start()
        await app.bot.set_webhook(config.TELEGRAM_WEBHOOK_URL)
        await asyncio.Event().wait()  # вечный цикл
    else:
        print("[TG] Starting polling...")
        await app.run_polling()

