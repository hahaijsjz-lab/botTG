import asyncio
import sqlite3
import os

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# ===================== SETTINGS =====================
BOT_TOKEN = "8940960280:AAE9zbNQpKAZMrb57o9e1VToXkSiYz9mgzE"
ADMIN_ID = 8352206671
MAX_LINK_USERS = 10

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# ===================== DATABASE =====================
def delete_old_database():
    if os.path.exists("bot_database.db"):
        os.remove("bot_database.db")
        print("🗑 تم حذف قاعدة البيانات القديمة")

delete_old_database()

db = sqlite3.connect("bot_database.db")
cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    language TEXT DEFAULT 'ar',
    offer TEXT DEFAULT '',
    status TEXT DEFAULT 'new',
    proof TEXT DEFAULT '',
    received_code TEXT DEFAULT '',
    has_used_link INTEGER DEFAULT 0,
    is_banned INTEGER DEFAULT 0
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS links(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    url TEXT,
    used_count INTEGER DEFAULT 0,
    is_active INTEGER DEFAULT 1,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS codes(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE,
    offer_type TEXT,
    used_count INTEGER DEFAULT 0,
    max_uses INTEGER DEFAULT 1,
    is_active INTEGER DEFAULT 1,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    used_by_user INTEGER DEFAULT 0
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS code_usage(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code_id INTEGER,
    user_id INTEGER,
    used_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS link_usage(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    link_id INTEGER,
    used_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

db.commit()

# ===================== ADD DEFAULT LINKS =====================
def add_default_links():
    cursor.execute("SELECT COUNT(*) FROM links")
    if cursor.fetchone()[0] == 0:
        default_links = [
            "https://t.me/example1",
            "https://t.me/example2",
            "https://t.me/example3",
            "https://t.me/example4",
            "https://t.me/example5"
        ]
        for link in default_links:
            cursor.execute("INSERT INTO links (url, used_count, is_active) VALUES (?, 0, 1)", (link,))
        db.commit()
        print("✅ تم إضافة روابط افتراضية")

add_default_links()

# ===================== STATES =====================
class UserProof(StatesGroup):
    waiting_photo = State()

class AdminLinks(StatesGroup):
    waiting_links = State()

class AdminCodes(StatesGroup):
    waiting_codes = State()

print("SYSTEM READY")

# ====================================== LANGUAGE ======================================
LANG_TEXT = {
    "ar": {
        "welcome": "👋 أهلاً بك\n\nاختر اللغة:",
        "selected": "✅ تم اختيار العربية",
        "no_links": "❌ لا توجد روابط متاحة حالياً\n⏳ يرجى الانتظار حتى يتم تحديث الروابط",
        "invalid_code": "❌ كود غير صالح أو منتهي الصلاحية",
        "code_used": "✅ تم تفعيل الكود بنجاح!",
        "code_already_used": "❌ لقد استخدمت هذا الكود مسبقاً",
        "code_received": "🎉 تهانينا! لقد حصلت على كود!\n\n🎫 الكود: `{code}`\n🎁 العرض: {offer}",
        "no_codes_available": "❌ لا توجد أكواد متاحة حالياً لهذا العرض\n⏳ يرجى التواصل مع الأدمن",
        "already_used_link": "❌ لقد استخدمت روابطك بالفعل\n⏳ انتظر حتى يتم تحديث الروابط",
        "no_active_links": "❌ لا توجد روابط نشطة\n⏳ يرجى الانتظار حتى يتم تحديث الروابط",
        "warning": "⚠️ تنبيه مهم!\n\n📌 يجب أن يكون لديك **5 قنوات يوتيوب** على الأقل\n❌ أي شخص يتلاعب أو يرسل إثباتات غير صحيحة **سيتم اقصاؤه** نهائياً",
        "banned": "🚫 تم اقصاؤك نهائياً",
        "accept": "✅ تم قبول الشروط",
        "reject": "❌ تم إلغاء الطلب",
        "proof_sent": "✅ تم إرسال الإثبات للأدمن",
        "links_renewed": "🔄 تم تحديث جميع الروابط!"
    },
    "en": {
        "welcome": "👋 Welcome\n\nChoose your language:",
        "selected": "✅ English selected",
        "no_links": "❌ No links available\n⏳ Please wait",
        "invalid_code": "❌ Invalid or expired code",
        "code_used": "✅ Code activated!",
        "code_already_used": "❌ You already used this code",
        "code_received": "🎉 You received a code!\n\n🎫 Code: `{code}`\n🎁 Offer: {offer}",
        "no_codes_available": "❌ No codes available\n⏳ Contact admin",
        "already_used_link": "❌ You already used your links",
        "no_active_links": "❌ No active links",
        "warning": "⚠️ Warning!\n\n📌 You must have at least **5 YouTube channels**",
        "banned": "🚫 You have been banned",
        "accept": "✅ Terms accepted",
        "reject": "❌ Cancelled",
        "proof_sent": "✅ Proof sent",
        "links_renewed": "🔄 Links renewed!"
    },
    "ru": {
        "welcome": "👋 Добро пожаловать\n\nВыберите язык:",
        "selected": "✅ Русский выбран",
        "no_links": "❌ Нет ссылок\n⏳ Подождите",
        "invalid_code": "❌ Неверный код",
        "code_used": "✅ Код активирован!",
        "code_already_used": "❌ Вы уже использовали код",
        "code_received": "🎉 Вы получили код!\n\n🎫 Код: `{code}`\n🎁 Предложение: {offer}",
        "no_codes_available": "❌ Нет кодов",
        "already_used_link": "❌ Вы уже использовали ссылки",
        "no_active_links": "❌ Нет активных ссылок",
        "warning": "⚠️ Предупреждение!\n\n📌 У вас должно быть минимум **5 каналов YouTube**",
        "banned": "🚫 Вы забанены",
        "accept": "✅ Условия приняты",
        "reject": "❌ Отменено",
        "proof_sent": "✅ Доказательство отправлено",
        "links_renewed": "🔄 Ссылки обновлены!"
    }
}

def language_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🇸🇦 العربية", callback_data="set_language_ar")],
        [InlineKeyboardButton(text="🇬🇧 English", callback_data="set_language_en")],
        [InlineKeyboardButton(text="🇷🇺 Русский", callback_data="set_language_ru")]
    ])

@dp.message(Command("start"))
async def start_user_bot(message: types.Message):
    cursor.execute("INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)",
                   (message.from_user.id, message.from_user.username or ""))
    db.commit()
    await message.answer(LANG_TEXT["ar"]["welcome"], reply_markup=language_keyboard())

@dp.callback_query(lambda call: call.data.startswith("set_language_"))
async def choose_user_language(call: types.CallbackQuery):
    lang = call.data.replace("set_language_", "")
    cursor.execute("UPDATE users SET language=? WHERE user_id=?", (lang, call.from_user.id))
    db.commit()
    await call.message.answer(LANG_TEXT[lang]["selected"])
    await call.message.answer(OFFERS_TEXT[lang], reply_markup=offers_keyboard())
    await call.answer()

# ====================================== OFFERS ======================================
def get_user_lang(user_id):
    cursor.execute("SELECT language FROM users WHERE user_id=?", (user_id,))
    result = cursor.fetchone()
    return result[0] if result else "ar"

def is_user_banned(user_id):
    cursor.execute("SELECT is_banned FROM users WHERE user_id=?", (user_id,))
    result = cursor.fetchone()
    return result and result[0] == 1

OFFERS_TEXT = {
    "ar": "🛒 اختر العرض المناسب:\n\n🔥 5 لايكات | 3 ساعات\n⭐ 10 لايكات | 7 ساعات\n🚀 20 لايك | يوم كامل",
    "en": "🛒 Choose your offer:\n\n🔥 5 Likes | 3 Hours\n⭐ 10 Likes | 7 Hours\n🚀 20 Likes | 24 Hours",
    "ru": "🛒 Выберите предложение:\n\n🔥 5 лайков | 3 часа\n⭐ 10 лайков | 7 часов\n🚀 20 лайков | 24 часа"
}

def offers_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔥 5 Likes | 3 Hours", callback_data="offer_five")],
        [InlineKeyboardButton(text="⭐ 10 Likes | 7 Hours", callback_data="offer_ten")],
        [InlineKeyboardButton(text="🚀 20 Likes | 24 Hours", callback_data="offer_twenty")]
    ])

