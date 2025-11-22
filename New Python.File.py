import os 
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ConversationHandler
from telegram.error import Forbidden

# 1. Konfiguratsiya
# Lokal sinov uchun avval to'g'ridan-to'g'ri o'rnatamiz, keyin muhit o'zgaruvchisidan o'qishga harakat qilamiz.
LOKAL_TOKEN = '8173532924:AAEW4sokM1etkUqQwEOP3qyfM-vaWoKzhmY'

TOKEN = os.environ.get('TOKEN', LOKAL_TOKEN) 

# Admin ID (Sizning ID raqamingiz)
ADMIN_CHAT_ID = [786753441] 

# 2. Kurslar Ma'lumoti
KURSLAR = {
    "pazandachilik": {
        "title": "🍳 Pazandachilik",
        "duration": "1 oylik tezkor",
        "type": "soha",
        "callback": "kurs_pazandachilik"
    },
    "karving": {
        "title": "🥕 Karving",
        "duration": "1 oylik tezkor",
        "type": "soha",
        "callback": "kurs_karving"
    },
    "elita_parda": {
        "title": "🪟 Elita Parda",
        "duration": "1 oylik tezkor",
        "type": "soha",
        "callback": "kurs_elita_parda"
    },
    "chevarchilik": {
        "title": "🧵 Chevarchilik",
        "duration": "2 oylik tezkor",
        "type": "soha",
        "callback": "kurs_chevarchilik"
    },
    "uy_hamshirasi": {
        "title": "🏥 Uy Hamshirasi",
        "duration": "2 oylik tezkor",
        "type": "soha",
        "callback": "kurs_uy_hamshirasi"
    },
    "massaj": {
        "title": "💆 Professional Massaj",
        "duration": "1 oylik tezkor",
        "type": "soha",
        "callback": "kurs_massaj"
    },
    "sartarosh": {
        "title": "💇‍♀️ Ayollar Sartaroshi",
        "duration": "1 oylik tezkor",
        "type": "soha",
        "callback": "kurs_sartarosh"
    },
    "kompyuter": {
        "title": "💻 Kompyuter Savodxonligi",
        "duration": "1 oylik tezkor",
        "type": "soha",
        "callback": "kurs_kompyuter"
    },
    "buxgalteriya": {
        "title": "📊 Buxgalteriya 1C",
        "duration": "2 oy",
        "type": "soha",
        "callback": "kurs_buxgalteriya"
    },
    # FANLAR
    "ingliz": {"title": "🇬🇧 Ingliz tili", "type": "fan", "callback": "kurs_ingliz"},
    "rus": {"title": "🇷🇺 Rus tili", "type": "fan", "callback": "kurs_rus"},
    "turk": {"title": "🇹🇷 Turk tili", "type": "fan", "callback": "kurs_turk"},
    "koreys": {"title": "🇰🇷 Koreys tili", "type": "fan", "callback": "kurs_koreys"},
    "biokimyo": {"title": "🧪 Biologiya / Kimyo", "type": "fan", "callback": "kurs_biokimyo"},
    "onatili": {"title": "📖 Ona tili / Adabiyot", "type": "fan", "callback": "kurs_onatili"},
    "matematika": {"title": "🧮 Matematika", "type": "fan", "callback": "kurs_matematika"},
}


# 3. Loglashni Sozlash
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# 4. Ro'yxatdan O'tish Bosqichlari 
(KURS_TANLASH, ISM, FAMILYA, TEL_NOMER, TASDIQLASH) = range(5)

# 5. Yordamchi Funksiyalar (Markup va Matn)

START_TEXT = """👋 Assalomu alaykum!

😊 **“Elegant” O‘quv Markazi** botiga xush kelibsiz!

Biz sizga o‘quv markazimiz haqida to‘liq va ishonchli ma’lumot beramiz. Quyidagi menyudan kerakli bo‘limni tanlang:
"""

def get_start_menu_markup() -> InlineKeyboardMarkup:
    """ Asosiy menyu tugmalarini qaytaradi. """
    keyboard = [
        [InlineKeyboardButton("📚 Kurslar", callback_data='kurslar')],
        [InlineKeyboardButton("✅ Ro'yxatdan O'tish", callback_data='royxatdan_otish')],
        [InlineKeyboardButton("📢 Elegant O'quv Markazi Rasmiy Kanali", url='https://t.me/+cS0BUNDQ1Fw4NDUy')], 
        [InlineKeyboardButton("📞 Bog'lanish", callback_data='boglanish')],
    ]
    return InlineKeyboardMarkup(keyboard)

