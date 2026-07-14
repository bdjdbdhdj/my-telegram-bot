import telebot
import smtplib
import random
import time
import threading
import json
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta
from telebot import types

# ==========================================
# ====== التوكن والإعدادات ======
# ==========================================
BOT_TOKEN = '8795075512:AAF3xgqEDo58CMiJNMvLIECdZc1UHZ7kxhY'
ADMIN_ID = '5533987094'
bot = telebot.TeleBot(BOT_TOKEN)

# ==========================================
# ====== الإيميلات ======
# ==========================================
EMAILS = [
    'frolovacrit83@gmail.com',
    'pnnioiih@gmail.com',
    'gasr.krenawi@gmail.com',
    'o6941834@gmail.com',
    'chellzbee19@gmail.com',
    'athaliaedina@gmail.com',
    'hannahbooboylan@gmail.com',
    'charliee567b@gmail.com',
    'rahimzardkoohi74@gmail.com'
]

PASSWORDS = [
    'eeeiofcjnqaojsjy',
    'mngdyifjlszqghxt',
    'crdowfvyxgfixnnz',
    'xuhdaiovjutdrwpq',
    'wwnvxukfqluvmgmb',
    'ecsiatpqnufzlfqp',
    'mmkajcrbsctwlqht',
    'hlkysbcqpfxdkrww',
    'olymgpzpgshdytgt'
]

VICTIMS = [
    'phishing@santander.co.uk',
    'smishing@santander.co.uk'
]

# ==========================================
# ====== نظام حماية الإيميلات ======
# ==========================================
EMAIL_STATUS_FILE = 'email_status.json'
email_status = {}
email_ban_times = {}

def load_email_status():
    global email_status
    if os.path.exists(EMAIL_STATUS_FILE):
        with open(EMAIL_STATUS_FILE, 'r') as f:
            email_status = json.load(f)
    else:
        email_status = {email: {'status': '✅ يعمل', 'banned_until': None, 'total_sent': 0, 'errors': 0} for email in EMAILS}
        save_email_status()

def save_email_status():
    with open(EMAIL_STATUS_FILE, 'w') as f:
        json.dump(email_status, f, indent=4)

load_email_status()

def check_email_health(email):
    """فحص صحة الإيميل وتحديث حالته"""
    if email not in email_status:
        email_status[email] = {'status': '✅ يعمل', 'banned_until': None, 'total_sent': 0, 'errors': 0}
        save_email_status()
        return
    
    # ✅ التحقق من انتهاء فترة الحظر
    if email_status[email].get('banned_until'):
        ban_time = datetime.fromisoformat(email_status[email]['banned_until'])
        if datetime.now() > ban_time:
            email_status[email]['status'] = '✅ يعمل'
            email_status[email]['banned_until'] = None
            email_status[email]['errors'] = 0
            save_email_status()
            bot.send_message(ADMIN_ID, f"🔄 {email} تم رفع الحظر تلقائياً")
            return
    
    # ✅ فحص الإيميل
    try:
        server = smtplib.SMTP('smtp.gmail.com', 587, timeout=10)
        server.starttls()
        server.login(email, PASSWORDS[EMAILS.index(email)])
        server.quit()
        email_status[email]['status'] = '✅ يعمل'
        email_status[email]['banned_until'] = None
        email_status[email]['errors'] = 0
        save_email_status()
    except smtplib.SMTPAuthenticationError:
        email_status[email]['status'] = '❌ كلمة مرور خاطئة'
        save_email_status()
    except Exception as e:
        # ✅ حظر تلقائي عند الخطأ
        if email_status[email]['status'] != '🚫 محظور':
            email_status[email]['status'] = '🚫 محظور'
            ban_until = datetime.now() + timedelta(minutes=30)
            email_status[email]['banned_until'] = ban_until.isoformat()
            email_status[email]['errors'] += 1
            save_email_status()
            bot.send_message(ADMIN_ID, f"🚫 {email} تم حظره تلقائياً لمدة 30 دقيقة")
            # ✅ إشعار بعد رفع الحظر
            threading.Timer(1800, notify_ban_removed, args=[email]).start()