@dp.callback_query(lambda call: call.data.startswith("offer_"))
async def save_and_show_rules(call: types.CallbackQuery):
    if is_user_banned(call.from_user.id):
        lang = get_user_lang(call.from_user.id)
        await call.message.answer(LANG_TEXT[lang]["banned"])
        await call.answer()
        return
    
    offer_name = call.data.replace("offer_", "")
    cursor.execute("SELECT has_used_link FROM users WHERE user_id=?", (call.from_user.id,))
    user_data = cursor.fetchone()
    
    if user_data and user_data[0] >= 1:
        lang = get_user_lang(call.from_user.id)
        await call.message.answer(LANG_TEXT[lang]["already_used_link"])
        await call.answer()
        return
    
    cursor.execute("UPDATE users SET offer=? WHERE user_id=?", (offer_name, call.from_user.id))
    db.commit()
    lang = get_user_lang(call.from_user.id)
    await call.message.answer("📜 جاري عرض الشروط...")
    await call.message.answer(LANG_TEXT[lang]["warning"])
    await call.message.answer(RULES_TEXT[lang], reply_markup=rules_keyboard())
    await call.answer()

# ====================================== RULES ======================================
RULES_TEXT = {
    "ar": "📜 الشروط:\n\n✅ أكمل المهمة المطلوبة\n👍 نفذ اللايكات المطلوبة\n📸 بعد الانتهاء أرسل صورة إثبات\n\n⚠️ يجب أن يكون لديك 5 قنوات يوتيوب\n❌ أي تلاعب = حظر نهائي\n\nهل توافق؟",
    "en": "📜 Rules:\n\n✅ Complete the task\n👍 Do the likes\n📸 Send proof\n\n⚠️ You need 5 YouTube channels\n❌ Cheating = ban\n\nAgree?",
    "ru": "📜 Условия:\n\n✅ Выполните задание\n👍 Сделайте лайки\n📸 Отправьте доказательство\n\n⚠️ Нужно 5 каналов YouTube\n❌ Жульничество = бан\n\nСогласны?"
}