def get_kurslar_menu_markup() -> InlineKeyboardMarkup:
    """ Kurslar bo'limi tugmalarini qaytaradi. """
    soha_buttons = [InlineKeyboardButton(k['title'], callback_data=k['callback']) for k in KURSLAR.values() if k['type'] == 'soha']
    fan_buttons = [InlineKeyboardButton(k['title'], callback_data=k['callback']) for k in KURSLAR.values() if k['type'] == 'fan']
    
    def chunk_list(lst, n):
        return [lst[i:i + n] for i in range(0, len(lst), n)]
    
    keyboard = [
        [InlineKeyboardButton("✨ SOHALAR", callback_data='soha_title')],
        *chunk_list(soha_buttons, 3), 
        [InlineKeyboardButton("📚 FANLAR", callback_data='fan_title')],
        *chunk_list(fan_buttons, 3), 
        [InlineKeyboardButton("🔙 Bosh Menyu", callback_data='ortga')],
    ]
    return InlineKeyboardMarkup(keyboard)

def get_reg_kurs_menu_markup() -> InlineKeyboardMarkup:
    """ Ro'yxatdan o'tish uchun kurs tanlash menyusini qaytaradi. """
    soha_buttons = [InlineKeyboardButton(k['title'], callback_data=f"reg_{key}") for key, k in KURSLAR.items() if k['type'] == 'soha']
    fan_buttons = [InlineKeyboardButton(k['title'], callback_data=f"reg_{key}") for key, k in KURSLAR.items() if k['type'] == 'fan']
    
    def chunk_list(lst, n):
        return [lst[i:i + n] for i in range(0, len(lst), n)]
    
    keyboard = [
        [InlineKeyboardButton("✨ SOHALAR", callback_data='soha_title_reg')],
        *chunk_list(soha_buttons, 3), 
        [InlineKeyboardButton("📚 FANLAR", callback_data='fan_title_reg')],
        *chunk_list(fan_buttons, 3),
        [InlineKeyboardButton("❌ Bekor qilish", callback_data='cancel_reg')]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_kurs_detail_text(kurs_key: str) -> str:
    """ Kurslar haqida batafsil ma'lumot beradi (FAQAT SOHALAR uchun). """
    kurs = KURSLAR.get(kurs_key)

    if not kurs or kurs.get('type') == 'fan':
        # Agar fan bo'lsa, umumiy ma'lumot
        return f"📚 **{kurs.get('title', 'Kurs')}**\n\nBu kurs bo'yicha batafsil ma'lumot olish, dars jadvali va narxlarni bilish uchun Ro'yxatdan o'tish tugmasini bosing yoki Administratorga murojaat qiling.\n\n**Bog'lanish uchun:** (94) 164-08-08"

    title = kurs['title']
    
    if kurs_key == "uy_hamshirasi":
        return f"""🩺 Assalomu alaykum, hurmatli mijoz! 😊

Sizga **{title}** kursimiz haqida to‘liq ma’lumot beramiz.

📘 **Kurs davomiyligi:**
⏳ 2 oylik tezkor o‘quv dasturi

📅 **Dars jadvali:**
🕔 Haftada 5 kun
⏰ Har kuni 2 soatdan dars o‘tiladi

📚 **Kursda nimalar o‘rgatiladi?**
💉 Ukol qilishning barcha turlari
❤️ Davleniya va puls o‘lchash
🧬 100 dan ortiq kasalliklarning kelib chiqishi va davolash asoslari

🎓 **Bitiruvchilar uchun:**
📄 Imtihon asosida Diplom va Sertifikat beriladi

**Ro'yxatdan o'tish uchun bosing:**
"""
    elif kurs_key == "sartarosh":
        return f"""💇‍♀️ Assalomu alaykum, hurmatli mijoz! 😊

Sizga {title} bo‘yicha 1 oylik tezkor kursimiz haqida ma’lumot beramiz.

📘 **Kurs davomiyligi:** ⏳ 1 oylik tezkor o‘quv dasturi

📅 **Dars jadvali:**
🗓 Haftada 5 kun
⏰ Har kuni 2 soatdan amaliy va nazariy darslar

📚 **Kursda nimalar o‘rgatiladi?**
✂️ Soch kesish texnikalari
🎨 Soch bo‘yash, melirovka va tonlash
🔥 Turmaklash (ukladka) usullari
💁‍♀️ Sochni parvarish qilish bo‘yicha professional maslahatlar
🧴 Kerakli asbob-uskunalar bilan ishlash

🎓 **Bitiruvchilar uchun:**
📄 Imtihon asosida Diplom va Sertifikat beriladi

**Ro'yxatdan o'tish uchun bosing:**
"""
    elif kurs_key == "chevarchilik":
        return f"""🧵 Assalomu alaykum, hurmatli mijoz! 😊

Sizga {title} bo‘yicha 2 oylik tezkor kursimiz haqida ma’lumot beramiz.

📘 **Kurs davomiyligi:** ⏳ 2 oylik tezkor o‘quv dasturi

📅 **Dars jadvali:**
🗓 Haftada 5 kun
⏰ Har kuni 2 soatdan dars o‘tiladi

📚 **Kursda nimalar o‘rgatiladi?**
✂️ Tikuv mashinasida ishlash
👗 Liboslar bichish va tikish asoslari
📐 Andoza chizish (konstruktsiya)
🧵 Murakkab modellarni tikish texnikasi
🪡 Ta’mirlash, qisqartirish va qayta tiklash ishlari
🎨 Dizayn va uslublarni uyg‘unlashtirish

🎁 Qo‘shimcha imkoniyatlar: 🧶 Mashg‘ulotlar 90% amaliyotga asoslangan

🎓 **Bitiruvchilar uchun:** 📄 Imtihon asosida Diplom va Sertifikat beriladi

**Ro'yxatdan o'tish uchun bosing:**
"""
    elif kurs_key == "kompyuter":
        return f"""💻 Assalomu alaykum, hurmatli mijoz! 😊

Sizga {title} bo‘yicha 1 oylik tezkor kursimiz haqida ma’lumot beramiz.

📘 **Kurs davomiyligi:** ⏳ 1 oylik tezkor o‘quv dasturi

📅 **Dars jadvali:**
🗓 Haftada 5 kun
⏰ Har kuni 2 soatdan amaliy mashg‘ulotlar

📚 **Kursda nimalar o‘rgatiladi?**
🖥 Kompyuter qurilmalari va ularning vazifalari
⌨️ Klaviatura va sichqonchadan foydalanish
💾 Fayllar bilan ishlash (saqlash, ko‘chirish, tartiblash)
🌐 Internetdan xavfsiz foydalanish
📧 Elektron pochta yaratish va ishlatish
📝 Word, Excel, PowerPoint dasturlarining asoslari
🖨 Printer va boshqa qurilmalar bilan ishlash

🎓 **Bitiruvchilar uchun:** 📄 Imtihon asosida Diplom va Sertifikat beriladi

**Ro'yxatdan o'tish uchun bosing:**
"""
    elif kurs_key == "massaj":
        return f"""💆 Assalomu alaykum, hurmatli mijoz! 😊

Sizga {title} bo‘yicha 1 oylik tezkor kursimiz haqida ma’lumot beramiz.

📅 **Dars jadvali:**
🗓 Haftada 5 kun
⏰ Har kuni 2 soatdan amaliy mashg‘ulotlar

📚 **Kursda nimalar o‘rgatiladi?**
💆 Turli massaj turlari (sport, terapevtik, relaks)
🤲 Qo‘l va tana texnikalari
🧴 Massaj uchun zarur vositalar bilan ishlash
🧘 Asosiy fiziologiya va tana anatomiyasi

🎓 **Bitiruvchilar uchun:** 📄 Imtihon asosida Diplom va Sertifikat beriladi

**Ro'yxatdan o'tish uchun bosing:**
"""
    elif kurs_key == "karving":
        return f"""🥕✨ {title} — 1 oylik tezkor kurs

📘 **Kurs davomiyligi:** ⏳ 1 oylik tezkor o‘quv dasturi

📅 **Dars jadvali:**
🕔 Haftada 3 kun
⏰ Har safar amaliy mashg‘ulotlar asosida o‘tiladi

📚 **Kursda nimalar o‘rgatiladi?**
🎨 Meva va sabzavotlardan turli dekorlar yasash
🌸 Gul, naqsh va figurali bezaklar
🔪 Professional pichoq bilan xavfsiz ishlash texnikalari
🍉 Bayram va tadbirlar uchun stol bezash san’ati

🧺 Barcha kerakli meva-sabzavotlar o‘quv markazi tomonidan taqdim etiladi.

🎓 **Bitiruvchilar uchun:**
📄 Imtihon asosida Diplom va Sertifikat beriladi
📸 O‘zingizga tegishli ishlar portfoliysi shakllanadi

**Ro'yxatdan o'tish uchun bosing:**
"""
    elif kurs_key == "pazandachilik":
        return f"""👩‍🍳 **{title}** — 1 oylik tezkor kurs
⏳ **Davomiyligi:** 1 oy — haftada 5 kun, kuniga 2 soat
📚 **Nimalar o‘rgatiladi:**
 • 🥗 10 xil salat
 • 🍜 10 xil asosiy taom
 • 🍰 10 xil pishiriq
 • 🎂 10 xil tort

💰 **Oylik to‘lov:** 600 000 so‘m
🧺 Barcha mahsulotlar o‘quv markazi tomonidan taqdim etiladi.
🎓 **Kurs yakunida:** imtihon asosida Diplom va Sertifikat beriladi.

**Ro'yxatdan o'tish uchun bosing:**
"""
    elif kurs_key == "elita_parda":
        return f"""🧵✨ 1 oylik tezkor {title} tikuvchilik kursi
⏳ **Darslar:** Haftada 5 kun
⏰ **Vaqt:** Kuniga 2 soat
🎓 **Daraja:** Boshlang‘ichdan professionallikkacha

📚 **Kurs davomida nimalar o‘rgatiladi?**
 • 🪡 Elita pardalarning asosiy turlari
 • 📏 O‘lchov olish va andoza tayyorlash
 • 🧶 Pardalarni tikish texnikalari
 • 🪢 Jilmaydigan, tashlab turadigan, ikki qavatli modellardan tikish
 • 🎗 Bezash, bantik, aksessuar va dekor ishlari
 • 🏡 Mijoz buyurtmasiga ko‘ra tayyorlash ko‘nikmalari

💰 **Oylik to‘lovi:** 600 000 so‘m

🎓 **Kurs yakunida:** Imtihon asosida Diplom va Sertifikat beriladi.

**Ro'yxatdan o'tish uchun bosing:**
"""
    elif kurs_key == "buxgalteriya":
        return f"""👋 Assalomu alaykum!

📊 **{title}** kursining yangi guruhi ochilmoqda!

⏰ **Dars vaqti:** Haftada 5 kun, har kuni 2 soatdan
📘 **Kurs davomiyligi:** 2 oy

✍️ **Kurs davomida siz:**
💼 Asosiy buxgalteriya tushunchalarini o‘rganasiz
📑 Hisob-kitob va balans tuzishni o‘zlashtirasiz
🧾 1C yoki Excel asosida amaliy ko‘nikmalarni egallaysiz

**Ro'yxatdan o'tish uchun bosing:**
"""
    else:
         return f"**{kurs['title']}**\n\nBu kurs bo'yicha batafsil ma'lumot olish, dars jadvali va narxlarni bilish uchun Ro'yxatdan o'tish tugmasini bosing yoki Administratorga murojaat qiling.\n\n**Bog'lanish uchun:** (94) 164-08-08"


# 6. Handler Funksiyalar (Asosiy Buyruqlar)

async def start(update: Update, context) -> None:
    """ /start buyrug'iga javob beradi. """
    try:
        if update.message:
             await update.message.reply_text(
                START_TEXT,
                reply_markup=get_start_menu_markup(),
                parse_mode='Markdown'
            )
    except Forbidden:
        logging.warning(f"Foydalanuvchi {update.effective_user.id} botni bloklagan.")

async def admin(update: Update, context) -> None:
    """ /admin buyrug'i uchun. """
    if update.effective_user.id in ADMIN_CHAT_ID:
        await update.message.reply_text("👮 Admin Panelga xush kelibsiz! Yangi ro'yxatdan o'tuvchilar haqidagi xabarlar shu yerga keladi.")
    else:
        await update.message.reply_text("Siz admin emassiz.")

# 7. Handler Funksiyalar (Callback Queries)

async def handle_callback(update: Update, context) -> int | None:
    """ Inline tugmalar bosilganda ishlaydi. """
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == 'kurslar':
        await query.edit_message_text(
            text="📚 **Kurslar Bo'limi:** Qaysi yo'nalish sizni qiziqtiradi? Pastdagi tugmalardan tanlang:", 
            reply_markup=get_kurslar_menu_markup(),
            parse_mode='Markdown'
        )
    
    elif data == 'ortga':
        await query.edit_message_text(
            START_TEXT,
            reply_markup=get_start_menu_markup(),
            parse_mode='Markdown'
        )

    elif data == 'boglanish':
        await query.edit_message_text(
            text="📞 **Bog'lanish Ma'lumotlari**\n\n**Telefon raqami:** `+998 94 164 08 08`\n**Manzil:** Guliston shahar\n**Mo'ljal:** Farruh med servisning yonida joylashgan", 
            reply_markup=get_start_menu_markup(),
            parse_mode='Markdown'
        )
        
    elif data.startswith('kurs_'):
        kurs_key = data[5:] 
        
        await query.edit_message_text(
            text=get_kurs_detail_text(kurs_key), 
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("✅ Ro'yxatdan O'tish", callback_data='royxatdan_otish')],
                [InlineKeyboardButton("🔙 Orqaga (Kurslar Menyu)", callback_data='kurslar')],
            ]),
            parse_mode='Markdown'
        )
        
    elif data in ['soha_title', 'fan_title', 'soha_title_reg', 'fan_title_reg']:
        pass
        

