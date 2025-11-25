from telegram import Update, InputFile
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
from db import init_db, save_messages, delete_user_messages, get_user_messages, export_user_messages_to_csv
from dotenv import load_dotenv
from functions import parse_expense
import os

load_dotenv()
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

init_db()

async def handel_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    text = update.message.text

    if text.lower() == "/delete":
        delete_user_messages(user_id)
        await update.message.reply_text("Your expenses are deleted.")
        return

    if text.lower() == "/list":
        rows = get_user_messages(user_id)
        if not rows:
            await update.message.reply_text("No expenses found.")
            return

        response = ""
        for item in rows:
            response += f"{item['category']} - {item['amount']} ({item['timestamp']})\n"

        await update.message.reply_text(response)
        return

    if text.lower() == "/export":
        file_path = export_user_messages_to_csv(user_id)

        with open(file_path, "rb") as f:
            await update.message.reply_document(
                InputFile(f, filename=f"user_{user_id}_expenses.csv")
            )
        return

    category, amount, error = parse_expense(text)
    if error:
        await update.message.reply_text(error)
        return

    save_messages(user_id, category, amount)
    await update.message.reply_text("Message Stored.")

app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(MessageHandler(filters.TEXT, handel_message))
app.run_polling()
