import logging
import requests
import base64
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TELEGRAM_TOKEN = "8637839439:AAGupxhmMOecJiI5fP3Qow4oe1U8C2mpg1Y"
GROQ_API_KEY = "اینجا کلید جدید Groq رو بذار"

logging.basicConfig(level=logging.INFO)

def build_search_links(product_name):
    encoded = requests.utils.quote(product_name)
    return {
        "Amazon": f"https://www.amazon.com/s?k={encoded}",
        "AliExpress": f"https://www.aliexpress.com/wholesale?SearchText={encoded}",
        "eBay": f"https://www.ebay.com/sch/i.html?_nkw={encoded}",
        "Walmart": f"https://www.walmart.com/search?q={encoded}",
        "Etsy": f"https://www.etsy.com/search?q={encoded}",
        "Temu": f"https://www.temu.com/search_result.html?search_key={encoded}",
        "Shein": f"https://www.shein.com/catalog/search.html?q={encoded}",
        "Google Shopping": f"https://www.google.com/search?tbm=shop&q={encoded}",
    }

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "سلام! من ShopBot هستم\n\n"
        "عکس محصول بفرست یا اسمش رو به انگلیسی بنویس!"
    )

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("دارم آنالیز می‌کنم...")
    photo = update.message.photo[-1]
    file = await context.bot.get_file(photo.file_id)
    img_response = requests.get(file.file_path)
    img_base64 = base64.b64encode(img_response.content).decode("utf-8")

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "meta-llama/llama-4-scout-17b-16e-instruct",
        "messages": [{
            "role": "user",
            "content": [
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{img_base64}"
                    }
                },
                {
                    "type": "text",
                    "text": "What product is this? Give only the product name in English, nothing else."
                }
            ]
        }],
        "max_tokens": 100
    }

    try:
        res = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload, timeout=15)
        product_name = res.json()["choices"][0]["message"]["content"].strip()
        print(f"Product found: {product_name}")
    except Exception as e:
        print(f"Groq error: {e}")
        print(f"Response: {res.text}")
        await update.message.reply_text("نشد! عکس واضح‌تر بفرست.")
        return

    links = build_search_links(product_name)
    msg = f"محصول: {product_name}\n\n"
    for site, url in links.items():
        msg += f"{site}:\n{url}\n\n"
    await update.message.reply_text(msg)

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    product_name = update.message.text.strip()
    if len(product_name) < 3:
        await update.message.reply_text("اسم محصول خیلی کوتاهه!")
        return
    links = build_search_links(product_name)
    msg = f"جستجو برای: {product_name}\n\n"
    for site, url in links.items():
        msg += f"{site}:\n{url}\n\n"
    await update.message.reply_text(msg)

def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    print("ربات شروع کرد!")
    app.run_polling()

main()
