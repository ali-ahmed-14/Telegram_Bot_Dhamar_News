import asyncio
import ctypes
import json
import os
import sys
import time
from datetime import datetime
from telethon import TelegramClient, events, functions

# تحديد مجلد العمل ليكون دائماً مجلد البرنامج التنفيذي
if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

os.chdir(BASE_DIR)


# تسجيل المخرجات في ملف bot.log ليعمل في الخلفية بنجاح وبدون نافذة موجه أوامر
class Logger:
    MAX_LOG_SIZE = 5 * 1024 * 1024  # 5 ميجابايت

    def __init__(self, filename):
        self.filename = filename
        self.terminal = sys.stdout

    def _rotate_if_needed(self):
        try:
            if os.path.exists(self.filename) and os.path.getsize(self.filename) > self.MAX_LOG_SIZE:
                backup = self.filename + ".old"
                if os.path.exists(backup):
                    os.remove(backup)
                os.rename(self.filename, backup)
        except Exception:
            pass

    def write(self, message):
        if self.terminal:
            try:
                self.terminal.write(message)
            except Exception:
                pass
        if message.strip():
            timestamp = datetime.now().strftime("[%Y-%m-%d %H:%M:%S] ")
            formatted = f"{timestamp}{message.strip()}\n"
        else:
            formatted = message
        try:
            self._rotate_if_needed()
            with open(self.filename, "a", encoding="utf-8") as f:
                f.write(formatted)
        except Exception:
            pass

    def flush(self):
        if self.terminal:
            try:
                self.terminal.flush()
            except Exception:
                pass


log_file = os.path.join(BASE_DIR, "bot.log")
sys.stdout = Logger(log_file)
sys.stderr = sys.stdout

# تحميل الإعدادات من ملف config.json (أو من متغيرات البيئة)
CONFIG_FILE = os.path.join(BASE_DIR, "config.json")


def load_config():
    config = {}
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            config = json.load(f)

    api_id_val = config.get("api_id") or os.environ.get("TELEGRAM_API_ID")
    api_hash_val = config.get("api_hash") or os.environ.get("TELEGRAM_API_HASH")

    if not api_id_val or not api_hash_val:
        raise RuntimeError(
            "لم يتم العثور على api_id أو api_hash! "
            "يرجى إنشاء ملف config.json (بناءً على config.example.json) بجانب البرنامج."
        )

    return {
        "api_id": int(api_id_val),
        "api_hash": str(api_hash_val),
        "source_channels": config.get("source_channels", ["almasirah2", "Mukhtarat21"]),
        "target_channel": config.get("target_channel", "dhamarnews0"),
    }


_config = load_config()

# إعدادات الحساب
api_id = _config["api_id"]
api_hash = _config["api_hash"]

# القنوات المصدر
source_channels = _config["source_channels"]

# القناة الهدف
target_channel = _config["target_channel"]

# مسار ملف الجلسة
session_path = os.path.join(BASE_DIR, "user_sessions")

# خوادم التحقق من توفر اتصال فعلي بالإنترنت (تيليجرام + خوادم عامة)
INTERNET_CHECK_HOSTS = [
    ("149.154.167.50", 443),  # Telegram DC2
    ("149.154.167.91", 443),  # Telegram DC4
    ("1.1.1.1", 443),         # Cloudflare
    ("8.8.8.8", 53),          # Google DNS
]

# إعدادات الفحص وإعادة الاتصال
INTERNET_RETRY_INTERVAL = 5     # ثوانٍ بين كل فحص لعودة الإنترنت
WATCHDOG_INTERVAL = 30          # ثوانٍ بين كل فحص لصحة الاتصال بتيليجرام
WATCHDOG_PING_TIMEOUT = 10      # مهلة استجابة خادم تيليجرام بالثواني
WATCHDOG_MAX_FAILURES = 2       # عدد الإخفاقات المتتالية قبل فرض إعادة الاتصال


def acquire_single_instance_lock():
    """منع تشغيل أكثر من نسخة من البوت في نفس الوقت لتجنب قفل قاعدة بيانات الجلسة"""
    try:
        kernel32 = ctypes.windll.kernel32
        mutex = kernel32.CreateMutexW(None, False, "Local\\TelegramForwarderBot_DhamarNews_Mutex")
        if not mutex:
            return True
        # ERROR_ALREADY_EXISTS = 183
        if kernel32.GetLastError() == 183:
            kernel32.CloseHandle(mutex)
            return None
        return mutex
    except Exception:
        return True