# 8. Ro'yxatdan O'tish Bosqichlari Funksiyalari (ConversationHandler)

async def start_registration(update: Update, context) -> int:
    """ Ro'yxatdan o'tishni boshlaydi - Birinchi kurs tanlashni so'raydi. """
    query = update.callback_query
    await query.answer()

    await query.edit_message_text(
        "📚 **Ro'yxatdan o'tish jarayoni (1/4)**\n\nIltimos, avval qaysi **kursga** yozilmoqchiligingizni tanlang:",
        reply_markup=get_reg_kurs_menu_markup(),
        parse_mode='Markdown'
    )
    return KURS_TANLASH 

async def get_kurs_selection(update: Update, context) -> int:
    """ Kurs tanlashni qabul qiladi va Ism so'rashga o'tadi. """
    query = update.callback_query
    await query.answer()
    
    kurs_key = query.data[4:] 
    kurs_title = KURSLAR.get(kurs_key, {}).get('title', 'Aniqlanmadi')
    
    context.user_data['kurs'] = kurs_title
    
    await query.edit_message_text(
        f"✅ Kurs: **{kurs_title}** tanlandi.\n\n✍️ **Ro'yxatdan o'tish jarayoni (2/4)**\nIltimos, endi **Ismingizni** kiriting:",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ Bekor qilish", callback_data='cancel_reg')]]),
        parse_mode='Markdown'
    )
    return ISM