def notify_ban_removed(email):
    """إشعار عند رفع الحظر"""
    if email in email_status and email_status[email].get('banned_until'):
        ban_time = datetime.fromisoformat(email_status[email]['banned_until'])
        if datetime.now() >= ban_time:
            bot.send_message(ADMIN_ID, f"🔄 {email} تم رفع الحظر تلقائياً (بعد 30 دقيقة)")

def get_email_dashboard():
    """لوحة حالة الإيميلات"""
    text = "📧 **حالة الإيميلات**\n\n"
    for email in EMAILS:
        status = email_status.get(email, {'status': '❓ غير معروف'})
        status_emoji = status.get('status', '❓')
        banned_until = status.get('banned_until')
        total_sent = status.get('total_sent', 0)
        errors = status.get('errors', 0)
        
        text += f"{status_emoji} `{email}`\n"
        text += f"   📤 مرسل: {total_sent} | ❌ أخطاء: {errors}\n"
        if banned_until:
            ban_time = datetime.fromisoformat(banned_until)
            remaining = (ban_time - datetime.now()).seconds // 60
            text += f"   ⏳ رفع الحظر بعد: {remaining} دقيقة\n"
        text += "\n"
    return text

# ==========================================
# ====== توليد مواضيع ======
# ==========================================
def generate_subjects():
    subjects = []
    words = [
        ['Impersonation', 'Impersonating', 'Fake', 'Fraudulent', 'Counterfeit', 'Bogus', 'Deceptive', 'Phony'],
        ['Investment', 'Financial', 'Banking', 'Money', 'Capital'],
        ['Scam', 'Fraud', 'Scheme', 'Racket', 'Swindle'],
        ['Abusing', 'Using', 'Misusing', 'Exploiting', 'Stealing'],
        ['Santander Brand', 'Santander Name', 'Santander Logo', 'Santander Identity', 'Santander'],
        ['Phishing', 'Spoofing', 'Cloning', 'Fabrication', 'Manipulation'],
        ['Email', 'Website', 'App', 'Profile', 'Channel', 'Bot'],
        ['Customers', 'Users', 'Investors', 'Clients', 'Public'],
        ['Theft', 'Loss', 'Damage', 'Compromise', 'Exposure']
    ]
    for _ in range(300):
        num_cats = random.randint(4, 7)
        selected = random.sample(range(len(words)), k=num_cats)
        parts = [random.choice(words[i]) for i in selected]
        subjects.append(' '.join(parts))
    return subjects

# ==========================================
# ====== دالة الإرسال مع نظام الحماية ======
# ==========================================
def send_emails(email, password, victim, message_body, subjects, task_id):
    try:
        # ✅ التحقق من حالة الإيميل قبل الإرسال
        if email in email_status:
            if email_status[email].get('status') == '🚫 محظور':
                return False, f"{email} محظور"
            if email_status[email].get('status') == '❌ كلمة مرور خاطئة':
                return False, f"{email} كلمة مرور خاطئة"
        
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()
            server.login(email, password)

            for i in range(1, 301):
                # ✅ التحقق من الإيقاف المؤقت
                if task_id in pause_events and pause_events[task_id]:
                    while pause_events[task_id]:
                        time.sleep(1)
                
                # ✅ التحقق من الإيقاف الكامل
                if task_id in running_tasks and not running_tasks[task_id]:
                    return False, "تم الإيقاف"
                
                try:
                    delay = random.randint(30, 90)
                    
                    if task_id in tasks:
                        tasks[task_id]['current_delay'] = delay
                        tasks[task_id]['sent'] = tasks[task_id].get('sent', 0) + 1
                        save_tasks(tasks)
                    
                    msg = MIMEMultipart()
                    msg['From'] = email
                    msg['To'] = victim
                    msg['Subject'] = subjects[i-1]
                    msg.attach(MIMEText(message_body, 'plain'))
                    server.sendmail(email, victim, msg.as_string())
                    
                    # ✅ تحديث إحصائيات الإيميل
                    if email in email_status:
                        email_status[email]['total_sent'] = email_status[email].get('total_sent', 0) + 1
                        save_email_status()
                    
                    time.sleep(delay)
                    
                except smtplib.SMTPAuthenticationError:
                    email_status[email]['status'] = '❌ كلمة مرور خاطئة'
                    save_email_status()
                    return False, f"{email} كلمة مرور خاطئة"
                    
                except Exception as e:
                    # ✅ حظر تلقائي عند الخطأ
                    email_status[email]['status'] = '🚫 محظور'
                    ban_until = datetime.now() + timedelta(minutes=30)
                    email_status[email]['banned_until'] = ban_until.isoformat()
                    email_status[email]['errors'] = email_status[email].get('errors', 0) + 1
                    save_email_status()
                    bot.send_message(ADMIN_ID, f"🚫 {email} تم حظره تلقائياً لمدة 30 دقيقة")
                    return False, f"{email} تم حظره"

            return True, "اكتمل"
    except Exception as e:
        return False, str(e)