def rules_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Accept", callback_data="rules_accept")],
        [InlineKeyboardButton(text="❌ Reject", callback_data="rules_reject")]
    ])

# ====================================== SEND LINKS ======================================
def offer_links_count(offer):
    if offer == "five": return 1
    elif offer == "ten": return 2
    elif offer == "twenty": return 4
    return 1

def get_available_links(limit=1):
    cursor.execute("SELECT id, url, used_count FROM links WHERE is_active = 1 ORDER BY used_count ASC, id ASC LIMIT ?", (limit * 2,))
    all_links = cursor.fetchall()
    available_links = []
    for link in all_links:
        cursor.execute("SELECT COUNT(*) FROM link_usage WHERE link_id = ?", (link[0],))
        used_count = cursor.fetchone()[0]
        if used_count < MAX_LINK_USERS:
            available_links.append((link[0], link[1], used_count))
            if len(available_links) >= limit:
                break
    return available_links

def record_link_usage(user_id, link_id):
    cursor.execute("INSERT INTO link_usage (user_id, link_id) VALUES (?, ?)", (user_id, link_id))
    cursor.execute("UPDATE links SET used_count = used_count + 1 WHERE id = ?", (link_id,))
    cursor.execute("SELECT used_count FROM links WHERE id = ?", (link_id,))
    if cursor.fetchone()[0] >= MAX_LINK_USERS:
        cursor.execute("UPDATE links SET is_active = 0 WHERE id = ?", (link_id,))
    db.commit()