def modify_message(original_message, source_username):
    """
    تعديل نص الرسالة حسب القناة المصدر
    """

    # الكلمات والتواقيع المشتركة
    unwanted_words = [
        "Almasirah.net.ye",
        "ⓣ.me/almasirah2",
    ]

    # توقيع قناة مختارات
    if source_username.lower() == "mukhtarat21":
        unwanted_words.extend([
            "🔹 t.me/Mukhtarat21",
            "t.me/Mukhtarat21",
            "@Mukhtarat21",
            "🔹 @Mukhtarat21",
        ])

    # حذف الكلمات
    for word in unwanted_words:
        original_message = original_message.replace(word, "")

    # إزالة الأسطر الفارغة
    lines = []
    for line in original_message.splitlines():
        line = line.strip()
        if line:
            lines.append(line)

    original_message = "\n".join(lines)

    # إضافة توقيع ذمار نيوز
    return f"""{original_message}

                            #ذمار_نيوز
https://t.me/dhamarnews0"""


# ==========================
# الرسائل العادية
# ==========================
async def forward_message(event):
    # إذا كانت الرسالة جزءاً من ألبوم نتجاهلها
    if event.message.grouped_id:
        return

    try:
        chat = await event.get_chat()
        source_username = chat.username or ""

        original_message = event.message.message or ""
        modified_message = modify_message(original_message, source_username)

        if event.message.media:
            await event.client.send_file(
                target_channel,
                event.message.media,
                caption=modified_message,
                link_preview=False
            )
        else:
            await event.client.send_message(
                target_channel,
                modified_message,
                link_preview=False
            )

        print(f"✓ تم نقل رسالة من @{source_username}")

    except Exception as e:
        print(f"حدث خطأ أثناء نقل الرسالة: {e}")


# ==========================
# الألبومات
# ==========================
async def forward_album(event):
    try:
        chat = await event.get_chat()
        source_username = chat.username or ""

        # نص الألبوم
        original_message = event.text or ""
        modified_message = modify_message(original_message, source_username)

        # جمع جميع الوسائط
        media = [msg.media for msg in event.messages]

        # إرسال الألبوم كاملاً
        await event.client.send_file(
            target_channel,
            media,
            caption=modified_message,
            link_preview=False
        )

        print(
            f"✓ تم نقل ألبوم من @{source_username} ({len(media)} ملفات)"
        )

    except Exception as e:
        print(f"حدث خطأ أثناء نقل الألبوم: {e}")


# ==========================
# فحص الإنترنت ومراقبة الاتصال
# ==========================
async def has_internet(timeout=3.0):
    """التحقق من وجود اتصال فعلي بالإنترنت"""
    for host, port in INTERNET_CHECK_HOSTS:
        try:
            _, writer = await asyncio.wait_for(
                asyncio.open_connection(host, port),
                timeout=timeout
            )
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass
            return True
        except Exception:
            continue
    return False


async def wait_for_internet():
    """الانتظار بصمت حتى يتوفر اتصال بالإنترنت"""
    logged_waiting = False
    while not await has_internet():
        if not logged_waiting:
            print("⏳ لا يوجد اتصال بالإنترنت حالياً، في انتظار عودة الاتصال...")
            logged_waiting = True
        await asyncio.sleep(INTERNET_RETRY_INTERVAL)

    if logged_waiting:
        print("🌐 تم اكتشاف اتصال بالإنترنت، جاري الاتصال بتيليجرام...")


async def connection_watchdog(client, stop_event):
    """
    مراقبة دورية لصحة الاتصال بتيليجرام (Ping).
    إذا انقطع الإنترنت أو تجمّد الاتصال (مثل بعد وضع السكون أو تغيير الشبكة)
    يتم فصل العميل لإجبار الحلقة الرئيسية على إعادة الاتصال بنظافة فور عودة الإنترنت.
    """
    consecutive_failures = 0
    while not stop_event.is_set():
        try:
            await asyncio.wait_for(stop_event.wait(), timeout=WATCHDOG_INTERVAL)
            break
        except asyncio.TimeoutError:
            pass

        if stop_event.is_set():
            break

        try:
            if not client.is_connected():
                consecutive_failures += 1
            else:
                ping_id = int(time.time() * 1000) & 0x7FFFFFFFFFFFFFFF
                await asyncio.wait_for(
                    client(functions.PingRequest(ping_id=ping_id)),
                    timeout=WATCHDOG_PING_TIMEOUT
                )
                if consecutive_failures > 0:
                    print("✓ عاد الاتصال بتيليجرام واستقر بنجاح.")
                consecutive_failures = 0
        except Exception:
            consecutive_failures += 1
            if consecutive_failures == 1:
                print("⚠ تم رصد ضعف أو انقطاع في الاتصال، جاري التحقق...")

        if consecutive_failures >= WATCHDOG_MAX_FAILURES:
            print("⚠ تم تأكيد انقطاع أو تجمد الاتصال، جاري إعادة الاتصال تلقائياً...")
            try:
                await client.disconnect()
            except Exception:
                pass
            break


