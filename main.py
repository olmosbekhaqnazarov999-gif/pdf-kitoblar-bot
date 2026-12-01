import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder

# --- 1. SOZLAMALAR ---
BOT_TOKEN = "9147493797:AAHFfX-DDn7wmHvMs88FdWHT-vo2ubY-s3U" 

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# --- 2. TILLAR VA TARJIMALAR BAZASI ---
LANGS = {
    "uz": "🇺🇿 O'zbekcha",
    "ru": "🇷🇺 Русский",
    "en": "🇬🇧 English",
    "tr": "🇹🇷 Türkçe"
}

TRANSLATIONS = {
    "uz": {
        "welcome": "Salom! 🌍 Dunyo dasturlash kutubxonasiga xush kelibsiz!\n\nIltimos, qulay tilni tanlang:",
        "menu": "Asosiy menyu. Kerakli bo'limni tanlang:",
        "lang_changed": "✅ Til muvaffaqiyatli o'zgartirildi!",
        "choose_lang": "Iltimos, tilni tanlang:",
        "books_in_cat": "Ushbu yo'nalishdagi kitoblar:",
        "back": "⬅️ Orqaga",
        "change_lang": "🌐 Tilni o'zgartirish",
        "error_pdf": "Kechirasiz, PDF fayl topilmadi. Iltimos, keyinroq urinib ko'ring."
    },
    "ru": {
        "welcome": "Привет! 🌍 Добро пожаловать во Всемирную библиотеку программирования!\n\nПожалуйста, выберите удобный язык:",
        "menu": "Главное меню. Выберите нужный раздел:",
        "lang_changed": "✅ Язык успешно изменен!",
        "choose_lang": "Пожалуйста, выберите язык:",
        "books_in_cat": "Книги в этом направлении:",
        "back": "⬅️ Назад",
        "change_lang": "🌐 Изменить язык",
        "error_pdf": "Извините, PDF-файл не найден. Пожалуйста, попробуйте позже."
    },
    "en": {
        "welcome": "Hello! 🌍 Welcome to the World Programming Library!\n\nPlease choose a comfortable language:",
        "menu": "Main menu. Choose the section you need:",
        "lang_changed": "✅ Language successfully changed!",
        "choose_lang": "Please choose a language:",
        "books_in_cat": "Books in this category:",
        "back": "⬅️ Back",
        "change_lang": "🌐 Change Language",
        "error_pdf": "Sorry, the PDF file was not found. Please try again later."
    },
    "tr": {
        "welcome": "Merhaba! 🌍 Dünya Programlama Kütüphanesine hoş geldiniz!\n\nLütfen rahat bir dil seçin:",
        "menu": "Ana menü. İhtiyacınız olan bölümü seçin:",
        "lang_changed": "✅ Dil başarıyla değiştirildi!",
        "choose_lang": "Lütfen bir dil seçin:",
        "books_in_cat": "Bu kategorideki kitaplar:",
        "back": "⬅️ Geri",
        "change_lang": "🌐 Dili Değiştir",
        "error_pdf": "Üzgünüz, PDF dosyası bulunamadı. Lütfen daha sonra tekrar deneyin."
    }
}

user_langs = {}

def get_text(user_id, key):
    lang = user_langs.get(user_id, "en")
    return TRANSLATIONS[lang].get(key, TRANSLATIONS["en"].get(key, key))

# --- 3. KLAVIATURALAR ---
async def get_lang_menu():
    builder = InlineKeyboardBuilder()
    for code, name in LANGS.items():
        builder.button(text=name, callback_data=f"set_lang_{code}")
    builder.adjust(2)
    return builder.as_markup()