def proof_button():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📸 Send Proof", callback_data="send_proof")]
    ])

@dp.callback_query(lambda call: call.data == "rules_accept")
async def accept_and_send_links(call: types.CallbackQuery):
    if is_user_banned(call.from_user.id):
        lang = get_user_lang(call.from_user.id)
        await call.message.answer(LANG_TEXT[lang]["banned"])
        await call.answer()
        return
    
    lang = get_user_lang(call.from_user.id)
    await call.message.answer(LANG_TEXT[lang]["accept"])
    
    cursor.execute("SELECT offer FROM users WHERE user_id=?", (call.from_user.id,))
    user_data = cursor.fetchone()
    if not user_data:
        await call.answer()
        return
    
    amount = offer_links_count(user_data[0])
    available_links = get_available_links(amount)
    
    if len(available_links) < amount:
        await call.message.answer(LANG_TEXT[lang]["no_active_links"])
        await call.answer()
        return
    
    cursor.execute("UPDATE users SET has_used_link = 1 WHERE user_id = ?", (call.from_user.id,))
    db.commit()
    
    text = "🎬 روابط المهمة:\n\n" if lang == "ar" else "🎬 Your Links:\n\n" if lang == "en" else "🎬 Ваши ссылки:\n\n"
    for i, item in enumerate(available_links, 1):
        link_id = item[0]
        link_url = item[1]
        used_count = item[2]
        remaining = MAX_LINK_USERS - used_count
        text += f"{i}️⃣ {link_url}\n   👥 متبقي: {remaining} من {MAX_LINK_USERS}\n\n"
        record_link_usage(call.from_user.id, link_id)
    
    text += "\n📌 بعد الانتهاء أرسل الإثبات 📸" if lang == "ar" else "\n📌 After finishing send proof 📸" if lang == "en" else "\n📌 После завершения отправьте фото 📸"
    await call.message.answer(text, reply_markup=proof_button())
    await call.answer()

@dp.callback_query(lambda call: call.data == "rules_reject")
async def reject_customer_rules(call: types.CallbackQuery):
    lang = get_user_lang(call.from_user.id)
    await call.message.answer(LANG_TEXT[lang]["reject"])
    await call.answer()

# ====================================== PROOF ======================================
@dp.callback_query(lambda call: call.data == "send_proof")
async def request_proof_photo(call: types.CallbackQuery, state: FSMContext):
    if is_user_banned(call.from_user.id):
        lang = get_user_lang(call.from_user.id)
        await call.message.answer(LANG_TEXT[lang]["banned"])
        await call.answer()
        return
    
    lang = get_user_lang(call.from_user.id)
    msg = "📸 أرسل صورة الإثبات الآن" if lang == "ar" else "📸 Send your proof image now" if lang == "en" else "📸 Отправьте фото доказательства"
    await call.message.answer(msg)
    await state.set_state(UserProof.waiting_photo)
    await call.answer()

@dp.message(UserProof.waiting_photo)
async def receive_proof_image(message: types.Message, state: FSMContext):
    if is_user_banned(message.from_user.id):
        lang = get_user_lang(message.from_user.id)
        await message.answer(LANG_TEXT[lang]["banned"])
        await state.clear()
        return
    
    if not message.photo:
        await message.answer("❌ أرسل صورة فقط")
        return
    
    photo_file_id = message.photo[-1].file_id
    cursor.execute("UPDATE users SET proof=?, status=? WHERE user_id=?", (photo_file_id, "waiting", message.from_user.id))
    db.commit()
    
    admin_buttons = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Accept", callback_data=f"admin_accept_{message.from_user.id}")],
        [InlineKeyboardButton(text="❌ Reject", callback_data=f"admin_reject_{message.from_user.id}")]
    ])
    
    await bot.send_photo(ADMIN_ID, photo_file_id,
                         caption=f"📸 New Proof\n\n👤 User ID: {message.from_user.id}\n👤 Username: @{message.from_user.username}",
                         reply_markup=admin_buttons)
    
    lang = get_user_lang(message.from_user.id)
    await message.answer(LANG_TEXT[lang]["proof_sent"])
    await state.clear()