# ==========================================
# ====== بقية الكود (نفسه مع إضافة زر الحماية) ======
# ==========================================
TASKS_FILE = 'tasks.json'
running_tasks = {}
pause_events = {}

def load_tasks():
    if os.path.exists(TASKS_FILE):
        with open(TASKS_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_tasks(tasks):
    with open(TASKS_FILE, 'w') as f:
        json.dump(tasks, f, indent=4)

tasks = load_tasks()

# ==========================================
# ====== لوحة التحكم ======
# ==========================================
def create_dashboard(task_id, task_data):
    start_time = datetime.fromisoformat(task_data['started'])
    elapsed = (datetime.now() - start_time).total_seconds()
    hours = int(elapsed // 3600)
    minutes = int((elapsed % 3600) // 60)
    seconds = int(elapsed % 60)
    
    total = task_data.get('total', 1)
    sent = task_data.get('sent', 0)
    progress = int((sent / total) * 100) if total > 0 else 0
    
    bar_length = 20
    filled = int(progress / 100 * bar_length)
    progress_bar = '█' * filled + '░' * (bar_length - filled)
    
    # ✅ عدد الإيميلات المحظورة
    banned_count = sum(1 for s in email_status.values() if s.get('status') == '🚫 محظور')
    
    dashboard = f"""
🔥 الإحصائيات

العملية: {task_id}
الرابط: {task_data.get('link', '')}
الحالة: {task_data.get('status', '⏳ انتظار')}

التقدم: {progress}%
[{progress_bar}]

الإجمالي: {total} إيميل
المرسل: {sent} إيميل
المتبقي: {total - sent} إيميل

الوقت المستغرق: {hours:02d}:{minutes:02d}:{seconds:02d}
وقت الانتظار: {task_data.get('current_delay', 0)} ثانية

🚫 إيميلات محظورة: {banned_count}
"""
    return dashboard

def get_control_keyboard(task_id):
    keyboard = types.InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        types.InlineKeyboardButton('⏸️ إيقاف مؤقت', callback_data=f'pause_{task_id}'),
        types.InlineKeyboardButton('▶️ استئناف', callback_data=f'resume_{task_id}')
    )
    keyboard.add(
        types.InlineKeyboardButton('🛑 إيقاف كامل', callback_data=f'stop_{task_id}'),
        types.InlineKeyboardButton('🔗 تغيير الرابط', callback_data=f'change_link_{task_id}')
    )
    keyboard.add(
        types.InlineKeyboardButton('🛡️ حالة الإيميلات', callback_data='email_protection')
    )
    return keyboard

# ==========================================
# ====== تحديث تلقائي ======
# ==========================================
def auto_update_stats(task_id, message_id):
    last_dashboard = ""
    
    while True:
        try:
            # ✅ تحديث حالة الإيميلات كل دقيقة
            if int(time.time()) % 60 == 0:
                for email in EMAILS:
                    if email in email_status and email_status[email].get('status') == '🚫 محظور':
                        check_email_health(email)
            
            task_data = tasks.get(task_id)
            if not task_data:
                break
            if task_data.get('status') in ['✅ اكتمل', '🛑 تم الإيقاف']:
                dashboard = create_dashboard(task_id, task_data)
                try:
                    bot.edit_message_text(
                        dashboard,
                        ADMIN_ID,
                        message_id,
                        parse_mode='HTML',
                        reply_markup=None
                    )
                except Exception as e:
                    print(f"Final update error: {e}")
                break
            
            dashboard = create_dashboard(task_id, task_data)
            keyboard = get_control_keyboard(task_id)
            
            if dashboard != last_dashboard:
                try:
                    bot.edit_message_text(
                        dashboard,
                        ADMIN_ID,
                        message_id,
                        parse_mode='HTML',
                        reply_markup=keyboard
                    )
                    last_dashboard = dashboard
                except Exception as e:
                    print(f"Update error: {e}")
            
            time.sleep(2)
            
        except Exception as e:
            print(f"Update error: {e}")
            time.sleep(2)

# ==========================================
# ====== بدء الهجوم ======
# ==========================================
def start_attack(link, task_id, message_id):
    running_tasks[task_id] = True
    pause_events[task_id] = False
    
    tasks[task_id]['status'] = 'جاري التنفيذ'
    tasks[task_id]['link'] = link
    save_tasks(tasks)
    
    message_body = f'''Hello,

This Telegram account is impersonating the Official Santander Bank account by using its name and logo to promote a fraudulent investment scheme. It deceives users with fake financial offers and poses a serious risk to the public. Please report this account to Telegram immediately and request that it be permanently labeled as Fake/Scam and removed to prevent further fraudulent activity.

Account Link:
{link}'''
    
    subjects = generate_subjects()
    total = len(EMAILS) * len(VICTIMS) * 300
    tasks[task_id]['total'] = total
    tasks[task_id]['sent'] = 0
    tasks[task_id]['current_delay'] = 0
    save_tasks(tasks)
    
    update_thread = threading.Thread(target=auto_update_stats, args=(task_id, message_id))
    update_thread.daemon = True
    update_thread.start()
    
    with ThreadPoolExecutor(max_workers=len(EMAILS)) as executor:
        futures = []
        for idx, (email, password) in enumerate(zip(EMAILS, PASSWORDS)):
            for victim in VICTIMS:
                future = executor.submit(
                    send_emails,
                    email, password, victim, message_body,
                    subjects, task_id
                )
                futures.append(future)
        
        for future in as_completed(futures):
            try:
                result, msg = future.result()
            except Exception as e:
                print(f'💀 Error: {e}')
    
    if task_id in running_tasks and running_tasks[task_id]:
        tasks[task_id]['status'] = '✅ اكتمل'
    else:
        tasks[task_id]['status'] = '🛑 تم الإيقاف'
    
    save_tasks(tasks)

# ==========================================
# ====== أزرار البوت ======
# ==========================================
def get_main_keyboard():
    keyboard = types.InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        types.InlineKeyboardButton('🚀 بدء هجوم', callback_data='new_attack'),
        types.InlineKeyboardButton('📊 إحصائيات', callback_data='show_stats')
    )
    keyboard.add(
        types.InlineKeyboardButton('🛡️ حالة الإيميلات', callback_data='email_protection')
    )
    return keyboard

def get_back_keyboard():
    keyboard = types.InlineKeyboardMarkup(row_width=1)
    keyboard.add(types.InlineKeyboardButton('🔙 رجوع', callback_data='back'))
    return keyboard

# ==========================================
# ====== أوامر البوت ======
# ==========================================
@bot.message_handler(commands=['start'])
def start(message):
    user_id = str(message.from_user.id)
    if user_id != ADMIN_ID:
        bot.reply_to(message, "❌ غير مصرح")
        return
    
    bot.reply_to(message, 
        "🔥 بوت الإرسال المتقدم\nاختر الأمر المناسب",
        parse_mode='HTML',
        reply_markup=get_main_keyboard()
    )

@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    user_id = str(call.from_user.id)
    if user_id != ADMIN_ID:
        bot.answer_callback_query(call.id, "❌ غير مصرح")
        return
    
    if call.data == 'new_attack':
        bot.edit_message_text(
            "📎 أرسل رابط الحساب:",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=get_back_keyboard()
        )
        bot.register_next_step_handler(call.message, get_link)
    
    elif call.data == 'show_stats':
        if not tasks:
            bot.answer_callback_query(call.id, "❌ لا توجد عمليات")
            return
        last_task = list(tasks.keys())[-1]
        dashboard = create_dashboard(last_task, tasks[last_task])
        msg = bot.send_message(call.message.chat.id, dashboard, parse_mode='HTML')
        update_thread = threading.Thread(target=auto_update_stats, args=(last_task, msg.message_id))
        update_thread.daemon = True
        update_thread.start()
    
    elif call.data == 'email_protection':
        # ✅ فحص جميع الإيميلات
        bot.edit_message_text(
            "⏳ جاري فحص الإيميلات...",
            call.message.chat.id,
            call.message.message_id
        )
        for email in EMAILS:
            check_email_health(email)
        dashboard = get_email_dashboard()
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        keyboard.add(types.InlineKeyboardButton('🔙 رجوع', callback_data='back'))
        bot.edit_message_text(
            dashboard,
            call.message.chat.id,
            call.message.message_id,
            parse_mode='Markdown',
            reply_markup=keyboard
        )
    
    elif call.data == 'back':
        bot.edit_message_text(
            "🔥 بوت الإرسال المتقدم\nاختر الأمر المناسب",
            call.message.chat.id,
            call.message.message_id,
            parse_mode='HTML',
            reply_markup=get_main_keyboard()
        )
    
    elif call.data.startswith('pause_'):
        task_id = call.data.replace('pause_', '')
        if task_id in pause_events:
            pause_events[task_id] = True
            bot.answer_callback_query(call.id, "⏸️ تم الإيقاف المؤقت")
    
    elif call.data.startswith('resume_'):
        task_id = call.data.replace('resume_', '')
        if task_id in pause_events:
            pause_events[task_id] = False
            bot.answer_callback_query(call.id, "▶️ تم الاستئناف")
    
    elif call.data.startswith('stop_'):
        task_id = call.data.replace('stop_', '')
        if task_id in running_tasks:
            running_tasks[task_id] = False
            bot.answer_callback_query(call.id, "🛑 تم الإيقاف الكامل")
            tasks[task_id]['status'] = '🛑 تم الإيقاف'
            save_tasks(tasks)
    
    elif call.data.startswith('change_link_'):
        task_id = call.data.replace('change_link_', '')
        bot.edit_message_text(
            "📎 أرسل الرابط الجديد:",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=get_back_keyboard()
        )
        bot.register_next_step_handler(call.message, change_link, task_id)

def get_link(message):
    link = message.text.strip()
    
    if not (link.startswith('https://t.me/') or 
            link.startswith('t.me/') or 
            link.startswith('https://telegram.me/') or 
            link.startswith('telegram.me/')):
        bot.reply_to(message, "❌ رابط غير صحيح")
        return
    
    if link.startswith('t.me/'):
        link = 'https://' + link
    elif link.startswith('telegram.me/'):
        link = 'https://t.me/' + link[12:]
    
    task_id = f"TASK_{int(time.time())}"
    tasks[task_id] = {
        'link': link,
        'status': '⏳ انتظار',
        'started': datetime.now().isoformat(),
        'total': 0,
        'sent': 0,
        'current_delay': 0
    }
    save_tasks(tasks)
    
    dashboard = create_dashboard(task_id, tasks[task_id])
    msg = bot.reply_to(message, dashboard, parse_mode='HTML')
    
    thread = threading.Thread(target=start_attack, args=(link, task_id, msg.message_id))
    thread.daemon = True
    thread.start()

def change_link(message, task_id):
    new_link = message.text.strip()
    
    if not (new_link.startswith('https://t.me/') or 
            new_link.startswith('t.me/') or 
            new_link.startswith('https://telegram.me/') or 
            new_link.startswith('telegram.me/')):
        bot.reply_to(message, "❌ رابط غير صحيح")
        return
    
    if new_link.startswith('t.me/'):
        new_link = 'https://' + new_link
    elif new_link.startswith('telegram.me/'):
        new_link = 'https://t.me/' + new_link[12:]
    
    if task_id in tasks:
        tasks[task_id]['link'] = new_link
        save_tasks(tasks)
        bot.reply_to(message, f"✅ تم تغيير الرابط إلى:\n{new_link}")

# ==========================================
# ====== تشغيل البوت ======
# ==========================================
print("🔥 البوت شغال مع نظام حماية متقدم...")
print(f"👑 المطور: {ADMIN_ID}")
print(f"📧 عدد الإيميلات: {len(EMAILS)}")
print("🛡️ نظام الحماية: مفعل (حظر تلقائي 30 دقيقة)")
print("=" * 50)
bot.infinity_polling()