def create_client():
    """إنشاء عميل Telethon بإعدادات إعادة اتصال تلقائية قوية وربط المعالجات"""
    client = TelegramClient(
        session_path,
        api_id,
        api_hash,
        connection_retries=None,
        retry_delay=5,
        auto_reconnect=True,
        timeout=15,
        request_retries=5,
    )
    client.add_event_handler(forward_message, events.NewMessage(chats=source_channels))
    client.add_event_handler(forward_album, events.Album(chats=source_channels))
    return client


async def run_bot_forever():
    """الحلقة الدائمة لتشغيل البوت والتعافي التلقائي بعد أي انقطاع"""
    print("🚀 بدء تشغيل البوت (وضع المراقبة الدائمة والتعافي التلقائي)...")

    while True:
        # 1. انتظار توفر اتصال فعلي بالإنترنت قبل محاولة الاتصال بتيليجرام
        await wait_for_internet()

        client = None
        watchdog_task = None
        stop_event = asyncio.Event()

        try:
            client = create_client()
            print("جاري الاتصال بخوادم تيليجرام...")
            await asyncio.wait_for(client.connect(), timeout=30)

            if not await client.is_user_authorized():
                if not getattr(sys, "frozen", False) and sys.stdin and sys.stdin.isatty():
                    await client.start()
                else:
                    print(
                        "⚠ خطأ: ملف الجلسة غير مسجل الدخول! يرجى تشغيل telegram_bot.py يدوياً من الطرفية لتسجيل الدخول."
                    )
                    await asyncio.sleep(60)
                    continue

            # التحقق من الجاهزية وتحديث كيانات القنوات المصدر والهدف لضمان وصول التحديثات
            me = await asyncio.wait_for(client.get_me(), timeout=20)
            for ch in source_channels + [target_channel]:
                try:
                    await asyncio.wait_for(client.get_entity(ch), timeout=15)
                except Exception as entity_err:
                    print(f"تنبيه: تعذر تحديث معلومات القناة @{ch}: {entity_err}")

            user_label = me.username or me.first_name or "المستخدم"
            print(f"✓ تم الاتصال بتيليجرام بنجاح ({user_label})، البوت يراقب القنوات الآن...")

            # بدء مراقب صحة الاتصال
            watchdog_task = asyncio.create_task(connection_watchdog(client, stop_event))

            # الاستمرار بالعمل حتى حدوث انقطاع غير قابل للاسترداد الداخلي
            await client.run_until_disconnected()
            print("⚠ تم فصل الاتصال عن تيليجرام، ستتم إعادة المحاولة تلقائياً...")

        except asyncio.CancelledError:
            break
        except Exception as err:
            print(f"⚠ حدث خطأ في الاتصال: {err} — ستتم إعادة المحاولة تلقائياً...")
        finally:
            stop_event.set()
            if watchdog_task:
                watchdog_task.cancel()
                try:
                    await watchdog_task
                except BaseException:
                    pass
            if client:
                try:
                    await client.disconnect()
                except Exception:
                    pass

        await asyncio.sleep(INTERNET_RETRY_INTERVAL)


if __name__ == "__main__":
    mutex_handle = acquire_single_instance_lock()
    if mutex_handle is None:
        print("ℹ توجد نسخة أخرى من البوت تعمل بالفعل في الخلفية، تم إنهاء النسخة المكررة.")
        sys.exit(0)

    try:
        asyncio.run(run_bot_forever())
    except KeyboardInterrupt:
        print("تم إيقاف البوت بواسطة المستخدم.")
    except Exception as fatal_err:
        print(f"حدث خطأ غير متوقع: {fatal_err}")