# ====================================== ADMIN PANEL ======================================
def admin_menu_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎬 إضافة روابط", callback_data="admin_add_links")],
        [InlineKeyboardButton(text="📋 عرض الروابط", callback_data="admin_show_links")],
        [InlineKeyboardButton(text="🗑 حذف الروابط", callback_data="admin_delete_links")],
        [InlineKeyboardButton(text="🔄 تحديث الروابط", callback_data="admin_renew_links")],
        [InlineKeyboardButton(text="➕ إضافة أكواد", callback_data="admin_add_codes")],
        [InlineKeyboardButton(text="📋 عرض الأكواد", callback_data="admin_show_codes")],
        [InlineKeyboardButton(text="🗑 حذف الأكواد", callback_data="admin_delete_codes")],
        [InlineKeyboardButton(text="👥 المستخدمين", callback_data="admin_users")],
        [InlineKeyboardButton(text="📊 الإحصائيات", callback_data="admin_stats")]
    ])

@dp.message(Command("admin"))
async def open_admin_panel(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    await message.answer("👑 لوحة التحكم", reply_markup=admin_menu_keyboard())

# ====================================== ADMIN LINKS ======================================
@dp.callback_query(lambda call: call.data == "admin_add_links")
async def ask_admin_for_links(call: types.CallbackQuery, state: FSMContext):
    if call.from_user.id != ADMIN_ID:
        await call.answer("❌ غير مصرح")
        return
    await call.message.answer("🎬 أرسل الروابط الآن\n\nكل رابط في سطر جديد\n\n⚠️ كل رابط يستخدم لـ 10 مستخدمين")
    await state.set_state(AdminLinks.waiting_links)
    await call.answer()

@dp.message(AdminLinks.waiting_links)
async def save_links_from_admin(message: types.Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    saved = 0
    for link in message.text.splitlines():
        if link.strip():
            cursor.execute("INSERT INTO links (url, used_count, is_active) VALUES (?, 0, 1)", (link.strip(),))
            saved += 1
    db.commit()
    await message.answer(f"✅ تم حفظ {saved} روابط")
    await state.clear()

@dp.callback_query(lambda call: call.data == "admin_show_links")
async def show_saved_links(call: types.CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        await call.answer("❌ غير مصرح")
        return
    cursor.execute("SELECT id, url, used_count, is_active FROM links ORDER BY id ASC")
    links = cursor.fetchall()
    if not links:
        await call.message.answer("❌ لا توجد روابط")
        await call.answer()
        return
    text = "📋 الروابط:\n\n"
    for link in links:
        status = "🟢 نشط" if link[3] == 1 else "🔴 غير نشط"
        text += f"🔗 {link[1]}\n   👥 {link[2]}/{MAX_LINK_USERS}\n   📌 {status}\n\n"
    await call.message.answer(text)
    await call.answer()

@dp.callback_query(lambda call: call.data == "admin_delete_links")
async def delete_all_saved_links(call: types.CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        await call.answer("❌ غير مصرح")
        return
    cursor.execute("DELETE FROM links")
    cursor.execute("DELETE FROM link_usage")
    db.commit()
    await call.message.answer("🗑 تم حذف جميع الروابط")
    await call.answer()

@dp.callback_query(lambda call: call.data == "admin_renew_links")
async def renew_links(call: types.CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        await call.answer("❌ غير مصرح")
        return
    cursor.execute("UPDATE links SET is_active = 1, used_count = 0")
    cursor.execute("UPDATE users SET has_used_link = 0")
    db.commit()
    lang = get_user_lang(call.from_user.id)
    await call.message.answer(LANG_TEXT[lang]["links_renewed"])
    await call.answer()

# ====================================== ADMIN CODES ======================================
@dp.callback_query(lambda call: call.data == "admin_add_codes")
async def choose_offer_for_codes(call: types.CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        await call.answer("❌ غير مصرح")
        return
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔥 5 لايكات", callback_data="add_codes_five")],
        [InlineKeyboardButton(text="⭐ 10 لايكات", callback_data="add_codes_ten")],
        [InlineKeyboardButton(text="🚀 20 لايك", callback_data="add_codes_twenty")],
        [InlineKeyboardButton(text="❌ إلغاء", callback_data="add_codes_cancel")]
    ])
    await call.message.answer("🎫 اختر العرض:", reply_markup=keyboard)
    await call.answer()

@dp.callback_query(lambda call: call.data.startswith("add_codes_"))
async def ask_for_codes_for_offer(call: types.CallbackQuery, state: FSMContext):
    if call.from_user.id != ADMIN_ID:
        await call.answer("❌ غير مصرح")
        return
    if call.data == "add_codes_cancel":
        await call.message.answer("❌ تم الإلغاء")
        await call.answer()
        return
    offer_type = call.data.replace("add_codes_", "")
    await state.update_data(offer_type=offer_type)
    await call.message.answer(f"🎫 أرسل الأكواد (كل كود في سطر جديد):")
    await state.set_state(AdminCodes.waiting_codes)
    await call.answer()

@dp.message(AdminCodes.waiting_codes)
async def save_codes_from_admin(message: types.Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    data = await state.get_data()
    offer_type = data.get("offer_type", "five")
    saved = 0
    errors = []
    for line in message.text.splitlines():
        code = line.strip().upper()
        if code:
            code = code.replace("`", "").replace("'", "").replace('"', "")
            try:
                cursor.execute("INSERT INTO codes (code, offer_type, max_uses, is_active) VALUES (?, ?, 1, 1)", (code, offer_type))
                saved += 1
            except sqlite3.IntegrityError:
                errors.append(f"❌ مكرر: {code}")
    db.commit()
    if errors:
        await message.answer(f"✅ تم حفظ {saved} كود\n❌ " + "\n".join(errors[:5]))
    else:
        await message.answer(f"✅ تم حفظ {saved} كود")
    await state.clear()

# ====================================== SHOW CODES ======================================
@dp.callback_query(lambda call: call.data == "admin_show_codes")
async def show_all_codes(call: types.CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        await call.answer("❌ غير مصرح")
        return
    cursor.execute("SELECT code, offer_type, used_count, is_active, used_by_user FROM codes ORDER BY created_date DESC LIMIT 30")
    codes = cursor.fetchall()
    if not codes:
        await call.message.answer("❌ لا توجد أكواد")
        await call.answer()
        return
    text = "📋 الأكواد:\n\n"
    for code in codes:
        status = "🟢" if code[3] == 1 else "🔴"
        used_by = f"👤 {code[4]}" if code[4] > 0 else "📌 جديد"
        text += f"{status} `{code[0]}` → {code[1]} ({used_by})\n"
    await call.message.answer(text)
    await call.answer()

# ====================================== DELETE CODES ======================================
@dp.callback_query(lambda call: call.data == "admin_delete_codes")
async def delete_all_codes(call: types.CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        await call.answer("❌ غير مصرح")
        return
    cursor.execute("DELETE FROM codes")
    cursor.execute("DELETE FROM code_usage")
    db.commit()
    await call.message.answer("🗑 تم حذف جميع الأكواد")
    await call.answer()

# ====================================== ADMIN USERS & STATS ======================================
@dp.callback_query(lambda call: call.data == "admin_users")
async def show_users_number(call: types.CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        await call.answer("❌ غير مصرح")
        return
    cursor.execute("SELECT COUNT(*) FROM users")
    total = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM users WHERE is_banned = 1")
    banned = cursor.fetchone()[0]
    await call.message.answer(f"👥 المستخدمين: {total}\n🚫 محظورين: {banned}")
    await call.answer()

@dp.callback_query(lambda call: call.data == "admin_stats")
async def show_bot_statistics(call: types.CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        await call.answer("❌ غير مصرح")
        return
    cursor.execute("SELECT COUNT(*) FROM users WHERE status='waiting'")
    waiting = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM users WHERE status='accepted'")
    accepted = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM users WHERE status='rejected'")
    rejected = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM codes")
    codes = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM links WHERE is_active=1")
    links = cursor.fetchone()[0]
    await call.message.answer(
        f"📊 الإحصائيات\n\n"
        f"⏳ قيد الانتظار: {waiting}\n"
        f"✅ تم القبول: {accepted}\n"
        f"❌ تم الرفض: {rejected}\n"
        f"🎫 الأكواد: {codes}\n"
        f"🔗 روابط نشطة: {links}"
    )
    await call.answer()

# ====================================== ACCEPT PROOF ======================================
@dp.callback_query(lambda call: call.data.startswith("admin_accept_"))
async def accept_user_proof(call: types.CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        await call.answer("❌ غير مصرح")
        return
    user_id = int(call.data.replace("admin_accept_", ""))
    cursor.execute("SELECT offer, language FROM users WHERE user_id=?", (user_id,))
    user_data = cursor.fetchone()
    if not user_data:
        await call.answer("❌ المستخدم غير موجود")
        return
    offer_type = user_data[0]
    lang = user_data[1] or "ar"
    cursor.execute("UPDATE users SET status='accepted' WHERE user_id=?", (user_id,))
    db.commit()
    cursor.execute("SELECT id, code FROM codes WHERE offer_type = ? AND is_active = 1 AND used_by_user = 0 LIMIT 1", (offer_type,))
    code_data = cursor.fetchone()
    offer_names = {"five": "5 لايكات", "ten": "10 لايكات", "twenty": "20 لايك"}
    if not code_data:
        await bot.send_message(user_id, LANG_TEXT[lang]["no_codes_available"])
        await call.message.edit_caption(caption="✅ تم قبول الإثبات\n❌ لا توجد أكواد")
        await call.answer()
        return
    code_id = code_data[0]
    new_code = code_data[1]
    cursor.execute("UPDATE codes SET used_by_user = ?, is_active = 0 WHERE id = ?", (user_id, code_id))
    cursor.execute("UPDATE users SET received_code=? WHERE user_id=?", (new_code, user_id))
    db.commit()
    await bot.send_message(user_id, LANG_TEXT[lang]["code_received"].format(code=new_code, offer=offer_names.get(offer_type, offer_type)))
    await call.message.edit_caption(caption=f"✅ تم قبول الإثبات\n🎫 الكود: `{new_code}`")
    await call.answer()

@dp.callback_query(lambda call: call.data.startswith("admin_reject_"))
async def reject_user_proof(call: types.CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        await call.answer("❌ غير مصرح")
        return
    user_id = int(call.data.replace("admin_reject_", ""))
    cursor.execute("UPDATE users SET status='rejected' WHERE user_id=?", (user_id,))
    db.commit()
    await bot.send_message(user_id, "❌ تم رفض إثباتك")
    await call.message.edit_caption(caption="❌ تم رفض الإثبات")
    await call.answer()

# ====================================== START ======================================
async def start_bot():
    print("🤖 BOT STARTED")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(start_bot())
    except KeyboardInterrupt:
        print("🛑 BOT STOPPED")