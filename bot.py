from telegram.ext import Application, MessageHandler, filters
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime
import os
import tempfile


print("Iniciando bot...")


scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

google_json = os.getenv("GOOGLE_CREDENTIALS")

with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
    f.write(google_json)
    temp_json = f.name

creds = ServiceAccountCredentials.from_json_keyfile_name(
    temp_json,
    scope
)
client = gspread.authorize(creds)


TOKEN = os.getenv("TELEGRAM_TOKEN")


sheet_name = os.getenv("SHEET_NAME")
sheet = client.open(sheet_name).sheet1


async def guardar(update, context):

    if not update.message or not update.message.text:
        return

    try:
        texto = update.message.text.strip()

        partes = texto.split()

        monto = float(partes[0])

        categoria = " ".join(partes[1:])

        fecha = datetime.now().strftime("%d/%m/%Y %H:%M")

        fila = [fecha, monto, categoria]

        sheet.append_row(fila)

        await update.message.reply_text("Guardado ✅")

    except Exception as e:
        print("ERROR:", e)
        await update.message.reply_text(
            "Formato inválido.\nEjemplo:\n-5000 comida"
        )

app = Application.builder().token(TOKEN).build()

app.add_handler(MessageHandler(filters.TEXT, guardar))

print("Bot funcionando...")

app.run_polling()