async def get_main_menu(user_id):
    builder = InlineKeyboardBuilder()
    lang = user_langs.get(user_id, "en")
    builder.button(text="🐍 Python", callback_data="cat_python")
    builder.button(text="☕ Java", callback_data="cat_java")
    builder.button(text="🌐 Web (HTML/CSS/JS)", callback_data="cat_web")
    builder.row(InlineKeyboardButton(text=TRANSLATIONS[lang]["change_lang"], callback_data="change_lang"))
    builder.adjust(2)
    return builder.as_markup()

# --- 4. HANDLERLAR ---
@dp.message(CommandStart())
async def start_command(message: Message):
    tg_lang = message.from_user.language_code
    if tg_lang in LANGS:
        user_langs[message.from_user.id] = tg_lang
    else:
        user_langs[message.from_user.id] = "en"
        
    await message.answer(
        text=get_text(message.from_user.id, "welcome"),
        reply_markup=await get_lang_menu()
    )

@dp.callback_query(F.data.startswith("set_lang_"))
async def set_lang(callback: CallbackQuery):
    new_lang = callback.data.split("_")[-1]
    user_langs[callback.from_user.id] = new_lang
    await callback.message.delete()
    await callback.message.answer(get_text(callback.from_user.id, "lang_changed"))
    await callback.message.answer(
        text=get_text(callback.from_user.id, "menu"),
        reply_markup=await get_main_menu(callback.from_user.id)
    )
    await callback.answer()

@dp.callback_query(F.data == "change_lang")
async def change_lang(callback: CallbackQuery):
    await callback.message.edit_text(
        text=get_text(callback.from_user.id, "choose_lang"),
        reply_markup=await get_lang_menu()
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("cat_"))
async def category_selected(callback: CallbackQuery):
    cat_name = callback.data.split("_")[1].capitalize()
    builder = InlineKeyboardBuilder()
    
    # Kategoriyaga qarab kitoblar (Hozircha 1 tadan namuna)
    if cat_name.lower() == "python":
        builder.button(text="📘 Python asoslari", callback_data="get_pdf_python")
    elif cat_name.lower() == "java":
        builder.button(text="📙 Java dasturlash", callback_data="get_pdf_java")
    elif cat_name.lower() == "web":
        builder.button(text="📗 HTML & CSS", callback_data="get_pdf_web")
        
    builder.row(InlineKeyboardButton(text=get_text(callback.from_user.id, "back"), callback_data="back_to_menu"))
    
    await callback.message.edit_text(
        text=f"<b>{get_text(callback.from_user.id, 'books_in_cat')}</b>\nYo'nalish: {cat_name}",
        reply_markup=builder.as_markup()
    )
    await callback.answer()

@dp.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: CallbackQuery):
    await callback.message.edit_text(
        text=get_text(callback.from_user.id, "menu"),
        reply_markup=await get_main_menu(callback.from_user.id)
    )
    await callback.answer()

# --- 5. PDF YUBORISH QISMI ---
@dp.callback_query(F.data.startswith("get_pdf_"))
async def get_pdf(callback: CallbackQuery):
    book_type = callback.data.split("_")[-1]
    
    # PDF fayllarni nomlash (Siz ularni shu nomda papkaga tashlashingiz kerak)
    if book_type == "python":
        file_path = "python_kitob.pdf" 
    elif book_type == "java":
        file_path = "java_kitob.pdf"
    elif book_type == "web":
        file_path = "web_kitob.pdf"
    else:
        file_path = "python_kitob.pdf"

    try:
        # PDF faylni yuborish
        pdf_file = FSInputFile(file_path)
        await callback.message.answer_document(
            document=pdf_file,
            caption="Mana sizga kitob! O'qishda omad! 📚"
        )
        await callback.answer()
    except Exception as e:
        logging.error(f"Fayl yuborishda xatolik: {e}")
        await callback.message.answer(get_text(callback.from_user.id, "error_pdf"))
        await callback.answer()

# --- 6. ISHGA TUSHIRISH ---
async def main():
    print("🚀 Global Kitoblar Boti ishga tushdi...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot to'xtatildi.")