async def get_ism(update: Update, context) -> int:
    """ Foydalanuvchi ismini qabul qiladi. """
    context.user_data['ism'] = update.message.text
    await update.message.reply_text("✅ Ismingiz qabul qilindi.\n\n✍️ **Ro'yxatdan o'tish jarayoni (3/4)**\nEndi **Familiyangizni** kiriting:")
    return FAMILYA

async def get_familya(update: Update, context) -> int:
    """ Foydalanuvchi familiyasini qabul qiladi. """
    context.user_data['familya'] = update.message.text
    
    keyboard = [[KeyboardButton("📞 Telefon raqamimni yuborish", request_contact=True)]]
    await update.message.reply_text(
        "✅ Familiyangiz qabul qilindi.\n\n✍️ **Ro'yxatdan o'tish jarayoni (4/4)**\nEndi **Telefon raqamingizni** kiriting yoki quyidagi tugmani bosing:",
        reply_markup=ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
    )
    return TEL_NOMER

async def get_tel_nomer(update: Update, context) -> int:
    """ Telefon raqamini qabul qiladi va tasdiqlash uchun chiqaradi. """
    
    if update.message.contact:
        tel_num = update.message.contact.phone_number
    elif update.message.text:
        tel_num = update.message.text
        if not (tel_num.replace('+', '').replace(' ', '').isdigit() and len(tel_num) >= 9):
             await update.message.reply_text("Iltimos, faqat raqamlardan iborat to'g'ri telefon raqam kiriting.")
             return TEL_NOMER
    else:
        await update.message.reply_text("Iltimos, telefon raqamini matn yoki tugma orqali kiriting.")
        return TEL_NOMER
        
    context.user_data['tel_nomer'] = tel_num

    await update.message.reply_text("Ma'lumotlar to'g'rimi? Tasdiqlang yoki bekor qiling.", reply_markup=ReplyKeyboardRemove())

    # Kurs ma'lumotini ham qo'shamiz
    review_text = (
        "Siz kiritgan ma'lumotlar:\n"
        f"**Kurs:** {context.user_data.get('kurs', 'Aniqlanmadi')}\n"
        f"**Ism:** {context.user_data['ism']}\n"
        f"**Familiya:** {context.user_data['familya']}\n"
        f"**Tel. Raqam:** {context.user_data['tel_nomer']}\n"
    )
    
    keyboard = [
        [InlineKeyboardButton("Tasdiqlayman ✅", callback_data='tasdiqlash_yakuniy')],
        [InlineKeyboardButton("Bekor qilish ❌", callback_data='cancel_reg')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(review_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    return TASDIQLASH

async def finish_registration(update: Update, context) -> int:
    """ Ro'yxatdan o'tishni tasdiqlaydi va adminlarga xabar yuboradi. """
    query = update.callback_query
    await query.answer()

    if query.data == 'tasdiqlash_yakuniy':
        await query.edit_message_text(
            "🎉 **Tabriklaymiz!** Siz ro'yxatdan o'tdingiz. Tez orada operatorimiz siz bilan bog'lanadi. Bosh menyu: /start"
        )

        # Adminlarga yuboriladigan xabarga KURS qo'shildi
        admin_notification_text = (
            "🚨 **Yangi Ro'yxatdan O'tuvchi!**\n"
            "--- Ma'lumotlar ---\n"
            f"**Tanlangan Kurs:** {context.user_data.get('kurs', 'Aniqlanmadi')}\n"
            f"**Ism:** {context.user_data.get('ism', 'Yo\'q')}\n"
            f"**Familiya:** {context.user_data.get('familya', 'Yo\'q')}\n"
            f"**Tel. Raqam:** {context.user_data.get('tel_nomer', 'Yo\'q')}\n"
            "--- Foydalanuvchi ---\n"
            f"**ID:** `{query.from_user.id}`\n"
            f"**Username:** @{query.from_user.username or 'yo\'q'}"
        )

        for admin_id in ADMIN_CHAT_ID:
            try:
                await context.bot.send_message(
                    chat_id=admin_id,
                    text=admin_notification_text,
                    parse_mode='Markdown'
                )
            except Exception as e:
                logging.error(f"Admin xabarnomasi yuborilmadi {admin_id}: {e}")
        
        return ConversationHandler.END

async def cancel_reg(update: Update, context) -> int:
    """ ConversationHandler ni bekor qilish. """
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.edit_message_text("❌ Jarayon bekor qilindi. Bosh menyu: /start", reply_markup=get_start_menu_markup())
    elif update.message:
        await update.message.reply_text("❌ Jarayon bekor qilindi. Bosh menyu: /start", reply_markup=ReplyKeyboardRemove())
        await start(update, context)
        
    return ConversationHandler.END


# 9. Main funksiyasi
def main() -> None:
    """ Botni ishga tushirish funksiyasi. """
    
    if not TOKEN:
        logging.error("TOKEN mavjud emas! Kodni tekshiring.")
        return
        
    application = Application.builder().token(TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(start_registration, pattern='^royxatdan_otish$')],
        
        states={
            KURS_TANLASH: [CallbackQueryHandler(get_kurs_selection, pattern='^reg_')],
            ISM: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_ism)],
            FAMILYA: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_familya)],
            TEL_NOMER: [MessageHandler(filters.TEXT & ~filters.COMMAND | filters.CONTACT, get_tel_nomer)],
            TASDIQLASH: [CallbackQueryHandler(finish_registration, pattern='^tasdiqlash_yakuniy$')],
        },
        
        fallbacks=[
            CommandHandler('start', start),
            CommandHandler('cancel', cancel_reg),
            CallbackQueryHandler(cancel_reg, pattern='^cancel_reg$'), 
        ],
    )

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("admin", admin))
    application.add_handler(conv_handler)
    application.add_handler(CallbackQueryHandler(handle_callback)) 

    logging.info("Aplikatsiya ishga tushirildi.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()