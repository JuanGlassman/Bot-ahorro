from telegram.ext import Application, MessageHandler, filters
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

print("Iniciando bot...")

scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

# Google Sheets
creds = ServiceAccountCredentials.from_json_keyfile_name(
    "credenciales.json",
    scope
)

client = gspread.authorize(creds)

# Variables de entorno
TOKEN = os.getenv("TELEGRAM_TOKEN")
sheet_name = os.getenv("SHEET_NAME")

print("Sheet:", sheet_name)
print("Token cargado:", TOKEN is not None)

sheet = client.open(sheet_name).sheet1

async def guardar(update, context):

    if not update.message or not update.message.text:
        return

    try:
        texto = update.message.text.strip()

        partes = texto.split()

        if len(partes) < 2:
            await update.message.reply_text(
                "Formato: monto categoria\nEjemplo:\n6350 mesita"
            )
            return

        monto = float(partes[0].replace(",", "."))

        categoria = " ".join(partes[1:])

        fecha = datetime.now().strftime("%d/%m/%Y %H:%M")

        fila = [fecha, monto, categoria]

        sheet.append_row(fila)

        await update.message.reply_text("Guardado ✅")

    except Exception as e:
        print("ERROR:", e)

        await update.message.reply_text(
            f"Error al guardar:\n{e}"
        )

app = Application.builder().token(TOKEN).build()

app.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, guardar)
)

print("Bot funcionando...")

app.run_polling()