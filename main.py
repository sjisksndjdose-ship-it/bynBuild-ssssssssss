import os
import re
import sys
import copy
import json
import time
import glob
import random
import atexit
import base64
import signal
import hashlib
import secrets
import traceback
import asyncio
import difflib
import threading
import subprocess
from html import escape as هروب


# ================= ENV =================
def _تحميل_env():
    مسار = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if not os.path.exists(مسار):
        return
    try:
        with open(مسار, encoding="utf-8") as f:
            for سطر in f:
                سطر = سطر.strip()
                if not سطر or سطر.startswith("#") or "=" not in سطر:
                    continue
                مفتاح, قيمة = سطر.split("=", 1)
                مفتاح = مفتاح.strip()
                قيمة = قيمة.strip().strip('"').strip("'")
                if مفتاح and مفتاح not in os.environ:
                    os.environ[مفتاح] = قيمة
    except Exception:
        pass


_تحميل_env()


# ================= AUTO-INSTALLER =================
def install_dependencies():
    for lib in ("telethon", "requests"):
        try:
            __import__(lib)
        except ImportError:
            print(f"[*] تثبيت المكتبة الناقصة: {lib} ...", flush=True)
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", "-U", lib])
            except subprocess.CalledProcessError as e:
                print(f"[!] فشل تثبيت {lib}: {e}", flush=True)
                sys.exit(1)


install_dependencies()

import requests
from requests.adapters import HTTPAdapter
from telethon import TelegramClient, functions, types, errors
from telethon.sessions import StringSession
from telethon.tl.functions.account import ReportPeerRequest


# ================= CONFIGURATION =================
TOKEN = os.getenv("BOT_TOKEN", "9020696034:AAH0Sw-qCbB2bF6H_s1dQsiigUC4qbNfyzU").strip()

SESSION_KEY = os.getenv("SESSION_KEY", "").strip()

API = f"https://api.telegram.org/bot{TOKEN}/"


def _رقم_env(اسم, افتراضي):
    try:
        return int(str(os.getenv(اسم, "")).strip() or افتراضي)
    except (TypeError, ValueError):
        return int(افتراضي)


OWNER_ID = _رقم_env("OWNER_ID", 266924394)
DEV_URL = "https://t.me/yokairos"

قناة_الاشتراك = (os.getenv("FORCE_CHANNEL") or "").strip().lstrip("@")
قناة_عرض = ("@" + قناة_الاشتراك) if قناة_الاشتراك else ""
قناة_رابط = f"https://t.me/{قناة_الاشتراك}" if قناة_الاشتراك else ""

مدة_تحقق = 20
مدة_سماح_الإعادة = 3
مدة_تثبيت_معرف_القناة = 6 * 3600
مهلة_فحص_العضوية = 8
مدة_كاش_عضوية = 30

اقصى_أهداف_بلاغ = 200

اقصى_بلاغات = 1000
اقصى_بلاغات_مطور = 1000000

BOT_ID = 0

DEFAULT_API_ID = _رقم_env("DEFAULT_API_ID", 2040)
DEFAULT_API_HASH = os.getenv("DEFAULT_API_HASH", "b18441a1ff607e10a989891a5462e627").strip()

POLL_TIMEOUT = 25

ملف_الحسابات = "Accounts.json"
ملف_الحسابات_القديم = "tg_accounts.json"
ملف_الحسابات_القديم2 = "the_accounts.json"
ملف_الاحصائيات = "user_stats.json"
ملف_الإعدادات_القديم = "user_settings.json"
ملف_الاشتراك_الاجباري = "force_config.json"
ملف_مستخدمي_البوت = "bot_users.json"
ملف_محادثات_البوت = "bot_chats.json"
ملف_القفل = ".bot_instance.lock"

مجلد_الإعدادات = "settings"

_مجلد = os.path.dirname(os.path.abspath(__file__))
ملف_أصول_الأزرار = os.path.join(_مجلد, "shared_assets.json")
ملف_أصول_الترحيب = os.path.join(_مجلد, "shared_assets2.json")
ملف_أصول_الذيل = os.path.join(_مجلد, "shared_assets3.json")
ملف_أصول_التحذير = os.path.join(_مجلد, "shared_assets4.json")
ملف_أصول_اضافة_روابط = os.path.join(_مجلد, "shared_assets5.json")
ملف_أصول_المخالفة_والعدد = os.path.join(_مجلد, "shared_assets6.json")
ملف_أصول_الكليشه = os.path.join(_مجلد, "shared_assets8.json")
ملف_أصول_المعلومات = os.path.join(_مجلد, "shared_assets9.json")
ملف_أصول_التأخير = os.path.join(_مجلد, "shared_assets10.json")
ملف_أصول_الحذف = os.path.join(_مجلد, "shared_assets11.json")
ملف_أصول_البدء = os.path.join(_مجلد, "shared_assets12.json")
ملف_أصول_الرجوع = os.path.join(_مجلد, "shared_assets13.json")
ملف_أصول_المطور = os.path.join(_مجلد, "shared_assets14.json")
ملف_أصول_حساباتي = os.path.join(_مجلد, "shared_assets15.json")

ملاحظة_افتراضية = "مخالفة لشروط استخدام تيليجرام"
ادنى_سليب = 5.0
اقصى_سليب = 3600.0
حد_الحسابات = 50
اقصى_معرفات_بالطلب = 100
اقصى_انتظار_فلود = 900
مدة_بقاء_الحالة = 6 * 3600
اقصى_تخطي = 40

مهلة_فحص_الوجهة = 120
مهلة_البلاغ = 120
مهلة_الاتصال = 60
مهلة_النبض = 900
اقصى_محاولات_بلاغ = 3
اقصى_إشعارات = 5000
فاصل_فحص_الجلسات = 1800

مدة_رسالة_موجود = 1.0

خطوات_محفوظة = (
    "DASHBOARD",
    "WAITING_LINKS",
    "WAITING_TEMPLATE",
    "WAITING_COUNT",
    "WAITING_SLEEP",
    "WAITING_FSUB",
    "WAITING_JOIN_LINK",
)

تأخير_انضمام_أدنى = 5
تأخير_انضمام_أقصى = 10
اقصى_روابط_انضمام = 30

عدد_الذيل = 10
رمز_ترحيب = ""

سبب = "reason"
مباشر = "direct"

حالات_إيقاف = ("محظورة", "محذوفة", "كل_محذوف")

RUNNING = True

STYLE = os.getenv("BUTTON_STYLE", "primary")
if STYLE not in ("primary", "success", "danger"):
    STYLE = "primary"
استخدم_الالوان = True

ICON = ""
ICON_نص = ""
ICON_ذيل = ""
ICON_تحذير = ""
ICON_روابط = ""
ICON_مخالفة = ""
ICON_كليشه = ""
ICON_معلومات = ""
ICON_تأخير = ""
ICON_حذف = ""
ICON_بدء = ""
ICON_رجوع = ""
ICON_مطور = ""
ICON_حساباتي = ""
استخدم_الملصق = True

HTTP = requests.Session()
HTTP.headers.update({"Connection": "keep-alive"})
try:
    _مهايئ = HTTPAdapter(pool_connections=64, pool_maxsize=64, max_retries=0)
    HTTP.mount("https://", _مهايئ)
    HTTP.mount("http://", _مهايئ)
except Exception:
    pass


def اقصى_بلاغات_للمستخدم(user_id):
    try:
        if int(user_id) == OWNER_ID:
            return اقصى_بلاغات_مطور
    except (TypeError, ValueError):
        pass
    return اقصى_بلاغات

اطفال = {
    "إساءة جنسية للأطفال": سبب,
    "اعتداء جنسي على الأطفال": سبب,
}

القائمة = {
    "لم يعجبني": مباشر,
    "إساءة للأطفال": اطفال,
    "عنف": {
        "إهانات أو معلومات مضللة": سبب,
        "رسومات أو محتوى مشبوه": سبب,
        "عنف شديد، تشريح": سبب,
        "خطاب أو رموز كراهية": سبب,
        "دعوة للعنف": سبب,
        "جريمة منظمة": سبب,
        "إرهاب": سبب,
        "إساءة لحيوان": سبب,
    },
    "سلع وخدمات غير قانونية": {
        "أسلحة": سبب,
        "مخدرات": سبب,
        "وثائق مزيفة": سبب,
        "مال مزيف": سبب,
        "أدوات وبرامج اختراق": سبب,
        "بضائع مزيفة": سبب,
        "سلع وخدمات أخرى": سبب,
    },
    "محتوى للكبار غير قانوني": {
        "إساءة للأطفال": اطفال,
        "خدمات جنسية غير مصرّح بها": سبب,
        "إساءة لحيوان": سبب,
        "صور جنسية دون موافقة": سبب,
        "إباحية": سبب,
        "محتوى جنسي غير قانوني آخر": سبب,
    },
    "معلومات خاصة": {
        "صور خاصة": سبب,
        "رقم الهاتف": سبب,
        "العنوان": سبب,
        "وثائق أو بيانات مسروقة": سبب,
        "معلومات شخصية أخرى": سبب,
    },
    "نصب أو احتيال": {
        "انتحال شخصية": سبب,
        "مطالبات مالية خادعة أو غير واقعية": سبب,
        "برامج ضارة أو تصيّد": سبب,
        "بائع أو منتج أو خدمة احتيالية": سبب,
    },
    "حقوق النشر": سبب,
    "إزعاج": {
        "إهانات أو معلومات مضللة": سبب,
        "ترويج لمحتوى غير قانوني": سبب,
        "الترويج لمحتوى آخر": سبب,
    },
    "أخرى": {
        "لم يعجبني": سبب,
        "معلومات مزيفة أو تشهير": سبب,
        "محتوى للكبار غير قانوني": سبب,
        "سلع وخدمات غير قانونية": سبب,
        "شيء آخر": مباشر,
    },
    "ليس مخالفاً، ولكن يجب إزالته": مباشر,
}

مرادفات = {
    "لم يعجبني": ["not like this", "dont like this", "dislike"],
    "إساءة للأطفال": ["child abuse", "child sexual abuse", "children"],
    "عنف": ["violence"],
    "إهانات أو معلومات مضللة": ["misleading", "harassment"],
    "رسومات أو محتوى مشبوه": ["graphic", "suspicious content"],
    "عنف شديد، تشريح": ["graphic violence", "gore"],
    "خطاب أو رموز كراهية": ["hate speech", "hate"],
    "دعوة للعنف": ["violence calls", "call for violence"],
    "جريمة منظمة": ["organized crime"],
    "إرهاب": ["terrorism"],
    "إساءة لحيوان": ["animal abuse"],
    "سلع وخدمات غير قانونية": ["illegal goods", "illegal services"],
    "أسلحة": ["weapons", "guns"],
    "مخدرات": ["drugs", "narcotics"],
    "وثائق مزيفة": ["fake documents"],
    "مال مزيف": ["counterfeit money", "fake money"],
    "أدوات وبرامج اختراق": ["hacking tools", "cracking software"],
    "بضائع مزيفة": ["counterfeit goods", "fake goods"],
    "سلع وخدمات أخرى": ["other goods and services"],
    "محتوى للكبار غير قانوني": ["adult content", "illegal adult content"],
    "خدمات جنسية غير مصرّح بها": ["unauthorized sexual services", "escort"],
    "صور جنسية دون موافقة": ["non consensual images"],
    "إباحية": ["pornography", "porn"],
    "محتوى جنسي غير قانوني آخر": ["other illegal sexual content"],
    "معلومات خاصة": ["private information", "personal info"],
    "صور خاصة": ["private photos"],
    "رقم الهاتف": ["phone number"],
    "العنوان": ["address"],
    "وثائق أو بيانات مسروقة": ["stolen documents", "stolen data"],
    "معلومات شخصية أخرى": ["other personal information"],
    "نصب أو احتيال": ["scam", "fraud"],
    "انتحال شخصية": ["impersonation"],
    "مطالبات مالية خادعة أو غير واقعية": ["misleading financial claims"],
    "برامج ضارة أو تصيّد": ["malware", "phishing"],
    "بائع أو منتج أو خدمة احتيالية": ["fraudulent seller"],
    "حقوق النشر": ["copyright"],
    "إزعاج": ["nuisance", "spam"],
    "ترويج لمحتوى غير قانوني": ["promoting illegal content"],
    "الترويج لمحتوى آخر": ["promoting other content"],
    "أخرى": ["other"],
    "معلومات مزيفة أو تشهير": ["fake info", "defamation"],
    "شيء آخر": ["something else"],
    "ليس مخالفاً، ولكن يجب إزالته": ["not a violation", "should be removed"],
}

نمط_خاص = re.compile(r"(?:https?://)?t\.me/c/(\d+)/(\d+)")
نمط_عام = re.compile(r"(?:https?://)?t\.me/([A-Za-z0-9_]{4,})/(\d+)")

قفل_حالة = threading.RLock()
اقفال_ملفات = {}
قفل_اقفال_ملفات = threading.Lock()
اقفال_مستخدمين = {}

اشتراكات = {}
كاش_عضوية = {}

قناة_معرف = {"id": None, "وقت": 0.0}

قفل_اشتراك_اجباري = threading.RLock()
بث_قيد_التنفيذ = {"v": False}
_تم_الترحيل = {"v": False}

تشغيلات = {}


# ================= LOGGING =================
def سجل(msg, level="INFO"):
    print(f"[{time.strftime('%H:%M:%S')}] [{level}] {msg}", flush=True)


# ================= SESSION ENCRYPTION =================
_بادئة_مشفرة = "enc:v1:"


def _اشتقاق_مفتاح(ملح):
    return hashlib.pbkdf2_hmac("sha256", SESSION_KEY.encode("utf-8"), ملح, 120_000, dklen=32)


def _تدفق_مفاتيح(مفتاح, nonce, طول):
    out = bytearray()
    عداد = 0
    while len(out) < طول:
        out += hashlib.sha256(مفتاح + nonce + عداد.to_bytes(4, "big")).digest()
        عداد += 1
    return bytes(out[:طول])


def تشفير_جلسة(نص):
    if not نص or not SESSION_KEY or نص.startswith(_بادئة_مشفرة):
        return نص
    ملح = secrets.token_bytes(16)
    nonce = secrets.token_bytes(16)
    مفتاح = _اشتقاق_مفتاح(ملح)
    خام = نص.encode("utf-8")
    مشفر = bytes(a ^ b for a, b in zip(خام, _تدفق_مفاتيح(مفتاح, nonce, len(خام))))
    return _بادئة_مشفرة + base64.urlsafe_b64encode(ملح + nonce + مشفر).decode("ascii")


def فك_جلسة(نص):
    if not نص or not نص.startswith(_بادئة_مشفرة):
        return نص
    if not SESSION_KEY:
        سجل("جلسة مشفّرة بلا SESSION_KEY — تعذر فكّها.", "ERROR")
        return نص
    try:
        خام = base64.urlsafe_b64decode(نص[len(_بادئة_مشفرة):].encode("ascii"))
        ملح, nonce, مشفر = خام[:16], خام[16:32], خام[32:]
        مفتاح = _اشتقاق_مفتاح(ملح)
        بيانات = bytes(a ^ b for a, b in zip(مشفر, _تدفق_مفاتيح(مفتاح, nonce, len(مشفر))))
        return بيانات.decode("utf-8")
    except Exception as e:
        سجل(f"فك الجلسة فشل: {e}", "ERROR")
        return نص


def جلسة_صافية(acc):
    خام = acc.get("جلسة")
    if not isinstance(خام, str):
        return "", "الجلسة غير نصية"
    خام = خام.strip()
    if not خام:
        return "", "الجلسة فارغة"

    نص = فك_جلسة(خام)

    if not نص or نص.startswith(_بادئة_مشفرة):
        if not خام.startswith(_بادئة_مشفرة):
            نص = خام
        else:
            return "", "تعذر فك تشفير الجلسة (SESSION_KEY ناقص أو مختلف)"

    try:
        StringSession(نص)
    except Exception as e:
        return "", f"جلسة غير صالحة: {وصف_خطا(e)}"

    return نص, ""


def بيانات_api_صحية(acc):
    if DEFAULT_API_ID and DEFAULT_API_HASH:
        return int(DEFAULT_API_ID), str(DEFAULT_API_HASH).strip(), ""
    return None, None, "معرف_api غير صالح"


def _جلسة_منتهية(نص_خطأ):
    s = (نص_خطأ or "").upper()
    return any(k in s for k in (
        "AUTH_KEY_UNREGISTERED",
        "AUTH_KEY_INVALID",
        "AUTH_KEY_DUPLICATED",
        "AUTH_BYTES_INVALID",
        "SESSION_REVOKED",
        "SESSION_EXPIRED",
        "USER_DEACTIVATED",
        "USER_DEACTIVATED_BAN",
        "غير مصرّحة",
        "جلسة غير صالحة",
        "تعذر فك تشفير الجلسة",
    ))


def _اختيار_api(user_id=None):
    return DEFAULT_API_ID, DEFAULT_API_HASH


# ================= INSTANCE LOCK =================
def حرر_قفل_النسخة():
    try:
        if os.path.exists(ملف_القفل):
            with open(ملف_القفل, encoding="utf-8") as f:
                pid = int(f.read().strip() or 0)
            if pid == os.getpid():
                os.remove(ملف_القفل)
    except Exception:
        pass


def احصل_على_قفل_النسخة():
    pid_سابق = 0
    if os.path.exists(ملف_القفل):
        try:
            with open(ملف_القفل, encoding="utf-8") as f:
                pid_سابق = int(f.read().strip() or 0)
        except Exception:
            pid_سابق = 0

    حي = bool(pid_سابق) and pid_سابق != os.getpid() and os.path.exists(f"/proc/{pid_سابق}")

    try:
        with open(ملف_القفل, "w", encoding="utf-8") as f:
            f.write(str(os.getpid()))
    except Exception:
        pass

    return (not حي), pid_سابق


# ================= FILE SAFETY =================
def قفل_ملف(path):
    key = os.path.abspath(path)
    with قفل_اقفال_ملفات:
        lock = اقفال_ملفات.get(key)
        if lock is None:
            lock = threading.RLock()
            اقفال_ملفات[key] = lock
        return lock


def load_json(path, default):
    with قفل_ملف(path):
        if not os.path.exists(path):
            return copy.deepcopy(default)
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            سجل(f"فشل قراءة {path}: {e}", "WARN")
            try:
                with open(path + ".tmp", encoding="utf-8") as f:
                    بيانات = json.load(f)
                سجل(f"تم استرجاع {path} من النسخة المؤقتة.", "WARN")
                return بيانات
            except Exception:
                pass
            try:
                os.replace(path, f"{path}.corrupt-{int(time.time())}")
            except Exception:
                pass
            return copy.deepcopy(default)


def save_json(path, data):
    with قفل_ملف(path):
        try:
            parent = os.path.dirname(os.path.abspath(path))
            if parent:
                os.makedirs(parent, exist_ok=True)
            tmp = path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                f.flush()
                try:
                    os.fsync(f.fileno())
                except Exception:
                    pass
            os.replace(tmp, path)
        except Exception as e:
            سجل(f"فشل حفظ {path}: {e}", "ERROR")


def mutate_json(path, default, fn):
    with قفل_ملف(path):
        data = load_json(path, default)
        result = fn(data)
        save_json(path, result)
        return result


def قفل_مستخدم(user_id):
    with قفل_حالة:
        lock = اقفال_مستخدمين.get(user_id)
        if lock is None:
            lock = threading.RLock()
            اقفال_مستخدمين[user_id] = lock
        return lock


# ================= HELPERS =================
def ارقام_لاتينية(s):
    s = (s or "").strip()
    for ar, en in zip("٠١٢٣٤٥٦٧٨٩", "0123456789"):
        s = s.replace(ar, en)
    return s


def ارقام_فقط(s):
    return re.sub(r"[^0-9]", "", ارقام_لاتينية(s))


def رقم_عرض_هاتف(هاتف):
    نص = str(هاتف or "").strip()
    رقم = ارقام_فقط(نص)
    if not رقم:
        return نص or "حساب"
    return "\u2066( " + رقم + ")\u2069"


def قطع(text, حد=1024):
    text = text or ""
    حد = max(8, int(حد))
    if len(text) <= حد:
        return text
    cut = text[: حد - 3]
    m = re.search(r"&[a-zA-Z#0-9]*$", cut)
    if m:
        cut = cut[: m.start()]
    m = re.search(r"<[^>]*$", cut)
    if m:
        cut = cut[: m.start()]
    return cut.rstrip() + "..."


def _تقسيم_نص(نص, حد=3400):
    نص = نص or ""
    أجزاء = []
    بقية = نص
    while len(بقية) > حد:
        موضع = بقية.rfind("\n", 0, حد)
        if موضع < حد // 2:
            موضع = حد
        أجزاء.append(بقية[:موضع])
        بقية = بقية[موضع:].lstrip("\n")
    if بقية:
        أجزاء.append(بقية)
    return أجزاء or [نص]


def تطبيع_النص(نص):
    نص = re.sub(r"[\u064B-\u0652\u0640]", "", نص or "")
    نص = re.sub("[أإآ]", "ا", نص).replace("ة", "ه").replace("ى", "ي")
    نص = re.sub(r"[^\w\s]", "", نص)
    return " ".join(نص.split())


def رقم_او_نص(k):
    if isinstance(k, str) and k.lstrip("-").isdigit():
        return int(k)
    return k


def رقم_صحيح(قيمة):
    if isinstance(قيمة, bool):
        return None
    if isinstance(قيمة, int):
        return str(قيمة)
    if isinstance(قيمة, float):
        return str(int(قيمة))
    if isinstance(قيمة, str):
        s = قيمة.strip()
        if s.isdigit():
            return s
        try:
            return str(int(float(s)))
        except (TypeError, ValueError):
            return None
    return None


def رقم_قناة_مجرد(هدف):
    نص = str(هدف).strip()
    if نص.startswith("-100"):
        return int(نص[4:])
    if نص.startswith("-"):
        return int(نص[1:])
    return int(نص)


def رقم_من_بيانات(data, فاصل=":"):
    try:
        return int(str(data).split(فاصل, 1)[1])
    except (IndexError, TypeError, ValueError):
        return None


def رابط_من(محادثة, معرفات):
    أول = معرفات[0] if معرفات else 1
    نص = str(محادثة).strip()
    if نص.lstrip("-").isdigit():
        رقم = نص.lstrip("-")
        if رقم.startswith("100"):
            رقم = رقم[3:]
        return f"https://t.me/c/{رقم}/{أول}"
    return f"https://t.me/{نص}/{أول}"


def نظّف_يوزر(يوزر):
    return str(يوزر or "").lstrip("@").strip()


def تحليل_رابط_انضمام(رابط):
    نص = (رابط or "").strip()
    نص = نص.split("?")[0].split("#")[0].rstrip("/")
    if not نص:
        return None

    m = re.match(r"^(?:https?://)?t\.me/(?:joinchat/|\+)([A-Za-z0-9_-]{8,})$", نص)
    if m:
        return "invite", m.group(1)

    m = re.match(r"^(?:https?://)?t\.me/([A-Za-z0-9_]{4,})$", نص)
    if m and m.group(1) not in ("c", "joinchat", "s", "addstickers"):
        return "public", m.group(1)

    m = re.match(r"^@?([A-Za-z0-9_]{5,32})$", نص)
    if m:
        return "public", m.group(1)

    return None


# ================= KEYBOARD PRIMITIVES =================
def زر_حذف(نص, بيانات, ستايل="danger"):
    زر = {"text": نص, "callback_data": بيانات, "style": ستايل}
    if ICON_حذف:
        زر["icon_custom_emoji_id"] = ICON_حذف
    elif ICON_تحذير:
        زر["icon_custom_emoji_id"] = ICON_تحذير
    return زر


def زر_رجوع():
    زر = {"text": "رجوع", "callback_data": "menu_back", "style": "danger"}
    if ICON_رجوع:
        زر["icon_custom_emoji_id"] = ICON_رجوع
    elif ICON_تحذير:
        زر["icon_custom_emoji_id"] = ICON_تحذير
    return زر


def لوحة_رجوع():
    return {"inline_keyboard": [[زر_رجوع()]]}


def لوحة_رمز():
    kb = [[{"text": "اعادة ارسال الكود", "callback_data": "code_resend", "style": "primary"}]]
    kb.append([زر_حذف("الغاء الاضافة", "code_cancel")])
    return {"inline_keyboard": kb}


def _ازرار_اكتمال():
    زر = {"text": "اعادة الابلاغ", "callback_data": "dash_start", "style": "success"}
    if ICON_نص:
        زر["icon_custom_emoji_id"] = ICON_نص
    return {"inline_keyboard": [[زر], [زر_رجوع()]]}


def ملصق(بديل=""):
    if ICON_نص:
        return f'<tg-emoji emoji-id="{ICON_نص}">{بديل}</tg-emoji>'
    return بديل


def ملصق_زر(بديل=""):
    if ICON:
        return f'<tg-emoji emoji-id="{ICON}">{بديل}</tg-emoji>'
    return بديل


def ملصق_تحذير(بديل=""):
    if ICON_تحذير:
        return f'<tg-emoji emoji-id="{ICON_تحذير}">{بديل}</tg-emoji>'
    return بديل


def تنبيه_نص(نص):
    return f"{ملصق_تحذير()} تنبيه: {هروب(str(نص))}"


def تنبيه_حذف_رسالة(message_id):
    return f"{ملصق_تحذير()} تم حذف الهدف (ID:{message_id})"


def تنبيه_حذف_الكل():
    return f"{ملصق_تحذير()} الهدف انبعص او بلع انذار\nتم ايقاف البلاغات"


def تنبيه_بعص_هدف(رابط):
    return f"{ملصق_تحذير()} تم بعص الهدف ({هروب(str(رابط))})"


def تنبيه_كل_الاهداف_مبعوصة():
    return f"{ملصق_تحذير()} تم بعص كل الاهداف بنعال الاطياف"


def تنبيه_هدف_محذوف(رابط):
    return f"{ملصق_تحذير()} الهدف محذوف ({هروب(str(رابط))})"


def ذيل(نص, بديل=""):
    نص = نص or ""
    if not ICON_ذيل:
        return نص
    وسم = f'<tg-emoji emoji-id="{ICON_ذيل}">{بديل}</tg-emoji>'
    سطر = " ".join([وسم] * عدد_الذيل)
    if سطر in نص:
        return نص
    return f"{نص.rstrip()}\n\n{سطر}"


def تزيين(kb, ألوان=True, ملصق_الازرار=True):
    if not kb:
        return kb
    try:
        صفوف = kb.get("inline_keyboard") or []
        ناتج = []
        for صف in صفوف:
            صف2 = []
            for زر in صف:
                ز = dict(زر)
                if ألوان:
                    ز.setdefault("style", STYLE)
                else:
                    ز.pop("style", None)
                if ملصق_الازرار:
                    if ICON:
                        ز.setdefault("icon_custom_emoji_id", ICON)
                else:
                    ز.pop("icon_custom_emoji_id", None)
                صف2.append(ز)
            ناتج.append(صف2)
        return {"inline_keyboard": ناتج}
    except Exception:
        return kb


زينة_المحادثة = {}


def _لوحة(chat_id, reply_markup):
    if not reply_markup:
        return None
    ألوان, ملصقات = زينة_المحادثة.get(chat_id, (True, True))
    return تزيين(reply_markup, ألوان and استخدم_الالوان, ملصقات and استخدم_الملصق)


def _لوحة_بديلة(chat_id, reply_markup):
    ألوان, ملصقات = زينة_المحادثة.get(chat_id, (استخدم_الالوان, استخدم_الملصق))
    if ملصقات and ICON:
        ملصقات = False
    else:
        ألوان = False
    زينة_المحادثة[chat_id] = (ألوان, ملصقات)
    return تزيين(reply_markup, ألوان and استخدم_الالوان, ملصقات and استخدم_الملصق)


def _اعتمد_الكامل(chat_id):
    if chat_id:
        زينة_المحادثة[chat_id] = (True, True)


def اطفئ_الزينة():
    global استخدم_الالوان, استخدم_الملصق
    if استخدم_الملصق or استخدم_الالوان:
        استخدم_الملصق = False
        استخدم_الالوان = False
        زينة_المحادثة.clear()
        سجل("تعطيل اللون والملصق على الأزرار.", "WARN")


# ================= ASSETS =================
def _اقرا_ملصق(path):
    اسم = os.path.basename(path)
    if not os.path.exists(path):
        سجل(f"ملف الأصول غير موجود: {path}", "WARN")
        return ""
    try:
        with open(path, encoding="utf-8") as f:
            بيانات = json.load(f)
    except Exception as e:
        سجل(f"تعذر قراءة {اسم}: {e}", "ERROR")
        return ""

    if not isinstance(بيانات, dict):
        return ""
    معرّف = (
        رقم_صحيح(بيانات.get("custom_emoji_id"))
        or رقم_صحيح(بيانات.get("emoji_id"))
        or رقم_صحيح(بيانات.get("id"))
    )
    if not معرّف:
        for قيمة in بيانات.values():
            if isinstance(قيمة, dict):
                معرّف = (
                    رقم_صحيح(قيمة.get("custom_emoji_id"))
                    or رقم_صحيح(قيمة.get("emoji_id"))
                    or رقم_صحيح(قيمة.get("id"))
                )
                if معرّف:
                    break
    return معرّف or ""


def تحميل_الملصقات():
    global ICON, ICON_نص, ICON_ذيل, ICON_تحذير, استخدم_الملصق
    global ICON_روابط, ICON_مخالفة, ICON_كليشه, ICON_معلومات, ICON_تأخير
    global ICON_حذف, ICON_بدء, ICON_رجوع, ICON_مطور, ICON_حساباتي
    ICON_نص = _اقرا_ملصق(ملف_أصول_الترحيب)
    ICON_ذيل = _اقرا_ملصق(ملف_أصول_الذيل)
    ICON_تحذير = _اقرا_ملصق(ملف_أصول_التحذير)
    ICON_روابط = _اقرا_ملصق(ملف_أصول_اضافة_روابط)
    ICON_مخالفة = _اقرا_ملصق(ملف_أصول_المخالفة_والعدد)
    ICON_كليشه = _اقرا_ملصق(ملف_أصول_الكليشه)
    ICON_معلومات = _اقرا_ملصق(ملف_أصول_المعلومات)
    ICON_تأخير = _اقرا_ملصق(ملف_أصول_التأخير)
    ICON_حذف = _اقرا_ملصق(ملف_أصول_الحذف)
    ICON_بدء = _اقرا_ملصق(ملف_أصول_البدء)
    ICON_رجوع = _اقرا_ملصق(ملف_أصول_الرجوع)
    ICON_مطور = _اقرا_ملصق(ملف_أصول_المطور)
    ICON_حساباتي = _اقرا_ملصق(ملف_أصول_حساباتي)
    if not استخدم_الملصق:
        return
    ICON = _اقرا_ملصق(ملف_أصول_الأزرار)
    if not ICON:
        استخدم_الملصق = False


# ================= MEDIA =================
IMG_DIR = "IMG"
ANIM_DIR = "IMG2"
MAIN_IMAGE_PATH = None
MAIN_ANIM_PATH = None

انماط_العرض = {}


def نمط_العرض(chat_id):
    return انماط_العرض.get(chat_id)


def ضع_نمط(chat_id, نمط):
    انماط_العرض[chat_id] = نمط


def المقطع():
    if MAIN_ANIM_PATH and os.path.exists(MAIN_ANIM_PATH):
        return MAIN_ANIM_PATH
    return None


def الصورة():
    if MAIN_IMAGE_PATH and os.path.exists(MAIN_IMAGE_PATH):
        return MAIN_IMAGE_PATH
    return None


def init_image():
    global MAIN_IMAGE_PATH, MAIN_ANIM_PATH
    os.makedirs(IMG_DIR, exist_ok=True)
    os.makedirs(ANIM_DIR, exist_ok=True)
    os.makedirs(مجلد_الإعدادات, exist_ok=True)

    صور = []
    for ext in ("*.jpg", "*.png", "*.jpeg"):
        صور += glob.glob(os.path.join(IMG_DIR, ext))
    if صور:
        MAIN_IMAGE_PATH = صور[0]

    مقاطع = []
    for ext in ("*.mp4", "*.MP4", "*.mov", "*.MOV"):
        مقاطع += glob.glob(os.path.join(ANIM_DIR, ext))
    if مقاطع:
        MAIN_ANIM_PATH = مقاطع[0]


# ================= SETTINGS PERSISTENCE =================
def _مسار_إعدادات(user_id):
    try:
        os.makedirs(مجلد_الإعدادات, exist_ok=True)
    except Exception:
        pass
    return os.path.join(مجلد_الإعدادات, f"{user_id}.json")


def تحميل_إعدادات(user_id):
    مسار = _مسار_إعدادات(user_id)

    if os.path.exists(مسار):
        د = load_json(مسار, {})
    else:
        قديم = load_json(ملف_الإعدادات_القديم, {})
        د = قديم.get(str(user_id)) if isinstance(قديم, dict) else None
        if isinstance(د, dict) and د:
            save_json(مسار, د)
    if not isinstance(د, dict):
        return {}

    مجموعات = {}
    خام = د.get("المجموعات")
    if isinstance(خام, dict):
        for k, v in خام.items():
            if not isinstance(v, dict):
                continue
            معرفات = [int(x) for x in v.get("معرفات", []) if str(x).lstrip("-").isdigit()]
            if معرفات:
                مجموعات[رقم_او_نص(k)] = {"خاص": bool(v.get("خاص")), "معرفات": معرفات}

    مسار_مخ = [str(x) for x in د.get("مسار_المخالفة", [])] if isinstance(د.get("مسار_المخالفة"), list) else []

    كلايش = []
    خام_ك = د.get("الكلايش")
    if not isinstance(خام_ك, list):
        خام_ك = د.get("الكليشات")
    if isinstance(خام_ك, list):
        كلايش = [str(x).strip()[:900] for x in خام_ك if str(x).strip()]
    elif د.get("نص_السبب"):
        كلايش = [str(د.get("نص_السبب"))[:900]]

    موثقون = []
    if isinstance(د.get("موثقون"), list):
        موثقون = [str(x) for x in د["موثقون"] if str(x).strip()]

    try:
        عدد = max(1, min(int(د.get("عدد_البلاغات", 1)), اقصى_بلاغات_للمستخدم(user_id)))
    except (TypeError, ValueError):
        عدد = 1

    try:
        سليب = max(ادنى_سليب, min(float(د.get("سليب", ادنى_سليب)), اقصى_سليب))
    except (TypeError, ValueError):
        سليب = ادنى_سليب

    خطوة = str(د.get("الخطوة") or "DASHBOARD")
    if خطوة not in خطوات_محفوظة:
        خطوة = "DASHBOARD"

    return {
        "المجموعات": مجموعات,
        "مسار_المخالفة": مسار_مخ,
        "الكلايش": كلايش,
        "عدد_البلاغات": عدد,
        "سليب": سليب,
        "الخطوة": خطوة,
        "موثقون": موثقون,
    }


def حفظ_إعدادات(user_id, state):
    def fn(د):
        if not isinstance(د, dict):
            د = {}
        with قفل_حالة:
            د["المجموعات"] = {
                str(k): {"خاص": bool(v["خاص"]), "معرفات": list(v["معرفات"])}
                for k, v in list(state["المجموعات"].items())
            }
            د["مسار_المخالفة"] = list(state["مسار_المخالفة"])
            د["الكلايش"] = list(state["الكلايش"])
            د["عدد_البلاغات"] = int(state["عدد_البلاغات"])
            د["سليب"] = float(state["سليب"])
            د["موثقون"] = list(state.get("موثقون", []))
            خطوة = str(state.get("الخطوة") or "DASHBOARD")
            د["الخطوة"] = خطوة if خطوة in خطوات_محفوظة else "DASHBOARD"
        return د

    mutate_json(_مسار_إعدادات(user_id), {}, fn)


def ضع_الخطوة(user_id, state, خطوة):
    with قفل_حالة:
        state["الخطوة"] = خطوة
    try:
        حفظ_إعدادات(user_id, state)
    except Exception as e:
        سجل(f"حفظ الخطوة فشل ({user_id}): {وصف_خطا(e)}", "WARN")


def تحديث_نص_السبب(state):
    state["نص_السبب"] = "\n".join(k for k in state["الكلايش"] if k.strip())[:900]


# ================= FORCE SUBSCRIPTION STORE =================
def _هيكل_الاشتراك():
    d = load_json(ملف_الاشتراك_الاجباري, {"subs": [], "targets": []})
    if not isinstance(d, dict):
        d = {"subs": [], "targets": []}
    subs = []
    for س in d.get("subs") or []:
        if not isinstance(س, dict):
            continue
        if not (س.get("id") or س.get("chat")):
            continue
        subs.append({
            "id": س.get("id"),
            "chat": س.get("chat"),
            "title": str(س.get("title") or س.get("chat") or "قناة"),
            "url": س.get("url") or "",
            "type": س.get("type") or "channel",
        })
    أهداف = []
    for هـ in d.get("targets") or []:
        if not isinstance(هـ, dict) or not هـ.get("value"):
            continue
        أهداف.append({
            "kind": هـ.get("kind") or "user",
            "value": str(هـ.get("value")),
            "title": str(هـ.get("title") or هـ.get("value")),
            "url": هـ.get("url") or "",
            "msg_id": هـ.get("msg_id"),
        })
    return {"subs": subs, "targets": أهداف}


def _حفظ_الاشتراك(d):
    with قفل_اشتراك_اجباري:
        save_json(ملف_الاشتراك_الاجباري, {
            "subs": d.get("subs", []),
            "targets": d.get("targets", []),
        })
    with قفل_حالة:
        اشتراكات.clear()
        كاش_عضوية.clear()


def قائمة_الاشتراكات():
    return _هيكل_الاشتراك()["subs"]


def قائمة_الأهداف():
    return _هيكل_الاشتراك()["targets"]


# ================= USER / CHAT REGISTRY =================
_محادثات_مسجلة = set()


def _تحميل_مستخدمي_البوت():
    d = load_json(ملف_مستخدمي_البوت, {})
    return d if isinstance(d, dict) else {}


def _تسجيل_مستخدم(user_id, name=None):
    def fn(d):
        if not isinstance(d, dict):
            d = {}
        سابق = d.get(str(user_id)) if isinstance(d.get(str(user_id)), dict) else {}
        d[str(user_id)] = {
            "name": name or سابق.get("name") or "المستخدم",
            "time": int(time.time()),
        }
        return d

    try:
        mutate_json(ملف_مستخدمي_البوت, {}, fn)
    except Exception:
        pass


def _تسجيل_محادثة(chat_id):
    if not chat_id:
        return
    try:
        chat_id = int(chat_id)
    except (TypeError, ValueError):
        return
    if chat_id in _محادثات_مسجلة:
        return
    _محادثات_مسجلة.add(chat_id)

    def fn(d):
        if not isinstance(d, dict):
            d = {}
        d[str(chat_id)] = int(time.time())
        return d

    try:
        mutate_json(ملف_محادثات_البوت, {}, fn)
    except Exception:
        pass


def _كل_المحادثات():
    مج = set()
    for مصدر in (ملف_محادثات_البوت, ملف_مستخدمي_البوت):
        d = load_json(مصدر, {})
        if isinstance(d, dict):
            for k in d.keys():
                s = str(k).strip()
                if s.lstrip("-").isdigit():
                    مج.add(int(s))
    return sorted(مج)


# ================= STATE =================
حالات_المستخدمين = {}


def get_user_stats(user_id):
    uid = str(user_id)

    def fn(stats):
        if not isinstance(stats, dict):
            stats = {}
        stats.setdefault(uid, {"total_reports": 0, "name": "المستخدم"})
        return stats

    stats = mutate_json(ملف_الاحصائيات, {}, fn)
    entry = stats.get(uid) if isinstance(stats, dict) else None
    return entry if isinstance(entry, dict) else {"total_reports": 0, "name": "المستخدم"}


def save_user_stats(user_id, total_reports, name=None):
    uid = str(user_id)

    def fn(stats):
        if not isinstance(stats, dict):
            stats = {}
        e = stats.setdefault(uid, {"total_reports": 0, "name": "المستخدم"})
        e["total_reports"] = int(total_reports)
        if name:
            e["name"] = name
        return stats

    mutate_json(ملف_الاحصائيات, {}, fn)


# ================= ACCOUNTS STORE =================
def ترحيل_ملف_الحسابات():
    if _تم_الترحيل["v"]:
        return
    _تم_الترحيل["v"] = True
    if os.path.exists(ملف_الحسابات):
        return
    for قديم in (ملف_الحسابات_القديم, ملف_الحسابات_القديم2):
        if not os.path.exists(قديم):
            continue
        بيانات = load_json(قديم, {})
        if isinstance(بيانات, list):
            بيانات = {}
        if not isinstance(بيانات, dict):
            بيانات = {}
        save_json(ملف_الحسابات, بيانات)
        try:
            os.replace(قديم, قديم + ".bak")
        except Exception:
            pass
        سجل(f"تم ترحيل الحسابات من {قديم} إلى {ملف_الحسابات}", "INFO")
        return


def تحميل_حسابات_المستخدم(user_id):
    ترحيل_ملف_الحسابات()
    data = load_json(ملف_الحسابات, {})
    if isinstance(data, list):
        data = {str(user_id): data}
        save_json(ملف_الحسابات, data)
    if not isinstance(data, dict):
        return []
    accs = data.get(str(user_id), [])
    return accs if isinstance(accs, list) else []


def حفظ_حسابات_المستخدم(user_id, accounts):
    def fn(data):
        if not isinstance(data, dict):
            data = {}
        data[str(user_id)] = accounts
        return data

    mutate_json(ملف_الحسابات, {}, fn)


def _تطبيع_هاتف(هاتف):
    return ارقام_فقط(هاتف)


def _حساب_موجود(user_id, هاتف=None, جلسة=None):
    حسابات = تحميل_حسابات_المستخدم(user_id)

    if هاتف:
        هدف = _تطبيع_هاتف(هاتف)
        if هدف:
            for acc in حسابات:
                if not isinstance(acc, dict):
                    continue
                if _تطبيع_هاتف(acc.get("هاتف")) == هدف:
                    return acc.get("هاتف") or هاتف

    if جلسة:
        ن = str(جلسة).strip()
        if ن:
            for acc in حسابات:
                if not isinstance(acc, dict):
                    continue
                خ = acc.get("جلسة")
                if not isinstance(خ, str):
                    continue
                خ = خ.strip()
                if not خ:
                    continue
                if خ == ن or فك_جلسة(خ).strip() == ن:
                    return acc.get("هاتف") or "حساب"

    return None


def حذف_حساب_بالجلسة(جلسة_مشفرة):
    if not جلسة_مشفرة:
        return None
    ترحيل_ملف_الحسابات()
    وجد = None
    with قفل_ملف(ملف_الحسابات):
        data = load_json(ملف_الحسابات, {})
        if not isinstance(data, dict):
            return None
        for uid in list(data.keys()):
            accs = data.get(uid)
            if not isinstance(accs, list):
                continue
            مزال = [a for a in accs if isinstance(a, dict) and a.get("جلسة") == جلسة_مشفرة]
            if not مزال:
                continue
            data[uid] = [a for a in accs if not (isinstance(a, dict) and a.get("جلسة") == جلسة_مشفرة)]
            وجد = (uid, str(مزال[0].get("هاتف") or ""))
            save_json(ملف_الحسابات, data)
            break

    if وجد:
        try:
            st = حالات_المستخدمين.get(int(وجد[0]))
        except (TypeError, ValueError):
            st = None
        if st is not None:
            with قفل_حالة:
                st["الحسابات"] = [
                    a for a in (st.get("الحسابات") or [])
                    if not (isinstance(a, dict) and a.get("جلسة") == جلسة_مشفرة)
                ]
        سجل(f"حذف حساب منتهي الجلسة للمستخدم {وجد[0]}", "WARN")
    return وجد


def get_state(user_id):
    with قفل_حالة:
        st = حالات_المستخدمين.get(user_id)
        if st is None:
            stats = get_user_stats(user_id)
            إع = تحميل_إعدادات(user_id)
            خطوة = إع.get("الخطوة") or "DASHBOARD"
            if خطوة not in خطوات_محفوظة:
                خطوة = "DASHBOARD"
            st = {
                "الخطوة": خطوة,
                "الحسابات": تحميل_حسابات_المستخدم(user_id),
                "المجموعات": إع.get("المجموعات", {}),
                "مسار_المخالفة": إع.get("مسار_المخالفة", []),
                "مسار_التنقل": [],
                "خطوة_سابقة": None,
                "الكلايش": إع.get("الكلايش", []),
                "نص_السبب": "\n".join(إع.get("الكلايش", []))[:900],
                "عدد_البلاغات": إع.get("عدد_البلاغات", 1),
                "سليب": إع.get("سليب", ادنى_سليب),
                "موثقون": إع.get("موثقون", []),
                "جاري_الإرسال": False,
                "جاري_الانضمام": False,
                "إيقاف": False,
                "العملية": 0,
                "احصائيات": {},
                "فشل_الوجهة": None,
                "حسابات_مطرودة": [],
                "وجهات_متوقفة": [],
                "أهداف_مبعوصة": [],
                "كل_الأهداف": [],
                "أُشعر_كل_مبعوص": False,
                "تخطي": [],
                "إشعارات": [],
                "محذوفات_مُشعرة": [],
                "أُشعر_حذف_الكلي": False,
                "في_معلومات": False,
                "معلومات_رسائل": [],
                "كود_رسالة": None,
                "اجمالي_الابلاغات": int(stats.get("total_reports", 0)),
                "name": stats.get("name") or "المستخدم",
                "last_message_id": None,
                "بيانات_مؤقتة": None,
                "_نبض": 0.0,
                "_آخر_لمسة": time.time(),
            }
            حالات_المستخدمين[user_id] = st
        st["_آخر_لمسة"] = time.time()
        return st


def نبض(user_id):
    with قفل_حالة:
        st = حالات_المستخدمين.get(user_id)
        if st is not None:
            st["_نبض"] = time.time()


def تشغيل_معلّق(user_id):
    with قفل_حالة:
        st = حالات_المستخدمين.get(user_id)
        if not st or not st.get("جاري_الإرسال"):
            return False
        if time.time() - float(st.get("_نبض", 0)) > مهلة_النبض:
            return False
        return True


def افراغ_التشغيل(user_id, سبب_نص="انتهى"):
    with قفل_حالة:
        st = حالات_المستخدمين.get(user_id)
        if st is None:
            return
        st["جاري_الإرسال"] = False
        st["جاري_الانضمام"] = False
        st["إيقاف"] = False
        st["الخطوة"] = "DASHBOARD"
        st["_نبض"] = 0.0
        حفظ = dict(st)
    سجل(f"تفريغ التشغيل للمستخدم {user_id}: {سبب_نص}", "WARN")
    try:
        حفظ_إعدادات(user_id, حفظ)
    except Exception:
        pass


def منظف_الحالات():
    while RUNNING:
        time.sleep(300)
        حد = time.time() - مدة_بقاء_الحالة
        with قفل_حالة:
            for uid in list(حالات_المستخدمين):
                st = حالات_المستخدمين.get(uid) or {}
                if st.get("جاري_الإرسال") or st.get("جاري_الانضمام"):
                    if time.time() - float(st.get("_نبض", 0)) > مهلة_النبض:
                        st["جاري_الإرسال"] = False
                        st["جاري_الانضمام"] = False
                        st["إيقاف"] = False
                        st["الخطوة"] = "DASHBOARD"
                        st["_نبض"] = 0.0
                    continue
                if st.get("_آخر_لمسة", 0) < حد:
                    حالات_المستخدمين.pop(uid, None)
                    اقفال_مستخدمين.pop(uid, None)
            حد_كاش = time.time() - max(3600, مدة_تحقق * 4)
            for uid in list(اشتراكات):
                _مشترك, وقت = اشتراكات[uid]
                if وقت < حد_كاش:
                    اشتراكات.pop(uid, None)
            حد_عضوية = time.time() - max(600, مدة_كاش_عضوية * 10)
            for مفتاح in list(كاش_عضوية):
                if كاش_عضوية[مفتاح][1] < حد_عضوية:
                    كاش_عضوية.pop(مفتاح, None)


# ================= BOT API =================
def _طلب(method, payload=None, files=None, timeout=15):
    try:
        if files:
            r = HTTP.post(API + method, data=payload or {}, files=files, timeout=timeout)
        else:
            r = HTTP.post(API + method, json=payload or {}, timeout=timeout)
        data = r.json()
        return data if isinstance(data, dict) else {}
    except Exception as e:
        سجل(f"{method}: {e}", "WARN")
        return {}


def send_animation(chat_id, anim_path, caption, reply_markup=None, reply_to_message_id=None, no_tail=False):
    if not no_tail:
        caption = ذيل(caption)
    kb = _لوحة(chat_id, reply_markup)
    أساس = {"chat_id": chat_id, "caption": قطع(caption, 1024), "parse_mode": "HTML"}
    if reply_to_message_id:
        أساس["reply_to_message_id"] = reply_to_message_id
    try:
        payload = dict(أساس)
        if kb:
            payload["reply_markup"] = json.dumps(kb, ensure_ascii=False)
        with open(anim_path, "rb") as f:
            data = _طلب("sendAnimation", payload, files={"animation": f}, timeout=90)
        if data.get("ok"):
            _اعتمد_الكامل(chat_id)
            ضع_نمط(chat_id, "متحرك")
            return (data.get("result") or {}).get("message_id")
    except Exception as e:
        سجل(f"sendAnimation: {e}", "WARN")
    return None


def send_message(
    chat_id,
    text,
    reply_markup=None,
    reply_to_message_id=None,
    no_tail=False,
    animate=None,
    وضع=None,
):
    نمط = None
    if animate is False:
        نمط = None
    elif وضع == "صورة" and الصورة():
        نمط = "صورة"
    elif وضع == "متحرك" and المقطع():
        نمط = "متحرك"
    elif animate is True or reply_markup:
        if المقطع():
            نمط = "متحرك"

    if نمط == "صورة":
        mid = send_photo(
            chat_id, الصورة(), text, reply_markup,
            reply_to_message_id=reply_to_message_id, no_tail=no_tail,
        )
        if mid:
            return mid
    elif نمط == "متحرك":
        mid = send_animation(
            chat_id, المقطع(), text, reply_markup,
            reply_to_message_id=reply_to_message_id, no_tail=no_tail,
        )
        if mid:
            ضع_نمط(chat_id, "متحرك")
            return mid

    if not no_tail:
        text = ذيل(text)
    أساس = {
        "chat_id": chat_id,
        "text": قطع(text, 4000),
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    if reply_to_message_id:
        أساس["reply_to_message_id"] = reply_to_message_id

    kb = _لوحة(chat_id, reply_markup)
    payload = dict(أساس)
    if kb:
        payload["reply_markup"] = kb
    data = _طلب("sendMessage", payload)
    if data.get("ok"):
        _اعتمد_الكامل(chat_id)
        ضع_نمط(chat_id, "نص")
        return (data.get("result") or {}).get("message_id")

    حالة = _تصنيف_نتيجة(data)
    if حالة == "أزرار" and reply_markup:
        kb2 = _لوحة_بديلة(chat_id, reply_markup)
        payload = dict(أساس)
        if kb2:
            payload["reply_markup"] = kb2
        data = _طلب("sendMessage", payload)
        if data.get("ok"):
            ضع_نمط(chat_id, "نص")
            return (data.get("result") or {}).get("message_id")
    elif حالة == "تحليل":
        payload = dict(أساس)
        payload.pop("parse_mode", None)
        if kb:
            payload["reply_markup"] = kb
        data = _طلب("sendMessage", payload)
        if data.get("ok"):
            _اعتمد_الكامل(chat_id)
            ضع_نمط(chat_id, "نص")
            return (data.get("result") or {}).get("message_id")

    return None


def send_photo(chat_id, photo_path, caption, reply_markup=None, reply_to_message_id=None, no_tail=False):
    if not no_tail:
        caption = ذيل(caption)
    kb = _لوحة(chat_id, reply_markup)
    أساس = {"chat_id": chat_id, "caption": قطع(caption, 1024), "parse_mode": "HTML"}
    if reply_to_message_id:
        أساس["reply_to_message_id"] = reply_to_message_id
    try:
        payload = dict(أساس)
        if kb:
            payload["reply_markup"] = json.dumps(kb, ensure_ascii=False)
        with open(photo_path, "rb") as f:
            data = _طلب("sendPhoto", payload, files={"photo": f}, timeout=60)
        if data.get("ok"):
            _اعتمد_الكامل(chat_id)
            ضع_نمط(chat_id, "صورة")
            return (data.get("result") or {}).get("message_id")
    except Exception as e:
        سجل(f"sendPhoto: {e}", "WARN")

    return send_message(
        chat_id, caption, reply_markup,
        reply_to_message_id=reply_to_message_id, no_tail=no_tail, animate=False,
    )


def delete_message(chat_id, message_id):
    if not chat_id or not message_id:
        return
    _طلب("deleteMessage", {"chat_id": chat_id, "message_id": message_id}, timeout=10)


def _تنبيه_عملية(chat_id, نص, animate=True):
    try:
        send_message(chat_id, f"{ملصق_تحذير()} {نص}", no_tail=True, animate=animate)
    except Exception:
        pass


# ================= EDIT CORE =================
حد_الكابتشن = 1024
حد_النص = 4000


def _وضع_افتراضي():
    if المقطع():
        return "متحرك"
    if الصورة():
        return "صورة"
    return "نص"


def _وضع_جديد(وضع=None):
    if وضع == "صورة":
        if الصورة():
            return "صورة"
        return _وضع_افتراضي()
    if وضع == "متحرك":
        if المقطع():
            return "متحرك"
        return _وضع_افتراضي()
    return _وضع_افتراضي()


def _تصنيف_نتيجة(data):
    if not isinstance(data, dict) or not data:
        return "شبكة"
    if data.get("ok"):
        return "نجح"
    d = str(data.get("description", "")).lower()
    if "message is not modified" in d:
        return "بلا_تغيير"
    if "can't be edited" in d or "message_cant_be_edited" in d:
        return "مستحيل"
    if "message to edit not found" in d or "message_id_invalid" in d:
        return "مفقودة"
    if "no text in the message" in d:
        return "بلا_نص"
    if "there is no media in the message" in d or "media can't be edited" in d:
        return "بلا_وسائط"
    if data.get("error_code") == 429 or "retry after" in d or "too many requests" in d:
        return "انتظار"
    if any(k in d for k in ("keyboard", "reply_markup", "button", "style", "emoji", "icon_custom")):
        return "أزرار"
    if any(k in d for k in ("parse", "tag", "entity", "unsupported start tag")):
        return "تحليل"
    if any(k in d for k in ("chat not found", "bot was blocked", "chat_write_forbidden")):
        return "مستحيل"
    return "أخرى"


def _تعديل_نص_خام(chat_id, message_id, نص, kb, parse=True):
    payload = {
        "chat_id": chat_id,
        "message_id": message_id,
        "text": قطع(نص, حد_النص),
        "disable_web_page_preview": True,
    }
    if parse:
        payload["parse_mode"] = "HTML"
    if kb:
        payload["reply_markup"] = kb
    return _طلب("editMessageText", payload, timeout=10)


def _تعديل_كابتشن_خام(chat_id, message_id, نص, kb, parse=True):
    payload = {
        "chat_id": chat_id,
        "message_id": message_id,
        "caption": قطع(نص, حد_الكابتشن),
    }
    if parse:
        payload["parse_mode"] = "HTML"
    if kb:
        payload["reply_markup"] = kb
    return _طلب("editMessageCaption", payload, timeout=10)


def _تعديل_وسائط_خام(chat_id, message_id, نص, kb, وضع):
    مسار = الصورة() if وضع == "صورة" else المقطع()
    if not مسار or not os.path.exists(مسار):
        return {"ok": False, "description": "there is no media in the message"}
    نوع = "photo" if وضع == "صورة" else "animation"
    media = {
        "type": نوع,
        "media": "attach://file",
        "caption": قطع(نص, حد_الكابتشن),
        "parse_mode": "HTML",
    }
    payload = {
        "chat_id": chat_id,
        "message_id": message_id,
        "media": json.dumps(media, ensure_ascii=False),
    }
    if kb:
        payload["reply_markup"] = json.dumps(kb, ensure_ascii=False)
    try:
        with open(مسار, "rb") as f:
            return _طلب("editMessageMedia", payload, files={"file": f}, timeout=60)
    except Exception as e:
        سجل(f"editMessageMedia: {e}", "WARN")
        return {}


def _تعديل_واحد(chat_id, message_id, نص, kb, parse=True, وضع=None):
    خام = نمط_العرض(chat_id)

    if وضع:
        مطلوب = _وضع_جديد(وضع)
    elif kb and المقطع():
        مطلوب = "متحرك"
    else:
        مطلوب = خام

    إجبار_وسائط = مطلوب in ("صورة", "متحرك")

    if إجبار_وسائط:
        if خام == مطلوب:
            d0 = _تعديل_كابتشن_خام(chat_id, message_id, نص, kb, parse)
            ح0 = _تصنيف_نتيجة(d0)
            if ح0 in ("نجح", "بلا_تغيير"):
                ضع_نمط(chat_id, مطلوب)
                return d0, ح0
            if ح0 not in ("بلا_وسائط", "مستحيل", "مفقودة", "بلا_نص", "أخرى", "شبكة"):
                return d0, ح0
        data = _تعديل_وسائط_خام(chat_id, message_id, نص, kb, مطلوب)
        حالة = _تصنيف_نتيجة(data)
        if حالة in ("نجح", "بلا_تغيير"):
            ضع_نمط(chat_id, مطلوب)
            return data, حالة
        if حالة == "بلا_وسائط" and (وضع or kb):
            return data, حالة
        if حالة in ("بلا_وسائط", "مستحيل"):
            d2 = _تعديل_نص_خام(chat_id, message_id, نص, kb, parse)
            ح2 = _تصنيف_نتيجة(d2)
            if ح2 in ("نجح", "بلا_تغيير"):
                ضع_نمط(chat_id, "نص")
            return d2, ح2
        return data, حالة

    data = _تعديل_نص_خام(chat_id, message_id, نص, kb, parse)
    حالة = _تصنيف_نتيجة(data)
    if حالة in ("نجح", "بلا_تغيير"):
        ضع_نمط(chat_id, "نص")
        return data, حالة
    if حالة == "بلا_نص":
        d2 = _تعديل_كابتشن_خام(chat_id, message_id, نص, kb, parse)
        ح2 = _تصنيف_نتيجة(d2)
        if ح2 in ("نجح", "بلا_تغيير"):
            ضع_نمط(chat_id, خام or "صورة")
        return d2, ح2
    return data, حالة


def _ارسل_وفق_الوضع(chat_id, نص, reply_markup=None, reply_to_message_id=None, وضع=None):
    نمط = _وضع_جديد(وضع)
    if نمط == "صورة" and الصورة():
        mid = send_photo(
            chat_id, الصورة(), نص, reply_markup,
            reply_to_message_id=reply_to_message_id,
        )
        if mid:
            return mid
    elif نمط == "متحرك" and المقطع():
        mid = send_animation(
            chat_id, المقطع(), نص, reply_markup,
            reply_to_message_id=reply_to_message_id,
        )
        if mid:
            return mid
    return send_message(
        chat_id, نص, reply_markup,
        reply_to_message_id=reply_to_message_id, animate=False,
    )


def edit_message_text(chat_id, message_id, text, reply_markup=None, تنقّل=False, وضع=None):
    if not message_id:
        return _ارسل_وفق_الوضع(chat_id, text, reply_markup, وضع=وضع)

    نص = ذيل(text)
    kb = _لوحة(chat_id, reply_markup)
    وسائط = _وضع_جديد(وضع) in ("صورة", "متحرك") if وضع else (bool(kb) and bool(المقطع()))

    بيانات, حالة = _تعديل_واحد(chat_id, message_id, نص, kb, True, وضع)

    if حالة in ("نجح", "بلا_تغيير"):
        return message_id
    if حالة == "انتظار":
        try:
            انتظر = int(((بيانات.get("parameters") or {}).get("retry_after")) or 1)
        except Exception:
            انتظر = 1
        if انتظر <= 3:
            time.sleep(انتظر)
            بيانات, حالة = _تعديل_واحد(chat_id, message_id, نص, kb, True, وضع)
            if حالة in ("نجح", "بلا_تغيير"):
                return message_id
    if حالة == "تحليل":
        بيانات, حالة = _تعديل_واحد(chat_id, message_id, نص, kb, False, وضع)
        if حالة in ("نجح", "بلا_تغيير"):
            return message_id
    if حالة == "أزرار" and reply_markup:
        kb2 = _لوحة_بديلة(chat_id, reply_markup)
        بيانات, حالة = _تعديل_واحد(chat_id, message_id, نص, kb2, True, وضع)
        if حالة in ("نجح", "بلا_تغيير"):
            return message_id

    if حالة == "بلا_وسائط" and وسائط:
        delete_message(chat_id, message_id)
        جديد = _ارسل_وفق_الوضع(chat_id, text, reply_markup, وضع=وضع)
        if جديد:
            return جديد
        return message_id

    if حالة in ("مفقودة", "مستحيل", "بلا_وسائط", "شبكة"):
        جديد = _ارسل_وفق_الوضع(chat_id, text, reply_markup, وضع=وضع)
        if جديد:
            return جديد

    return message_id


def edit_message_markup(chat_id, message_id, reply_markup):
    if not chat_id or not message_id:
        return False
    kb = _لوحة(chat_id, reply_markup)
    payload = {"chat_id": chat_id, "message_id": message_id}
    if kb:
        payload["reply_markup"] = kb
    data = _طلب("editMessageReplyMarkup", payload, timeout=10)
    حالة = _تصنيف_نتيجة(data)
    if حالة in ("نجح", "بلا_تغيير"):
        return True
    if حالة == "أزرار" and reply_markup:
        kb2 = _لوحة_بديلة(chat_id, reply_markup)
        payload = {"chat_id": chat_id, "message_id": message_id}
        if kb2:
            payload["reply_markup"] = kb2
        data = _طلب("editMessageReplyMarkup", payload, timeout=10)
        return _تصنيف_نتيجة(data) in ("نجح", "بلا_تغيير")
    return False


def answer_callback_query(cb_id, text="", show_alert=False):
    if not cb_id:
        return
    payload = {"callback_query_id": cb_id, "show_alert": bool(show_alert)}
    if text:
        payload["text"] = text
    _طلب("answerCallbackQuery", payload, timeout=8)


def _ارسل_حالة(chat_id, نص, kb, وضع=None):
    return _ارسل_وفق_الوضع(chat_id, نص, kb, وضع=وضع)


def _تعديل_حالة(chat_id, message_id, نص, kb, وضع=None):
    if not message_id:
        return _ارسل_حالة(chat_id, نص, kb, وضع=وضع)
    return edit_message_text(chat_id, message_id, نص, kb, وضع=وضع)


def _عرض_طويل(chat_id, message_id, نص, kb, وضع=None):
    حد = 3400 if _وضع_جديد(وضع) == "نص" else 950
    أجزاء = _تقسيم_نص(نص, حد)
    معرفات = []

    آخر_جزء = kb if len(أجزاء) == 1 else None
    if message_id:
        mid = edit_message_text(chat_id, message_id, أجزاء[0], آخر_جزء, وضع=وضع)
    else:
        mid = _ارسل_وفق_الوضع(chat_id, أجزاء[0], آخر_جزء, وضع=وضع)
    if mid:
        معرفات.append(mid)

    for i, جزء in enumerate(أجزاء[1:], 1):
        آخر = i == len(أجزاء) - 1
        mid = send_message(chat_id, جزء, kb if آخر else None, no_tail=True, animate=True, وضع=وضع)
        if mid:
            معرفات.append(mid)
    return معرفات


# ================= SUBSCRIPTION GATE =================
_أخطاء_عدم_عضوية = (
    "user not found",
    "member not found",
    "participant_id_invalid",
    "user_not_participant",
    "user is not a member",
)


def _معرف_القناة():
    if not قناة_عرض:
        return None
    if قناة_معرف["id"] and time.time() - قناة_معرف["وقت"] < مدة_تثبيت_معرف_القناة:
        return قناة_معرف["id"]
    data = _طلب("getChat", {"chat_id": قناة_عرض}, timeout=8)
    if data.get("ok"):
        cid = (data.get("result") or {}).get("id")
        if isinstance(cid, int):
            قناة_معرف["id"] = cid
            قناة_معرف["وقت"] = time.time()
            return cid
    return None


def _قناة_البوابة():
    قائمة = []
    if قناة_الاشتراك:
        قائمة.append({
            "base": True,
            "id": _معرف_القناة(),
            "chat": قناة_عرض,
            "title": "قناة الاشتراك",
            "url": قناة_رابط,
            "type": "channel",
        })
    for س in قائمة_الاشتراكات():
        قائمة.append(س)
    return قائمة


def _علم_اشتراك(user_id, مشترك):
    اشتراكات[int(user_id)] = (bool(مشترك), time.time())


def _وثّق(user_id):
    with قفل_حالة:
        st = حالات_المستخدمين.get(user_id)
        if st is None:
            return
        قائمة = st.setdefault("موثقون", [])
        if str(user_id) in قائمة:
            return
        قائمة.append(str(user_id))
        حفظ = dict(st)
    try:
        حفظ_إعدادات(user_id, حفظ)
    except Exception:
        pass


def موثق(user_id):
    with قفل_حالة:
        st = حالات_المستخدمين.get(user_id)
        if st is None:
            إع = تحميل_إعدادات(user_id)
            return str(user_id) in (إع.get("موثقون") or [])
        return str(user_id) in (st.get("موثقون") or [])


def _سؤال_العضوية(هدف, uid):
    data = _طلب(
        "getChatMember",
        {"chat_id": هدف, "user_id": uid},
        timeout=مهلة_فحص_العضوية,
    )
    if data.get("ok"):
        حالة = str((data.get("result") or {}).get("status") or "")
        return حالة in ("creator", "administrator", "member")

    d = str(data.get("description", "")).lower()
    if any(k in d for k in _أخطاء_عدم_عضوية):
        return False
    return None


def _فحص_هدف(س, uid):
    محاولات = []
    if س.get("id"):
        محاولات.append(س["id"])
    يوزر = نظّف_يوزر(س.get("chat"))
    if يوزر and not str(يوزر).lstrip("-").isdigit():
        محاولات.append("@" + يوزر)
    if س.get("base") and not س.get("id"):
        معرف = _معرف_القناة()
        if معرف is not None:
            محاولات.insert(0, معرف)
    for هدف in محاولات:
        نتيجة = _سؤال_العضوية(هدف, uid)
        if نتيجة is not None:
            return نتيجة
    return None


def _مفتاح_هدف(س):
    return str(س.get("id") or س.get("chat") or "")


def _تحقق_اشتراك(user_id, فرض=False):
    try:
        uid = int(user_id)
    except (TypeError, ValueError):
        return True, []

    قنوات = _قناة_البوابة()
    if not قنوات:
        _علم_اشتراك(uid, True)
        return True, []

    نتائج = {}
    قفل_نتائج = threading.Lock()
    خيوط = []

    def _خيط(فهرس, س):
        r = _فحص_هدف(س, uid)
        with قفل_نتائج:
            نتائج[فهرس] = r

    for فهرس, س in enumerate(قنوات):
        مفتاح = (uid, _مفتاح_هدف(س))
        مخزون = كاش_عضوية.get(مفتاح)
        if not فرض and مخزون and time.time() - مخزون[1] < مدة_كاش_عضوية:
            نتائج[فهرس] = مخزون[0]
            continue
        t = threading.Thread(target=_خيط, args=(فهرس, س), daemon=True)
        t.start()
        خيوط.append((t, فهرس, مفتاح))

    حد = time.time() + مهلة_فحص_العضوية + 2
    for t, _ف, _م in خيوط:
        t.join(max(0.05, حد - time.time()))

    حاسم_سلبي = False
    مجهول = False
    ناقصة = []
    for فهرس, س in enumerate(قنوات):
        نتيجة = نتائج.get(فهرس)
        مفتاح = (uid, _مفتاح_هدف(س))
        if نتيجة is None:
            مجهول = True
            ناقصة.append(س)
        else:
            كاش_عضوية[مفتاح] = (نتيجة, time.time())
            if نتيجة is False:
                حاسم_سلبي = True
                ناقصة.append(س)

    if حاسم_سلبي:
        _علم_اشتراك(uid, False)
        return False, ناقصة
    if مجهول:
        if uid == OWNER_ID:
            return True, ناقصة
        return None, ناقصة
    _علم_اشتراك(uid, True)
    _وثّق(uid)
    return True, []


def مشترك_مؤكد(user_id):
    try:
        uid = int(user_id)
    except (TypeError, ValueError):
        return None
    v = اشتراكات.get(uid)
    if not v:
        return None
    مشترك, وقت = v
    if time.time() - وقت > مدة_تحقق:
        return None
    return مشترك


def نص_البوابة(ناقصة, ملاحظة=""):
    if not ناقصة:
        return f"{ملصق_تحذير()} لا توجد قنوات اشتراك مطلوبة."
    نص = f"{ملصق_تحذير()} يجب الاشتراك في القنوات التالية أولاً:\n"
    for i, س in enumerate(ناقصة, 1):
        نص += f"\n{i}. {هروب(str(س.get('title') or س.get('chat')))}"
    if ملاحظة:
        نص += f"\n\n{ملاحظة}"
    return نص


def _عنوان_زر(س):
    عنوان = str(س.get("title") or س.get("chat") or "قناة").strip()
    if len(عنوان) > 30:
        عنوان = عنوان[:29] + "…"
    return عنوان


def لوحة_اشتراك(ناقصة):
    kb = []
    for س in ناقصة:
        رابط = س.get("url") or قناة_رابط
        if not رابط:
            يوزر = نظّف_يوزر(س.get("chat"))
            if يوزر and not يوزر.lstrip("-").isdigit():
                رابط = "https://t.me/" + يوزر
        زر = {
            "text": _عنوان_زر(س),
            "url": رابط or "https://t.me/",
            "style": "primary",
        }
        if ICON_نص:
            زر["icon_custom_emoji_id"] = ICON_نص
        kb.append([زر])
    kb.append([{"text": "تحقق", "callback_data": "check_sub", "style": "success"}])
    return {"inline_keyboard": kb}


def _ارسل_بوابة(chat_id, message_id=None, رد=None, reply_to_message_id=None, ناقصة=None, ملاحظة=""):
    if ناقصة is None:
        ناقصة = _قناة_البوابة()
    نص = نص_البوابة(ناقصة, ملاحظة)
    kb = لوحة_اشتراك(ناقصة)
    if رد:
        رد()
    if message_id:
        return edit_message_text(chat_id, message_id, نص, kb)
    return send_message(chat_id, نص, kb, reply_to_message_id=reply_to_message_id)


def بوابة_اشتراك(chat_id, sender_id, message_id=None, رد=None, إعادة=False, reply_to_message_id=None):
    try:
        uid = int(sender_id)
    except (TypeError, ValueError):
        return True

    if uid == OWNER_ID:
        return True

    قنوات = _قناة_البوابة()
    if not قنوات:
        return True

    if موثق(uid):
        return True

    if إعادة:
        v = اشتراكات.get(uid)
        if v and v[0] and time.time() - v[1] <= مدة_سماح_الإعادة:
            return True
    else:
        حالة = مشترك_مؤكد(uid)
        if حالة is True:
            return True
        if حالة is False:
            _ارسل_بوابة(chat_id, message_id, رد, reply_to_message_id, ناقصة=قنوات)
            return False

    نتيجة, ناقصة = _تحقق_اشتراك(uid)
    if نتيجة is True:
        return True

    ملاحظة = "تعذر التحقق الآن — اضغط تحقق مرة أخرى." if نتيجة is None else ""
    _ارسل_بوابة(chat_id, message_id, رد, reply_to_message_id, ناقصة=ناقصة or قنوات, ملاحظة=ملاحظة)
    return False


def فحص_قناة_الاشتراك():
    if not قناة_الاشتراك:
        إضافية = قائمة_الاشتراكات()
        سجل(f"لا توجد قناة اشتراك أساسية — قنوات المطور: {len(إضافية)}", "INFO")
        return True

    معرف = None
    for محاولة in range(3):
        معرف = _معرف_القناة()
        if معرف is not None:
            break
        time.sleep(2)

    if معرف is None:
        data = _طلب("getChat", {"chat_id": قناة_عرض}, timeout=10)
        سجل(
            f"قناة الاشتراك {قناة_عرض}: تعذر الوصول — {data.get('description') or 'بلا تفصيل'}"
            " | تأكد أن اليوزر صحيح والبوت عضو/مشرف فيها.",
            "ERROR",
        )
        return False

    سجل(f"تم الوصول لقناة الاشتراك {قناة_عرض} (id={معرف}) وتثبيت المعرف للفحص السريع.", "INFO")

    إضافية = قائمة_الاشتراكات()
    if إضافية:
        سجل(f"قنوات اشتراك إضافية من المطور: {len(إضافية)}", "INFO")

    if not BOT_ID:
        return True

    data = _طلب("getChatMember", {"chat_id": معرف, "user_id": BOT_ID}, timeout=10)
    if data.get("ok"):
        حالة = str((data.get("result") or {}).get("status") or "")
        if حالة in ("administrator", "creator"):
            صلاحيات = (data.get("result") or {}).get("can_invite_users")
            سجل(f"البوت مشرف في {قناة_عرض} (can_invite_users={صلاحيات}).", "INFO")
            return True
        سجل(f"البوت عضو في {قناة_عرض} لكنه ليس مشرفاً ({حالة}) — الفحص قد يفشل.", "WARN")
        return True

    سجل(
        f"تعذر التحقق من صلاحية البوت في {قناة_عرض}: {data.get('description') or 'بلا تفصيل'}"
        " | ارفع البوت مشرفاً بصلاحية دعوة الأعضاء.",
        "WARN",
    )
    return False


# ================= POLLING RECOVERY =================
def ازل_الويب_هوك():
    data = _طلب("deleteWebhook", {"drop_pending_updates": False}, timeout=10)
    return bool(data.get("ok"))


def اعادة_مزامنة(offset):
    try:
        r = HTTP.get(
            API + "getUpdates",
            params={"offset": -1, "timeout": 0, "limit": 1},
            timeout=15,
        ).json()
        if isinstance(r, dict) and r.get("ok"):
            res = r.get("result") or []
            if res:
                return res[-1].get("update_id", 0) + 1
            return offset
    except Exception:
        pass
    return offset


def فحص_التوكن():
    global BOT_ID
    data = _طلب("getMe", timeout=10)
    if data.get("ok"):
        me = data.get("result") or {}
        try:
            BOT_ID = int(me.get("id") or 0)
        except (TypeError, ValueError):
            BOT_ID = 0
        سجل(f"التوكن سليم: @{me.get('username')} (id={BOT_ID})")
        return True
    سجل(f"فحص التوكن فشل: {data.get('description')}", "ERROR")
    return False


def فحص_المظهر():
    global استخدم_الالوان, استخدم_الملصق
    try:
        مراحل = []
        if استخدم_الالوان and استخدم_الملصق:
            مراحل.append((True, True))
        if استخدم_الالوان:
            مراحل.append((True, False))
        if استخدم_الملصق:
            مراحل.append((False, True))
        if not مراحل:
            return
        for أ, م in مراحل:
            زر = {"text": "فحص", "callback_data": "dash_home"}
            if أ:
                زر["style"] = STYLE
            if م:
                زر["icon_custom_emoji_id"] = ICON
            data = _طلب(
                "sendMessage",
                {"chat_id": OWNER_ID, "text": "فحص المظهر", "reply_markup": {"inline_keyboard": [[زر]]}},
                timeout=10,
            )
            if data.get("ok"):
                mid = (data.get("result") or {}).get("message_id")
                if mid:
                    delete_message(OWNER_ID, mid)
                if not أ:
                    استخدم_الالوان = False
                if not م:
                    استخدم_الملصق = False
                return
            d = str(data.get("description", "")).lower()
            if "chat not found" in d or "blocked" in d or "bot was" in d:
                return
        اطفئ_الزينة()
    except Exception as e:
        سجل(f"فحص المظهر استثناء: {e}", "WARN")


# ================= DASHBOARD =================
def لوحة_المفاتيح(user_id):
    زر_بدء = {
        "text": "بدء الابلاغ",
        "callback_data": "dash_start",
        "style": "success",
    }
    if ICON_بدء:
        زر_بدء["icon_custom_emoji_id"] = ICON_بدء
    elif ICON_نص:
        زر_بدء["icon_custom_emoji_id"] = ICON_نص

    زر_روابط = {"text": "اضافة روابط", "callback_data": "dash_add_links"}
    if ICON_روابط:
        زر_روابط["icon_custom_emoji_id"] = ICON_روابط

    زر_مخالفة = {"text": "نوع المخالفة", "callback_data": "dash_violation"}
    if ICON_مخالفة:
        زر_مخالفة["icon_custom_emoji_id"] = ICON_مخالفة

    زر_عدد = {"text": "عدد البلاغات", "callback_data": "dash_count"}
    if ICON_رجوع:
        زر_عدد["icon_custom_emoji_id"] = ICON_رجوع
    elif ICON_مخالفة:
        زر_عدد["icon_custom_emoji_id"] = ICON_مخالفة

    زر_كليشه = {"text": "الكليشه", "callback_data": "dash_template"}
    if ICON_كليشه:
        زر_كليشه["icon_custom_emoji_id"] = ICON_كليشه

    زر_معلومات = {"text": "المعلومات", "callback_data": "dash_info"}
    if ICON_معلومات:
        زر_معلومات["icon_custom_emoji_id"] = ICON_معلومات

    زر_تأخير = {"text": "التأخير", "callback_data": "dash_sleep"}
    if ICON_تأخير:
        زر_تأخير["icon_custom_emoji_id"] = ICON_تأخير

    زر_حساباتي = {"text": "حساباتي", "callback_data": "dash_accounts", "style": "danger"}
    if ICON_حساباتي:
        زر_حساباتي["icon_custom_emoji_id"] = ICON_حساباتي

    زر_مطور = {"text": "المطور", "url": DEV_URL, "style": "danger"}
    if ICON_مطور:
        زر_مطور["icon_custom_emoji_id"] = ICON_مطور

    kb = [
        [زر_روابط, زر_مخالفة],
        [زر_عدد, زر_كليشه],
        [زر_معلومات, زر_تأخير],
        [زر_حذف("حذف الروابط", "dash_links"),
         زر_حذف("حذف المعلومات", "dash_clear_all")],
        [زر_بدء],
        [{"text": "انضمام لمحادثة خاصة", "callback_data": "dash_join", "style": "primary"}],
        [زر_حساباتي, زر_مطور],
    ]
    if int(user_id) == OWNER_ID:
        kb.append([{"text": "اشتراك اجباري", "callback_data": "dash_force", "style": "danger"}])
    return {"inline_keyboard": kb}


def نص_اللوحة(name, accs, total):
    م = ملصق()
    return (
        f"{م} أهلاً {name}\n\n"
        f"{م} بوت شد داخلي الاطياف المتطور\n"
        "=================\n\n"
        f"{م} عدد حساباتك: {accs}\n"
        f"{م} عدد الابلاغات: {total}"
    )


def show_dashboard(
    chat_id,
    message_id=None,
    user_id=OWNER_ID,
    first_name=None,
    تنقّل=False,
    إشعار=None,
    reply_to_message_id=None,
):
    state = get_state(user_id)

    with قفل_حالة:
        تغير_الخطوة = state.get("الخطوة") != "DASHBOARD"
        state["الخطوة"] = "DASHBOARD"
        state["مسار_التنقل"] = []
        state["خطوة_سابقة"] = None
        state["في_معلومات"] = False
        state["معلومات_رسائل"] = []

    if first_name:
        with قفل_حالة:
            تغير = state.get("name") != first_name
            state["name"] = first_name
        if تغير:
            save_user_stats(user_id, state["اجمالي_الابلاغات"], first_name)

    if تغير_الخطوة:
        try:
            حفظ_إعدادات(user_id, state)
        except Exception:
            pass

    with قفل_حالة:
        accs = len(state["الحسابات"])
        total = state["اجمالي_الابلاغات"]
        name = هروب(state["name"] or "المستخدم")
        if message_id:
            state["last_message_id"] = message_id

    text = نص_اللوحة(name, accs, total)
    if إشعار:
        text = f"{إشعار}\n\n{text}"
    kb = لوحة_المفاتيح(user_id)

    if message_id:
        new_id = edit_message_text(chat_id, message_id, text, kb, وضع="صورة")
    else:
        new_id = _ارسل_وفق_الوضع(chat_id, text, kb, reply_to_message_id=reply_to_message_id, وضع="صورة")

    with قفل_حالة:
        if new_id:
            state["last_message_id"] = new_id
        elif not state.get("last_message_id"):
            state["last_message_id"] = message_id
    return new_id


# ================= SCREENS =================
عدد_روابط_في_الصفحة = 20


def _عناصر_الروابط(user_id):
    """كل الروابط المحفوظة كعناصر (زر) — تُستخدم في شاشة الحذف."""
    state = get_state(user_id)
    with قفل_حالة:
        مجموعات = {k: list(v["معرفات"]) for k, v in state["المجموعات"].items()}

    عناصر = []
    for k, معرفات in مجموعات.items():
        for معرف in معرفات:
            عناصر.append({
                "نوع": "رابط",
                "نص": رابط_من(k, [معرف]),
                "بيانات": f"lnk_del:{k}|{معرف}",
            })

    أهداف = قائمة_الأهداف()
    if أهداف and int(user_id) == OWNER_ID:
        for i, هـ in enumerate(أهداف):
            عنوان = str(هـ.get("title") or هـ.get("value") or "هدف")
            if len(عنوان) > 22:
                عنوان = عنوان[:21] + "…"
            عناصر.append({
                "نوع": "هدف",
                "نص": f"حذف {_نوع_هدف_عربي(هـ)}: {عنوان}",
                "بيانات": f"lnk_tgt_del:{i}",
            })
    return عناصر


def شاشة_الروابط(user_id, chat_id, message_id=None, رد=None, تنقّل=False, إشعار=None, صفحة=None):
    """قائمة أزرار الروابط: الضغط على أي زر يحذف رابطه وتبقى الصفحة مفتوحة."""
    state = get_state(user_id)
    عناصر = _عناصر_الروابط(user_id)
    عدد = sum(1 for ع in عناصر if ع["نوع"] == "رابط")
    أهداف = sum(1 for ع in عناصر if ع["نوع"] == "هدف")

    if صفحة is None:
        with قفل_حالة:
            صفحة = int(state.get("صفحة_روابط") or 0)
    صفحات = max(1, (len(عناصر) + عدد_روابط_في_الصفحة - 1) // عدد_روابط_في_الصفحة)
    صفحة = max(0, min(int(صفحة), صفحات - 1))
    with قفل_حالة:
        state["صفحة_روابط"] = صفحة

    بداية = صفحة * عدد_روابط_في_الصفحة
    جزء = عناصر[بداية:بداية + عدد_روابط_في_الصفحة]

    kb = []
    for ع in جزء:
        kb.append([زر_حذف(ع["نص"], ع["بيانات"])])

    if صفحات > 1:
        سطر = []
        if صفحة > 0:
            سطر.append({"text": "السابق", "callback_data": f"lnk_page:{صفحة - 1}", "style": "primary"})
        if صفحة + 1 < صفحات:
            سطر.append({"text": "التالي", "callback_data": f"lnk_page:{صفحة + 1}", "style": "primary"})
        if سطر:
            kb.append(سطر)

    if عناصر:
        kb.append([زر_حذف("حذف جميع الروابط", "lnk_clear_all")])
    kb.append([زر_رجوع()])

    if عناصر:
        نص = f"الروابط المحفوظة: {عدد}\n\nاضغط على أي رابط لحذفه — تبقى الصفحة مفتوحة."
        if أهداف:
            نص += f"\nأهداف الإبلاغ: {أهداف}"
        if صفحات > 1:
            نص += f"\n\nالصفحة {صفحة + 1} من {صفحات}"
        نص += "\nزر «حذف جميع الروابط» يمسح كل الروابط ويرجعك للقائمة الرئيسية."
    else:
        نص = "لا توجد روابط محفوظة."
    if إشعار:
        نص = f"{إشعار}\n\n{نص}"

    if رد:
        رد()
    if message_id:
        return edit_message_text(chat_id, message_id, نص, {"inline_keyboard": kb}, تنقّل=تنقّل)
    return _ارسل_وفق_الوضع(chat_id, نص, {"inline_keyboard": kb})


def شاشة_الكليشه(user_id, chat_id, message_id=None, رد=None, تمت_اضافة=False, تنقّل=False, إشعار=None, وضع_إدخال=False):
    state = get_state(user_id)
    ضع_الخطوة(user_id, state, "WAITING_TEMPLATE")
    with قفل_حالة:
        كلايش = list(state["الكلايش"])

    if إشعار:
        نص = إشعار
    elif وضع_إدخال:
        نص = "أرسل نص الكليشه الآن\n\nتُضاف مباشرة لقائمة الكليشه وتُرسل مع البلاغ."
    elif تمت_اضافة:
        نص = "تم الحفظ — تمت إضافة الكليشه.\n\nتريد إضافة كليشه ثانية؟ أرسلها الآن، أو اضغط رجوع للحفظ."
    else:
        نص = "الكليشه\n\nأرسل نص الكليشه الآن لإضافته مباشرة."

    نص += f"\n====================\n\nالعدد: {len(كلايش)}\n"
    if كلايش:
        for i, ك in enumerate(كلايش, 1):
            نص += f"\n{i}.\n{هروب(ك)}\n"
    else:
        نص += "\nلا توجد كليشه محفوظة."

    kb = []
    for i, _ in enumerate(كلايش):
        kb.append([زر_حذف(f"حذف {i + 1}", f"tpl_del:{i}")])
    kb.append([زر_رجوع()])

    if رد:
        رد()
    if message_id:
        return _عرض_طويل(chat_id, message_id, نص, {"inline_keyboard": kb})
    return _عرض_طويل(chat_id, None, نص, {"inline_keyboard": kb})


def شاشة_تأكيد_المسح(chat_id, message_id, رد=None, تنقّل=False):
    if رد:
        رد()
    return edit_message_text(
        chat_id,
        message_id,
        "تأكيد حذف المعلومات\n====================\n\n"
        "سيتم حذف الروابط ونوع المخالفة والكليشه وعدد البلاغات والتأخير.\n"
        "الحسابات لن تُحذف.",
        {"inline_keyboard": [
            [زر_حذف("تأكيد الحذف", "clear_yes")],
            [زر_رجوع()],
        ]},
        تنقّل=تنقّل,
    )


def شاشة_الحسابات(sender_id, chat_id, message_id=None, رد=None, تنقّل=False, إشعار=None):
    محفوظة = تحميل_حسابات_المستخدم(sender_id)
    with قفل_حالة:
        get_state(sender_id)["الحسابات"] = محفوظة

    kb = []
    for i, acc in enumerate(محفوظة):
        اسم = هروب(رقم_عرض_هاتف(acc.get("هاتف")))
        kb.append([زر_حذف(f"حذف {i + 1} — {اسم}", f"acc_del:{i}")])
    kb.append([{"text": "اضافة حساب", "callback_data": "acc_add_phone", "style": "success"}])
    if محفوظة:
        kb.append([{"text": "فحص الحسابات", "callback_data": "acc_check", "style": "primary"}])
    kb.append([زر_رجوع()])

    نص = f"الحسابات المحفوظة: {len(محفوظة)} / {حد_الحسابات}\n\n"
    if محفوظة:
        for i, acc in enumerate(محفوظة, 1):
            نص += f"{i}. {رقم_عرض_هاتف(acc.get('هاتف'))}\n"

        نص += "\nاضغط على أي حساب لحذفه"
        نص += "\nالحذف يمسح الجلسة نهائياً"
        نص += "\nوزر «فحص الحسابات» يبيّن لك الشغالة والمتوقفة."
    else:
        نص += "لا توجد حسابات مضافة."
    if إشعار:
        نص = f"{إشعار}\n\n{نص}"
    if رد:
        رد()
    if message_id:
        return edit_message_text(chat_id, message_id, نص, {"inline_keyboard": kb}, تنقّل=تنقّل)
    return _ارسل_وفق_الوضع(chat_id, نص, {"inline_keyboard": kb})


def _تنبيه_حساب_موجود(user_id, chat_id, هاتف, message_id=None):
    نص = f"{ملصق_تحذير()} الحساب {رقم_عرض_هاتف(هاتف)} موجود في البوت"
    mid = None
    if message_id:
        mid = edit_message_text(chat_id, message_id, نص, None)
    if not mid:
        mid = send_message(chat_id, نص, no_tail=True, animate=False)

    try:
        time.sleep(مدة_رسالة_موجود)
    except Exception:
        pass

    delete_message(chat_id, mid)
    شاشة_الحسابات(user_id, chat_id, None)


def _فحص_الحسابات(user_id, chat_id, رد=None):
    حسابات = تحميل_حسابات_المستخدم(user_id)
    if رد:
        رد("جاري الفحص...")
    if not حسابات:
        send_message(chat_id, "لا توجد حسابات مضافة.", لوحة_رجوع())
        return

    msg_id = send_message(chat_id, "جاري فحص الحسابات...", None)

    def worker():
        شغالة = []
        متوقفة = []
        for acc in حسابات:
            اسم = رقم_عرض_هاتف(acc.get("هاتف"))
            try:
                سليم, سبب = _فحص_جلسة_حساب(acc)
            except Exception as e:
                سليم, سبب = False, وصف_خطا(e)
            if سليم:
                شغالة.append(اسم)
            else:
                متوقفة.append(f"{اسم} — {هروب(str(سبب or 'سبب غير معروف'))}")

        م1 = ملصق_زر()
        م2 = ملصق_تحذير()
        نص = f"{م2} نتيجة فحص الحسابات\n====================\n\n"
        نص += f"{م1} الشغالة: {len(شغالة)}\n"
        if شغالة:
            for i, اسم in enumerate(شغالة, 1):
                نص += f"{i}. {اسم}\n"
        else:
            نص += "لا يوجد.\n"

        نص += f"\n{م2} المتوقفة: {len(متوقفة)}\n"
        if متوقفة:
            for i, سطر in enumerate(متوقفة, 1):
                نص += f"{i}. {سطر}\n"
            نص += "\nالحذف يدوي من القائمة — الفحص لا يحذف شيئاً."
        else:
            نص += "لا يوجد."

        _تعديل_حالة(user_id, msg_id, قطع(نص, 3900), لوحة_رجوع())

    threading.Thread(target=worker, daemon=True).start()


# ================= DEV — FORCE SUBSCRIPTION =================
def _نوع_هدف_عربي(هـ):
    return "حساب"


def شاشة_الاشتراك_الاجباري(chat_id, message_id=None, رد=None, إشعار=None):
    subs = قائمة_الاشتراكات()

    نص = "الاشتراك الإجباري\n====================\n\n"
    نص += f"القنوات والكروبات: {len(subs)}"
    if إشعار:
        نص = f"{إشعار}\n\n{نص}"

    kb = []
    for i, س in enumerate(subs):
        عنوان = str(س.get("title") or س.get("chat") or "قناة").strip()
        if len(عنوان) > 30:
            عنوان = عنوان[:29] + "…"
        kb.append([زر_حذف(عنوان, f"fsub_del:{i}")])

    kb.append([{"text": "اضافة قناة او كروب", "callback_data": "fsub_add", "style": "success"}])
    kb.append([زر_رجوع()])

    if رد:
        رد()
    if message_id:
        return edit_message_text(chat_id, message_id, قطع(نص, 3900), {"inline_keyboard": kb})
    return _ارسل_وفق_الوضع(chat_id, قطع(نص, 3900), {"inline_keyboard": kb})


# ---------- تحليل موحّد للروابط ----------
def _تحليل_رابط_موحد(سطر):
    نص = (سطر or "").strip().split("?")[0].split("#")[0].rstrip("/")
    if not نص:
        return None

    m = re.match(r"^(?:https?://)?t\.me/c/(\d+)/(\d+)$", نص)
    if m:
        return "msg_private", "-100" + m.group(1), int(m.group(2))

    m = re.match(r"^(?:https?://)?t\.me/([A-Za-z0-9_]{4,})/(\d+)$", نص)
    if m:
        return "msg_public", m.group(1), int(m.group(2))

    m = re.match(r"^(?:https?://)?t\.me/(?:joinchat/|\+)([A-Za-z0-9_-]{8,})$", نص)
    if m:
        return "invite", m.group(1), None

    if re.match(r"^-100\d{6,}$", نص):
        return "id", نص, None

    m = re.match(r"^(?:https?://)?t\.me/([A-Za-z0-9_]{4,})$", نص)
    if m and m.group(1).lower() not in ("c", "joinchat", "s", "addstickers", "share"):
        return "public", m.group(1), None

    m = re.match(r"^@?([A-Za-z0-9_]{4,32})$", نص)
    if m:
        return "public", m.group(1), None

    return None


def _حل_قناة(نوع, قيمة):
    if نوع == "id":
        محاولات = [قيمة]
    elif نوع == "public":
        محاولات = ["@" + قيمة]
    else:
        محاولات = [f"https://t.me/+{قيمة}"]
    تفصيل = "تعذر الوصول"
    for محاولة in محاولات:
        data = _طلب("getChat", {"chat_id": محاولة}, timeout=10)
        if data.get("ok"):
            return data.get("result") or {}, ""
        تفصيل = str(data.get("description") or "تعذر الوصول")
    return None, تفصيل


# ================= REPORT ENGINE =================
def وصف_خطا(e):
    if isinstance(e, errors.FloodWaitError):
        return f"انتظار {e.seconds}s"
    if isinstance(e, errors.rpcerrorlist.ChatWriteForbiddenError):
        return "محادثة للقراءة فقط"
    if isinstance(e, errors.rpcerrorlist.ChannelPrivateError):
        return "قناة خاصة"
    if isinstance(e, errors.rpcerrorlist.UserBannedInChannelError):
        return "محظور في القناة"
    if isinstance(e, errors.rpcerrorlist.ChatAdminRequiredError):
        return "صلاحية مفقودة"
    if isinstance(e, (errors.rpcerrorlist.MessageIdInvalidError, errors.rpcerrorlist.ChannelInvalidError)):
        return "معرف غير صالح"
    if isinstance(e, (errors.TimedOutError, asyncio.TimeoutError, OSError)):
        return "شبكة"
    نص = str(e) or e.__class__.__name__
    return نص[:120]


_أخطاء_حظر_أو_حذف = tuple(
    c for c in (
        getattr(errors.rpcerrorlist, "ChatWriteForbiddenError", None),
        getattr(errors.rpcerrorlist, "ChannelPrivateError", None),
        getattr(errors.rpcerrorlist, "UserBannedInChannelError", None),
        getattr(errors.rpcerrorlist, "ChatAdminRequiredError", None),
        getattr(errors.rpcerrorlist, "ChannelInvalidError", None),
        getattr(errors.rpcerrorlist, "MessageIdInvalidError", None),
    ) if c
)
_أخطاء_شبكة = (errors.TimedOutError, asyncio.TimeoutError, OSError)


def _قناة_عرض_من(محادثة):
    نص = str(محادثة).strip()
    if نص.startswith("@"):
        return نص
    try:
        رقم = رقم_قناة_مجرد(محادثة)
        return int(f"-100{رقم}")
    except (TypeError, ValueError):
        return محادثة


# خريطة أنواع المخالفات إلى أسباب تيليجرام الرسمية (InputReportReason*)
خريطة_أسباب_البلاغ = {
    "لم يعجبني": "Spam",
    "إساءة للأطفال": "ChildAbuse",
    "إساءة جنسية للأطفال": "ChildAbuse",
    "اعتداء جنسي على الأطفال": "ChildAbuse",
    "إهانات أو معلومات مضللة": "Other",
    "رسومات أو محتوى مشبوه": "Violence",
    "عنف": "Violence",
    "عنف شديد، تشريح": "Violence",
    "خطاب أو رموز كراهية": "Other",
    "دعوة للعنف": "Violence",
    "جريمة منظمة": "Other",
    "إرهاب": "Violence",
    "إساءة لحيوان": "Other",
    "أسلحة": "Other",
    "مخدرات": "IllegalDrugs",
    "وثائق مزيفة": "Fake",
    "مال مزيف": "Fake",
    "أدوات وبرامج اختراق": "Other",
    "بضائع مزيفة": "Fake",
    "سلع وخدمات أخرى": "Other",
    "سلع وخدمات غير قانونية": "Other",
    "خدمات جنسية غير مصرّح بها": "Pornography",
    "صور جنسية دون موافقة": "Pornography",
    "إباحية": "Pornography",
    "محتوى جنسي غير قانوني آخر": "Pornography",
    "محتوى للكبار غير قانوني": "Pornography",
    "صور خاصة": "PersonalDetails",
    "رقم الهاتف": "PersonalDetails",
    "العنوان": "PersonalDetails",
    "وثائق أو بيانات مسروقة": "PersonalDetails",
    "معلومات شخصية أخرى": "PersonalDetails",
    "معلومات خاصة": "PersonalDetails",
    "انتحال شخصية": "Fake",
    "مطالبات مالية خادعة أو غير واقعية": "Fake",
    "برامج ضارة أو تصيّد": "Spam",
    "بائع أو منتج أو خدمة احتيالية": "Fake",
    "نصب أو احتيال": "Fake",
    "حقوق النشر": "Copyright",
    "إزعاج": "Spam",
    "ترويج لمحتوى غير قانوني": "Other",
    "الترويج لمحتوى آخر": "Spam",
    "معلومات مزيفة أو تشهير": "Fake",
    "شيء آخر": "Other",
    "ليس مخالفاً، ولكن يجب إزالته": "Other",
}

# كلمات مفتاحية لاختيار الخيار الصحيح من قائمة خيارات تيليجرام (الإصدارات الحديثة)
كلمات_أسباب_البلاغ = {
    "ChildAbuse": ("طفل", "أطفال", "اطفال", "طفلة", "child", "minor"),
    "Pornography": ("إباح", "اباح", "جنس", "عاري", "porn", "sexual", "adult"),
    "Violence": ("عنف", "إرهاب", "ارهاب", "تشريح", "violen", "terror", "gore"),
    "IllegalDrugs": ("مخدر", "مخدرات", "drug", "narcotic"),
    "PersonalDetails": ("شخص", "خاص", "خصوص", "personal", "private", "office"),
    "Fake": ("احتيال", "نصب", "مزيف", "مزيفة", "تزييف", "fake", "scam", "fraud", "misl", "imperson"),
    "Copyright": ("حقوق", "نسخ", "copyright", "dmca"),
    "Spam": ("إزعاج", "ازعاج", "سبام", "مزعج", "spam", "nuisance"),
    "Other": ("أخرى", "اخرى", "شيء آخر", "other", "else"),
}


def _صنف_سبب_تيليجرام(مفتاح):
    اسم = str(مفتاح or "").strip()
    نوع = خريطة_أسباب_البلاغ.get(اسم)
    if not نوع:
        from_top = تطبيع_النص(اسم)
        for k, v in خريطة_أسباب_البلاغ.items():
            if تطبيع_النص(k) == from_top:
                نوع = v
                break
    if not نوع:
        for م in مرادفات.get(اسم, []):
            for k, v in خريطة_أسباب_البلاغ.items():
                if str(k).lower() in str(م).lower() or str(م).lower() in str(k).lower():
                    نوع = v
                    break
            if نوع:
                break
    if not نوع:
        نوع = "Other"

    for تسمية in ("InputReportReason" + نوع, "ReportReason" + نوع):
        كائن = getattr(types, تسمية, None)
        if isinstance(كائن, type):
            try:
                return كائن()
            except Exception:
                pass
    for تسمية in ("InputReportReasonOther", "ReportReasonOther", "InputReportReasonSpam", "ReportReasonSpam"):
        كائن = getattr(types, تسمية, None)
        if isinstance(كائن, type):
            try:
                return كائن()
            except Exception:
                pass
    try:
        from telethon.tl.types import InputReportReasonOther as _أخرى
        return _أخرى()
    except Exception:
        return None


def _سبب_بلاغ(مفتاح):
    return _صنف_سبب_تيليجرام(مفتاح)


def _نوع_سبب_عربي(سبب_بلاغ):
    اسم = type(سبب_بلاغ).__name__ if سبب_بلاغ is not None else ""
    for بادئة in ("InputReportReason", "ReportReason"):
        if اسم.startswith(بادئة):
            return اسم[len(بادئة):]
    return "Other"


def _اختيار_خيار_بلاغ(خيارات, سبب_بلاغ):
    نوع = _نوع_سبب_عربي(سبب_بلاغ)
    كلمات = كلمات_أسباب_البلاغ.get(نوع, ()) + كلمات_أسباب_البلاغ.get("Other", ())
    for خ in خيارات:
        نص = (str(getattr(خ, "text", "") or "") + " " + str(getattr(خ, "option", "") or "")).lower()
        for كلمة in كلمات:
            if str(كلمة).lower() in نص:
                return getattr(خ, "option", b"") or b""
    أول = خيارات[0]
    return getattr(أول, "option", b"") or b""


def _معاملات_طلب_البلاغ():
    try:
        import inspect as _inspect
        return set(_inspect.signature(functions.messages.ReportRequest.__init__).parameters.keys())
    except Exception:
        return set()


async def _إرسال_بلاغ(عميل, نظير, معرفات, سبب_بلاغ, نص_بلاغ, مهلة=None):
    مهلة = مهلة or مهلة_فحص_الوجهة
    أرقام = []
    for x in (معرفات or []):
        try:
            رقم = int(x)
        except (TypeError, ValueError):
            continue
        if رقم > 0:
            أرقام.append(رقم)
    أرقام = أرقام[:اقصى_معرفات_بالطلب]

    if not أرقام:
        await asyncio.wait_for(
            عميل(ReportPeerRequest(peer=نظير, reason=سبب_بلاغ, message=نص_بلاغ)),
            timeout=مهلة,
        )
        return True

    معاملات = _معاملات_طلب_البلاغ()

    if "reason" in معاملات:
        await asyncio.wait_for(
            عميل(functions.messages.ReportRequest(peer=نظير, id=أرقام, reason=سبب_بلاغ, message=نص_بلاغ)),
            timeout=مهلة,
        )
        return True

    نتيجة = await asyncio.wait_for(
        عميل(functions.messages.ReportRequest(peer=نظير, id=أرقام, option=b"", message="")),
        timeout=مهلة,
    )
    نوع_خيارات = getattr(types, "ReportResultChooseOption", None)
    نوع_تعليق = getattr(types, "ReportResultAddComment", None)
    for _ in range(2):
        if isinstance(نوع_خيارات, type) and isinstance(نتيجة, نوع_خيارات):
            خيارات = list(getattr(نتيجة, "options", None) or [])
            if not خيارات:
                break
            منتقى = _اختيار_خيار_بلاغ(خيارات, سبب_بلاغ)
            نتيجة = await asyncio.wait_for(
                عميل(functions.messages.ReportRequest(
                    peer=نظير, id=أرقام, option=منتقى, message=نص_بلاغ)),
                timeout=مهلة,
            )
            continue
        if isinstance(نوع_تعليق, type) and isinstance(نتيجة, نوع_تعليق):
            await asyncio.wait_for(
                عميل(functions.messages.ReportRequest(
                    peer=نظير, id=أرقام, option=getattr(نتيجة, "option", b"") or b"", message=نص_بلاغ)),
                timeout=مهلة,
            )
        break
    return True


def _سجّل_فشل(احصائيات, تسمية, فشل=1):
    صف = احصائيات.get(تسمية) or {"نجح": 0, "فشل": 0}
    صف["فشل"] = int(صف.get("فشل") or 0) + فشل
    احصائيات[تسمية] = صف


def _تخطي_حساب(user_id, state, رابط, تسمية, تفصيل, مشترك, مفتاح="تعذر"):
    with قفل_حالة:
        if len(state["تخطي"]) >= اقصى_تخطي:
            state["تخطي"].pop(0)
        state["تخطي"].append(هروب(f"{تسمية} — {رابط} — {تفصيل or مفتاح}"))


def _إيقاف_وجهة(user_id, state, مفتاح_وجهة, رابط, سبب_إيقاف):
    with قفل_حالة:
        قائمة = state.setdefault("وجهات_متوقفة", [])
        if مفتاح_وجهة not in قائمة:
            قائمة.append(مفتاح_وجهة)
        كل = list(state.get("كل_الأهداف") or [])
        مبعوصة = list(state.get("أهداف_مبعوصة") or [])
    _تنبيه_عملية(user_id, تنبيه_بعص_هدف(رابط))
    if كل and set(كل).issubset(set(مبعوصة) | {مفتاح_وجهة}):
        _تنبيه_كل_الأهداف(user_id, state)
    return True


def _إشعار_حذف(user_id, state, محادثة, معرف):
    with قفل_حالة:
        if معرف in state["محذوفات_مُشعرة"]:
            return
        state["محذوفات_مُشعرة"].append(معرف)
    _تنبيه_عملية(user_id, تنبيه_حذف_رسالة(معرف))


def _ارسل_إشعار(user_id, نص, no_tail=False):
    try:
        return send_message(user_id, نص, no_tail=no_tail, animate=False)
    except Exception:
        return None


def _تنبيه_كل_الأهداف(user_id, state):
    with قفل_حالة:
        if state.get("أُشعر_كل_مبعوص"):
            return
        state["أُشعر_كل_مبعوص"] = True
    _تنبيه_عملية(user_id, تنبيه_كل_الاهداف_مبعوصة())


def _تنبيه_هدف_مبعوص(user_id, state, مفتاح_هدف, رابط_هدف):
    with قفل_حالة:
        if مفتاح_هدف in (state.get("أهداف_مبعوصة") or []):
            return
        state.setdefault("أهداف_مبعوصة", []).append(مفتاح_هدف)
    _تنبيه_عملية(user_id, تنبيه_بعص_هدف(رابط_هدف))
    كل = state.get("كل_الأهداف") or []
    مبعوصة = state.get("أهداف_مبعوصة") or []
    if كل and set(كل).issubset(set(مبعوصة)):
        _تنبيه_كل_الأهداف(user_id, state)


def _تنبيه_حذف_كلي(user_id, state):
    with قفل_حالة:
        if state.get("أُشعر_حذف_الكلي"):
            return
        state["أُشعر_حذف_الكلي"] = True
    _تنبيه_عملية(user_id, تنبيه_حذف_الكل())


def _رسالة_في_محادثة(user_id):
    try:
        ن = random.getrandbits(40)
        return send_message(user_id, f"رسالة تعريف {ن}", no_tail=True, animate=False)
    except Exception:
        return None


async def _جولة_شجرة(عميل, كيان, معرفات, سبب_شجرة, نص_بلاغ):
    try:
        await _إرسال_بلاغ(عميل, كيان, معرفات, سبب_شجرة, نص_بلاغ, مهلة=مهلة_فحص_الوجهة)
        return "نجح", ""
    except errors.FloodWaitError as e:
        return "انتظار", e.seconds
    except _أخطاء_حظر_أو_حذف as e:
        return "محظورة", وصف_خطا(e)
    except _أخطاء_شبكة as e:
        return "شبكة", وصف_خطا(e)
    except errors.RPCError as e:
        return "خطأ", وصف_خطا(e)
    except Exception as e:
        return "خطأ", وصف_خطا(e)


async def _فحص_هدف_الكيان(عميل, هـ, اسم):
    try:
        كيان = await asyncio.wait_for(عميل.get_entity(هـ.get("value")), timeout=مهلة_فحص_الوجهة)
    except errors.FloodWaitError as e:
        return "انتظار", e.seconds
    except _أخطاء_حظر_أو_حذف as e:
        return "محظورة", وصف_خطا(e)
    except _أخطاء_شبكة as e:
        return "شبكة", وصف_خطا(e)
    except errors.RPCError as e:
        return "محذوفة", وصف_خطا(e)
    except Exception as e:
        return "خطأ", وصف_خطا(e)

    if هـ.get("msg_id"):
        try:
            await asyncio.wait_for(عميل.get_messages(كيان, ids=[هـ.get("msg_id")]), timeout=مهلة_فحص_الوجهة)
        except errors.FloodWaitError as e:
            return "انتظار", e.seconds
        except _أخطاء_حظر_أو_حذف as e:
            return "محظورة", وصف_خطا(e)
        except _أخطاء_شبكة as e:
            return "شبكة", وصف_خطا(e)
        except Exception as e:
            return "خطأ", وصف_خطا(e)
    return "موجودة", ""


async def _فحص_الوجهة(عميل, وجهة, معرفات, خاص):
    try:
        كيان = await asyncio.wait_for(عميل.get_entity(وجهة), timeout=مهلة_فحص_الوجهة)
    except errors.FloodWaitError as e:
        return "انتظار", e.seconds, list(معرفات)
    except _أخطاء_حظر_أو_حذف as e:
        return "محظورة", وصف_خطا(e), list(معرفات)
    except _أخطاء_شبكة as e:
        return "شبكة", وصف_خطا(e), list(معرفات)
    except errors.RPCError as e:
        return "محذوفة", وصف_خطا(e), list(معرفات)
    except Exception as e:
        return "خطأ", وصف_خطا(e), list(معرفات)

    معرفات = [int(x) for x in معرفات][:اقصى_معرفات_بالطلب]
    try:
        رسائل = await asyncio.wait_for(عميل.get_messages(كيان, ids=معرفات), timeout=مهلة_فحص_الوجهة)
    except errors.FloodWaitError as e:
        return "انتظار", e.seconds, معرفات
    except _أخطاء_حظر_أو_حذف as e:
        return "محظورة", وصف_خطا(e), معرفات
    except _أخطاء_شبكة as e:
        return "شبكة", وصف_خطا(e), معرفات
    except errors.RPCError as e:
        return "محذوفة", وصف_خطا(e), معرفات
    except Exception as e:
        return "خطأ", وصف_خطا(e), معرفات

    موجودة = []
    محذوفة = []
    for i, رسالة in enumerate(رسائل):
        if رسالة is None:
            محذوفة.append(معرفات[i])
        else:
            موجودة.append(معرفات[i])

    if معرفات and not موجودة:
        return "محذوفة", "", معرفات

    if محذوفة:
        موجودة.extend(معرفات[len(رسائل):])
        return "بعض_محذوف", "", موجودة
    return "موجودة", "", معرفات


async def _فحص_آمن(عميل, وجهة, معرفات, خاص, محذوفة):
    try:
        حالة, تفصيل, جديدة = await asyncio.wait_for(
            _فحص_الوجهة(عميل, وجهة, معرفات, خاص),
            timeout=مهلة_فحص_الوجهة + 5,
        )
    except asyncio.TimeoutError:
        return "شبكة", "شبكة", list(معرفات)
    if حالة == "بعض_محذوف":
        محذوفة.update(i for i in معرفات if i not in جديدة)
        return "موجودة", "", جديدة
    return حالة, تفصيل, جديدة


async def _انتظار_فلود(state, ثواني):
    try:
        ثواني = int(ثواني)
    except (TypeError, ValueError):
        ثواني = 5
    ثواني = min(ثواني, اقصى_انتظار_فلود)
    for _ in range(max(1, ثواني * 2)):
        if state.get("إيقاف"):
            return
        await asyncio.sleep(0.5)


async def _انتظار_قابل(سجل_تشغيل, ثواني):
    نهاية = time.monotonic() + max(0.0, float(ثواني))
    while True:
        if سجل_تشغيل["علم"].is_set():
            return
        باقي = نهاية - time.monotonic()
        if باقي <= 0:
            return
        await asyncio.sleep(0.05 if باقي > 0.05 else باقي)


def _اكتمال_رسالة(state):
    with قفل_حالة:
        احصائيات = dict(state["احصائيات"])
        مسار = list(state.get("مسار_المخالفة") or [])
        بداية = state.get("_بداية_التشغيل")
        مدة = int(time.time() - بداية) if بداية else 0
        عدد_الحسابات = len(state.get("الحسابات") or [])

    م_زر = ملصق_زر("")
    م_نص = ملصق("")
    النوع = مسار[-1] if مسار else "غير محدد"
    مجموع_نجح = sum(int(صف.get("نجح", 0)) for صف in احصائيات.values())
    مجموع_فشل = sum(int(صف.get("فشل", 0)) for صف in احصائيات.values())

    نص = (
        f"{م_زر} انتهى الإبلاغ\n\n"
        f"{م_زر} النوع: {هروب(str(النوع))}\n"
        f"{م_نص} نجح: {مجموع_نجح}\n"
        f"{م_نص} فشل: {مجموع_فشل}\n"
        f"{م_زر} المدة: {مدة}s\n"
        f"{م_زر} الحسابات: {عدد_الحسابات}"
    )
    return قطع(نص, 3900)


def _ازرار_تشغيل(جارٍ=True, نجح=0, فشل=0):
    if جارٍ:
        return {
            "inline_keyboard": [
                [
                    {"text": str(نجح), "callback_data": "noop", "style": "success"},
                    {"text": str(فشل), "callback_data": "noop", "style": "danger"},
                ],
                [{"text": "ايقاف البلاغات", "callback_data": "dash_stop", "style": "danger"}],
            ]
        }
    return {
        "inline_keyboard": [
            [
                {"text": "اعادة الارسال", "callback_data": "dash_start", "style": "success"},
                زر_رجوع(),
            ]
        ]
    }


def أوقف_تشغيل(user_id):
    سجل_تشغيل = تشغيلات.get(user_id)
    if not سجل_تشغيل:
        return False
    سجل_تشغيل["علم"].set()
    حلقة = سجل_تشغيل.get("loop")
    if حلقة is None:
        return True

    def _الغاء():
        for t in list(سجل_تشغيل["مهام"]):
            try:
                if not t.done():
                    t.cancel()
            except Exception:
                pass

    try:
        حلقة.call_soon_threadsafe(_الغاء)
    except Exception:
        pass
    return True


def _تنفيذ_بلاغات(user_id, chat_id, msg_id, عدد, سليب, معرف_عملية, نص_سبب, مجموعات, أهداف):
    state = get_state(user_id)
    أهداف = أهداف or []
    سليب = max(0.0, float(سليب))

    سجل_تشغيل = {"loop": None, "مهام": set(), "علم": threading.Event()}
    تشغيلات[user_id] = سجل_تشغيل

    def _حالي():
        with قفل_حالة:
            return int(state.get("العملية", 0)) == معرف_عملية

    def _متوقفة():
        if سجل_تشغيل["علم"].is_set():
            return True
        return (not _حالي()) or bool(state.get("إيقاف"))

    def _عدّل(نص, kb, تسمية=False):
        nonlocal msg_id
        with قفل_حالة:
            آخر = state.get("_آخر_نص")
        if تسمية and msg_id and نص == آخر:
            if edit_message_markup(chat_id, msg_id, kb):
                return
        جديد = edit_message_text(chat_id, msg_id, نص, kb)
        if جديد and جديد != msg_id:
            msg_id = جديد
            with قفل_حالة:
                state["last_message_id"] = جديد
        with قفل_حالة:
            state["_آخر_نص"] = نص

    try:
        حلقة = asyncio.new_event_loop()
        asyncio.set_event_loop(حلقة)
    except Exception as e:
        send_message(chat_id, f"{ملصق_تحذير()} تعذر بدء التشغيل: {هروب(وصف_خطا(e))}", لوحة_رجوع())
        with قفل_حالة:
            state["جاري_الإرسال"] = False
        تشغيلات.pop(user_id, None)
        return
    سجل_تشغيل["loop"] = حلقة

    def _تسجيل_مهمة(coro):
        مهمة = asyncio.ensure_future(coro)
        سجل_تشغيل["مهام"].add(مهمة)
        مهمة.add_done_callback(lambda _t: سجل_تشغيل["مهام"].discard(_t))
        return مهمة

    async def _فحص_قبل(معرفات_أصلية, محادثة, خاص, حسابات_صالحة=None):
        حسابات_صالحة = حسابات_صالحة or []
        if not حسابات_صالحة:
            return "خطأ", "لا توجد حسابات صالحة", [], set()
        محذوفة = set()
        حالة, تفصيل, جديدة = await _فحص_آمن(حسابات_صالحة[0][1], محادثة, list(معرفات_أصلية), خاص, محذوفة)
        if حالة == "انتظار":
            await _انتظار_فلود(state, تفصيل)
            if _متوقفة():
                return "توقف", "", [], محذوفة
            حالة, تفصيل, جديدة = await _فحص_آمن(حسابات_صالحة[0][1], محادثة, list(معرفات_أصلية), خاص, محذوفة)
        if حالة in ("شبكة", "خطأ") and len(حسابات_صالحة) > 1:
            حالة2, تفصيل2, جديدة2 = await _فحص_آمن(حسابات_صالحة[1][1], محادثة, list(معرفات_أصلية), خاص, محذوفة)
            if حالة2 not in ("شبكة", "خطأ"):
                حالة, تفصيل, جديدة = حالة2, تفصيل2, جديدة2
        return حالة, تفصيل, جديدة, محذوفة

    async def _بلّغ_قناة(عميل, اسم, قناة, معرفات, تسمية, احصائيات, رابط_هـ, سبب_شجرة, نص_بلاغ):
        for معرف in معرفات:
            if _متوقفة():
                return
            نجح = False
            تفصيل = ""
            for محاولة in range(اقصى_محاولات_بلاغ):
                نتيجة, تفصيل2 = await _جولة_شجرة(عميل, قناة, [معرف], سبب_شجرة, نص_بلاغ)
                if نتيجة == "نجح":
                    نجح = True
                    break
                if نتيجة == "انتظار":
                    await _انتظار_فلود(state, تفصيل2)
                    continue
                if نتيجة == "شبكة" and محاولة + 1 < اقصى_محاولات_بلاغ:
                    await asyncio.sleep(1)
                    continue
                تفصيل = تفصيل2
                break

            with قفل_حالة:
                صف = احصائيات.get(تسمية) or {"نجح": 0, "فشل": 0}
                if نجح:
                    صف["نجح"] = int(صف.get("نجح") or 0) + 1
                    احصائيات[تسمية] = صف
                else:
                    صف["فشل"] = int(صف.get("فشل") or 0) + 1
                    احصائيات[تسمية] = صف
            if not نجح:
                _تخطي_حساب(user_id, state, رابط_هـ, تسمية, تفصيل, False)

    async def _حساب_على_هدف(عميل, اسم, هـ, احصائيات, مفتاح_هـ, رابط_هـ, سبب_شجرة, نص_بلاغ):
        if _متوقفة():
            return
        تسمية = f"{_نوع_هدف_عربي(هـ)}:{هـ.get('value')}"

        حالة, تفصيل = await _فحص_هدف_الكيان(عميل, هـ, اسم)
        if حالة == "انتظار":
            await _انتظار_فلود(state, تفصيل)
            if _متوقفة():
                return
            حالة, تفصيل = await _فحص_هدف_الكيان(عميل, هـ, اسم)

        if حالة == "محذوفة":
            _سجّل_فشل(احصائيات, تسمية)
            _تخطي_حساب(user_id, state, رابط_هـ, تسمية, تفصيل, False)
            _تنبيه_عملية(user_id, تنبيه_هدف_محذوف(رابط_هـ))
            _إيقاف_وجهة(user_id, state, مفتاح_هـ, رابط_هـ, "محذوف")
            return

        if حالة in ("محظورة", "شبكة", "خطأ"):
            _سجّل_فشل(احصائيات, تسمية)
            _تخطي_حساب(user_id, state, رابط_هـ, تسمية, تفصيل, False)
            return

        نجح = False
        تفصيل = ""
        for محاولة in range(اقصى_محاولات_بلاغ):
            نتيجة, تفصيل2 = await _ابلاغ_هدف_مرة(عميل, هـ, سبب_شجرة, نص_بلاغ)
            if نتيجة == "نجح":
                نجح = True
                break
            if نتيجة == "انتظار":
                await _انتظار_فلود(state, تفصيل2)
                continue
            if نتيجة == "شبكة" and محاولة + 1 < اقصى_محاولات_بلاغ:
                await asyncio.sleep(1)
                continue
            تفصيل = تفصيل2
            break

        with قفل_حالة:
            صف = احصائيات.get(تسمية) or {"نجح": 0, "فشل": 0}
            if نجح:
                صف["نجح"] = int(صف.get("نجح") or 0) + 1
                احصائيات[تسمية] = صف
            else:
                صف["فشل"] = int(صف.get("فشل") or 0) + 1
                احصائيات[تسمية] = صف
        if not نجح:
            _تخطي_حساب(user_id, state, رابط_هـ, تسمية, تفصيل, False)

    async def _تشغيل():
        حسابات = تحميل_حسابات_المستخدم(user_id)
        if not حسابات:
            _عدّل("لا توجد حسابات مضافة.", لوحة_رجوع())
            return

        صالحة = []
        منتهية = []
        for حساب in حسابات:
            if _متوقفة():
                break
            اسم = رقم_عرض_هاتف(حساب.get("هاتف"))
            جلسة, خطأ = جلسة_صافية(حساب)
            if not جلسة:
                منتهية.append(حساب.get("جلسة"))
                _تخطي_حساب(user_id, state, "—", اسم, خطأ, True)
                continue

            api_id, api_hash, خطأ_api = بيانات_api_صحية(حساب)
            if not api_id:
                _تخطي_حساب(user_id, state, "—", اسم, خطأ_api, False)
                continue

            عميل = TelegramClient(StringSession(جلسة), api_id, api_hash, lang_code="ar", use_ipv6=False)
            try:
                await asyncio.wait_for(عميل.connect(), timeout=مهلة_الاتصال)
                if not await عميل.is_user_authorized():
                    raise errors.UnauthorizedError(request=None)
            except errors.FloodWaitError as e:
                try:
                    await عميل.disconnect()
                except Exception:
                    pass
                await _انتظار_فلود(state, e.seconds)
                _تخطي_حساب(user_id, state, "—", اسم, f"انتظار {e.seconds}s", False)
                continue
            except Exception as e:
                try:
                    await عميل.disconnect()
                except Exception:
                    pass
                _تخطي_حساب(user_id, state, "—", اسم, وصف_خطا(e), True)
                منتهية.append(حساب.get("جلسة"))
                continue
            صالحة.append((اسم, عميل))

        if not صالحة:
            _عدّل(
                قطع(f"{ملصق_تحذير()} لا توجد حسابات صالحة للابلاغ.\n\nالحسابات المتخطاة: {len(state['تخطي'])}", 3900),
                لوحة_رجوع(),
            )
            for ج in منتهية:
                if ج:
                    حذف_حساب_بالجلسة(ج)
            return

        with قفل_حالة:
            state["احصائيات"] = {}
            state["فشل_الوجهة"] = None
            state["_آخر_نص"] = None
            state["_بداية_التشغيل"] = time.time()

        عناصر = []
        for محادثة, مجموعة in مجموعات.items():
            if _متوقفة():
                break
            معرفات = list(مجموعة["معرفات"])[:اقصى_معرفات_بالطلب]
            if not معرفات:
                continue
            عناصر.append(("وجهة", محادثة, مجموعة, معرفات))
        for هـ in أهداف:
            if _متوقفة():
                break
            عناصر.append(("هدف", هـ, None, []))

        if not عناصر:
            _عدّل(f"{ملصق_تحذير()} لا توجد روابط صالحة.", لوحة_رجوع())
            return

        with قفل_حالة:
            state["كل_الأهداف"] = [f"هدف:{هـ.get('value')}" for هـ in أهداف]

        سبب_شجرة = _سبب_بلاغ(state["مسار_المخالفة"][-1] if state["مسار_المخالفة"] else "شيء آخر")
        أول_عنصر = True

        try:
            for _ in range(عدد):
                if _متوقفة():
                    break
                for نوع_عنصر, بيانات_عنصر, مجموعة, معرفات_أصلية in عناصر:
                    if _متوقفة():
                        break

                    if not أول_عنصر:
                        if _متوقفة():
                            break
                        await _انتظار_قابل(سجل_تشغيل, سليب)
                    أول_عنصر = False
                    if _متوقفة():
                        break

                    مهام = []
                    if نوع_عنصر == "وجهة":
                        محادثة = بيانات_عنصر
                        خاص = bool(مجموعة["خاص"])
                        تسمية = str(محادثة)
                        رابط = رابط_من(محادثة, معرفات_أصلية)
                        مفتاح_هـ = str(محادثة)
                        if مفتاح_هـ in state["وجهات_متوقفة"]:
                            continue
                        if not معرفات_أصلية:
                            continue

                        نص_حالة = (
                            f"{ملصق_زر()} جاري الابلاغ\n\n"
                            f"{ملصق_زر()} الرابط: {هروب(رابط)}\n"
                            f"{ملصق_زر()} الحسابات: {len(صالحة)}\n"
                            f"{ملصق_زر()} الهدف: {هروب(تسمية)}"
                        )
                        with قفل_حالة:
                            _م_نجح = sum(int(صف.get("نجح", 0)) for صف in state["احصائيات"].values())
                            _م_فشل = sum(int(صف.get("فشل", 0)) for صف in state["احصائيات"].values())
                        _عدّل(نص_حالة, _ازرار_تشغيل(True, _م_نجح, _م_فشل))
                        if _متوقفة():
                            break

                        حالة, تفصيل, معرفات, محذوفة = await _فحص_قبل(معرفات_أصلية, محادثة, خاص, صالحة)
                        if حالة == "توقف" or _متوقفة():
                            break

                        if حالة in ("محظورة", "شبكة"):
                            _سجّل_فشل(state["احصائيات"], تسمية, len(معرفات_أصلية))
                            _تخطي_حساب(user_id, state, رابط, تسمية, تفصيل, False)
                            if حالة == "محظورة":
                                _إيقاف_وجهة(user_id, state, مفتاح_هـ, رابط, "محظورة")
                            continue

                        if حالة == "محذوفة":
                            _سجّل_فشل(state["احصائيات"], تسمية, len(معرفات_أصلية) or 1)
                            _تخطي_حساب(user_id, state, رابط, تسمية, "محذوف", False)
                            _تنبيه_عملية(user_id, تنبيه_هدف_محذوف(رابط))
                            _إيقاف_وجهة(user_id, state, مفتاح_هـ, رابط, "محذوف")
                            continue

                        if حالة in ("مستحيل", "خطأ"):
                            _سجّل_فشل(state["احصائيات"], تسمية, len(معرفات_أصلية))
                            _تخطي_حساب(user_id, state, رابط, تسمية, تفصيل, False)
                            continue

                        if not معرفات:
                            _تخطي_حساب(user_id, state, رابط, تسمية, "لا روابط صالحة", False)
                            continue

                        for معرف in محذوفة:
                            _إشعار_حذف(user_id, state, محادثة, معرف)

                        قناة = _قناة_عرض_من(محادثة)
                        معرفات = list(معرفات)[:اقصى_معرفات_بالطلب]

                        for اسم, عميل in صالحة:
                            مهام.append(_تسجيل_مهمة(
                                _بلّغ_قناة(
                                    عميل, اسم, قناة, معرفات, تسمية,
                                    state["احصائيات"], رابط, سبب_شجرة, نص_سبب,
                                )
                            ))
                    else:
                        هـ = بيانات_عنصر
                        مفتاح_هـ = f"هدف:{هـ.get('value')}"
                        رابط_هـ = هـ.get("url") or f"https://t.me/{نظّف_يوزر(هـ.get('value'))}"
                        if مفتاح_هـ in state["وجهات_متوقفة"]:
                            continue
                        نص_حالة = (
                            f"{ملصق_زر()} جاري الابلاغ\n\n"
                            f"{ملصق_زر()} الرابط: {هروب(رابط_هـ)}\n"
                            f"{ملصق_زر()} الحسابات: {len(صالحة)}"
                        )
                        with قفل_حالة:
                            _م_نجح = sum(int(صف.get("نجح", 0)) for صف in state["احصائيات"].values())
                            _م_فشل = sum(int(صف.get("فشل", 0)) for صف in state["احصائيات"].values())
                        _عدّل(نص_حالة, _ازرار_تشغيل(True, _م_نجح, _م_فشل))
                        if _متوقفة():
                            break
                        for اسم, عميل in صالحة:
                            مهام.append(_تسجيل_مهمة(
                                _حساب_على_هدف(
                                    عميل, اسم, هـ, state["احصائيات"], مفتاح_هـ, رابط_هـ, سبب_شجرة, نص_سبب,
                                )
                            ))

                    if مهام:
                        await asyncio.gather(*مهام, return_exceptions=True)

                    with قفل_حالة:
                        if state.get("فشل_الوجهة"):
                            break

                with قفل_حالة:
                    if state.get("فشل_الوجهة"):
                        break

            if _حالي():
                _عدّل(_اكتمال_رسالة(state), _ازرار_تشغيل(False))
        finally:
            for _اسم, عميل in صالحة:
                try:
                    await عميل.disconnect()
                except Exception:
                    pass
            for ج in منتهية:
                if ج:
                    try:
                        حذف_حساب_بالجلسة(ج)
                    except Exception:
                        pass

    def _ختام_مضمون():
        with قفل_حالة:
            if state.get("جاري_الإرسال"):
                state["جاري_الإرسال"] = False
                state["إيقاف"] = False
                state["_نبض"] = 0.0

    try:
        حلقة.run_until_complete(_تشغيل())
    except Exception as e:
        سجل(f"تنفيذ البلاغات: {وصف_خطا(e)}", "ERROR")
    finally:
        _ختام_مضمون()
        try:
            حلقة.close()
        except Exception:
            pass
        تشغيلات.pop(user_id, None)

    try:
        with قفل_حالة:
            حفظ = dict(state)
        حفظ_إعدادات(user_id, حفظ)
    except Exception:
        pass


# ================= TREE =================
def _تسمية_عقدة(اسم, عقدة=None):
    اسم = str(اسم or "").strip()
    return اسم or "بدون اسم"


def _ابن_عقدة(مسار):
    عقدة = القائمة
    for اسم in مسار:
        if not isinstance(عقدة, dict) or اسم not in عقدة:
            return None
        عقدة = عقدة[اسم]
    return عقدة


def _عقدة_من_مسار(مسار):
    عقدة = القائمة
    if not مسار:
        return عقدة
    for اسم in مسار:
        if not isinstance(عقدة, dict):
            return None
        عقدة = عقدة.get(اسم)
        if عقدة is None:
            return None
    return عقدة


def _مسار_مخالفة(مسار):
    عقدة = _عقدة_من_مسار(مسار)
    if isinstance(عقدة, str):
        return list(مسار)
    return list(مسار)


# ================= TARGET REPORT =================
async def _حضّر_هدف_بلاغ(عميل, هـ):
    قيمة = str(هـ.get("value"))
    try:
        نظير = await asyncio.wait_for(عميل.get_entity(قيمة), timeout=مهلة_فحص_الوجهة)
        return نظير, ""
    except errors.FloodWaitError as e:
        return None, f"انتظار {e.seconds}s"
    except _أخطاء_شبكة as e:
        return None, وصف_خطا(e)
    except Exception as e:
        return None, وصف_خطا(e)


async def _ابلاغ_هدف_مرة(عميل, هـ, سبب_شجرة, نص_بلاغ):
    نظير, خطأ = await _حضّر_هدف_بلاغ(عميل, هـ)
    if نظير is None:
        return "خطأ", خطأ
    try:
        await asyncio.wait_for(
            عميل(ReportPeerRequest(peer=نظير, reason=سبب_شجرة, message=نص_بلاغ)),
            timeout=مهلة_البلاغ,
        )
        return "نجح", ""
    except errors.FloodWaitError as e:
        return "انتظار", e.seconds
    except _أخطاء_حظر_أو_حذف as e:
        return "محظورة", وصف_خطا(e)
    except _أخطاء_شبكة as e:
        return "شبكة", وصف_خطا(e)
    except errors.RPCError as e:
        return "خطأ", وصف_خطا(e)
    except Exception as e:
        return "خطأ", وصف_خطا(e)


async def _ابلاغ_هدف(عميل, اسم, هـ, احصائيات, مفتاح_هـ, رابط_هـ, سبب_شجرة, نص_بلاغ):
    تسمية = f"{_نوع_هدف_عربي(هـ)}:{هـ.get('value')}"
    حالة, تفصيل = await _فحص_هدف_الكيان(عميل, هـ, اسم)
    if حالة == "انتظار":
        await _انتظار_فلود({}, تفصيل)
        حالة, تفصيل = await _فحص_هدف_الكيان(عميل, هـ, اسم)

    if حالة in ("محظورة", "شبكة"):
        _سجّل_فشل(احصائيات, تسمية)
        return حالة
    if حالة == "محذوفة":
        _سجّل_فشل(احصائيات, تسمية)
        return "محذوفة"

    نجح = False
    for محاولة in range(اقصى_محاولات_بلاغ):
        نتيجة, تفصيل2 = await _ابلاغ_هدف_مرة(عميل, هـ, سبب_شجرة, نص_بلاغ)
        if نتيجة == "نجح":
            نجح = True
            break
        if نتيجة == "انتظار":
            await _انتظار_فلود({}, تفصيل2)
            continue
        if نتيجة == "شبكة" and محاولة + 1 < اقصى_محاولات_بلاغ:
            await asyncio.sleep(1)
            continue
        تفصيل = تفصيل2
        break

    صف = احصائيات.get(تسمية) or {"نجح": 0, "فشل": 0}
    if نجح:
        صف["نجح"] = int(صف.get("نجح") or 0) + 1
        احصائيات[تسمية] = صف
        return "نجح"
    _سجّل_فشل(احصائيات, تسمية)
    return "فشل"


# ================= JOIN =================
def شاشة_انضمام_خاص(user_id, chat_id, message_id=None, رد=None, إشعار=None):
    state = get_state(user_id)
    with قفل_حالة:
        state["الخطوة"] = "WAITING_JOIN_LINK"
        عدد = len(state.get("روابط_انضمام") or [])

    نص = f"{ملصق()} انضمام لمحادثة خاصة\n\n"
    نص += "أرسل رابط المحادثة الخاصة (دعوة أو يوزر)."
    if عدد:
        نص += f"\n\nالروابط المضافة: {عدد}"
    if إشعار:
        نص = f"{إشعار}\n\n{نص}"

    kb = {"inline_keyboard": [[زر_رجوع()]]}
    if رد:
        رد()
    if message_id:
        return edit_message_text(chat_id, message_id, نص, kb)
    return _ارسل_وفق_الوضع(chat_id, نص, kb)


def _انضمام_الحسابات(user_id, حسابات_snapshot, أهداف, msg_id_قديم=None):
    state = get_state(user_id)
    try:
        حلقة = asyncio.new_event_loop()
        asyncio.set_event_loop(حلقة)
    except Exception as e:
        with قفل_حالة:
            state["جاري_الانضمام"] = False
            state["إيقاف"] = False
            state["الخطوة"] = "DASHBOARD"
        send_message(user_id, f"{ملصق_تحذير()} تعذر بدء الانضمام: {هروب(وصف_خطا(e))}", لوحة_رجوع())
        return

    msg_id = msg_id_قديم

    async def _تشغيل():
        nonlocal msg_id
        if not msg_id:
            msg_id = _ارسل_حالة(user_id, "جاري الانضمام...", None)
        نجح = 0
        فشل = 0
        for acc in حسابات_snapshot:
            if state.get("إيقاف"):
                break
            جلسة, _خطأ = جلسة_صافية(acc)
            if not جلسة:
                فشل += 1
                continue
            api_id, api_hash, _خطأ_api = بيانات_api_صحية(acc)
            if not api_id:
                فشل += 1
                continue
            عميل = TelegramClient(StringSession(جلسة), api_id, api_hash, lang_code="ar", use_ipv6=False)
            try:
                await asyncio.wait_for(عميل.connect(), timeout=مهلة_الاتصال)
                if not await عميل.is_user_authorized():
                    فشل += 1
                    continue
                for هـ in أهداف:
                    try:
                        قيمة = هـ.get("value")
                        if هـ.get("kind") == "invite":
                            checked = await asyncio.wait_for(
                                عميل(functions.messages.CheckChatInviteRequest(قيمة)),
                                timeout=مهلة_فحص_الوجهة,
                            )
                            if isinstance(checked, types.ChatInviteAlready):
                                continue
                            await asyncio.wait_for(
                                عميل(functions.messages.ImportChatInviteRequest(قيمة)),
                                timeout=مهلة_فحص_الوجهة,
                            )
                        else:
                            كيان = await asyncio.wait_for(عميل.get_entity("@" + نظّف_يوزر(قيمة)), timeout=مهلة_فحص_الوجهة)
                            await asyncio.wait_for(
                                عميل(functions.channels.JoinChannelRequest(كيان)),
                                timeout=مهلة_فحص_الوجهة,
                            )
                        نجح += 1
                        await asyncio.sleep(random.uniform(تأخير_انضمام_أدنى, تأخير_انضمام_أقصى))
                    except errors.FloodWaitError as e:
                        await _انتظار_فلود(state, e.seconds)
                    except Exception:
                        فشل += 1
            except Exception:
                فشل += 1
            finally:
                try:
                    await عميل.disconnect()
                except Exception:
                    pass

            if msg_id:
                _تعديل_حالة(
                    user_id, msg_id,
                    f"{ملصق_زر()} جاري الانضمام\n\nنجح: {نجح}\n{ملصق_تحذير()} فشل: {فشل}",
                    None,
                )

        نص = f"{ملصق_زر()} انتهى الانضمام\n\nنجح: {نجح}\n{ملصق_تحذير()} فشل: {فشل}"
        if msg_id:
            _تعديل_حالة(user_id, msg_id, نص, لوحة_رجوع())
        else:
            send_message(user_id, نص, لوحة_رجوع())
        with قفل_حالة:
            state["جاري_الانضمام"] = False
            state["إيقاف"] = False
            state["الخطوة"] = "DASHBOARD"

    def run():
        try:
            حلقة.run_until_complete(_تشغيل())
        except Exception as e:
            سجل(f"انضمام: {وصف_خطا(e)}", "ERROR")
            with قفل_حالة:
                state["جاري_الانضمام"] = False
                state["إيقاف"] = False
        finally:
            try:
                حلقة.close()
            except Exception:
                pass

    threading.Thread(target=run, daemon=True).start()


def _مغادرة_محادثة_كل_الحسابات(user_id, محادثة, msg_id=None):
    حسابات = تحميل_حسابات_المستخدم(user_id)
    if not حسابات:
        send_message(user_id, "لا توجد حسابات مضافة.", لوحة_رجوع())
        return

    msg_id = _ارسل_حالة(user_id, "جاري المغادرة...", None)

    def worker():
        try:
            حلقة = asyncio.new_event_loop()
            asyncio.set_event_loop(حلقة)
        except Exception as e:
            _تعديل_حالة(user_id, msg_id, f"{ملصق_تحذير()} تعذر البدء: {هروب(وصف_خطا(e))}", لوحة_رجوع())
            return
        نجح = 0
        فشل = 0

        async def run():
            nonlocal نجح, فشل
            for acc in حسابات:
                جلسة, _خطأ = جلسة_صافية(acc)
                if not جلسة:
                    فشل += 1
                    continue
                api_id, api_hash, _خطأ_api = بيانات_api_صحية(acc)
                if not api_id:
                    فشل += 1
                    continue
                عميل = TelegramClient(StringSession(جلسة), api_id, api_hash, lang_code="ar", use_ipv6=False)
                try:
                    await asyncio.wait_for(عميل.connect(), timeout=مهلة_الاتصال)
                    if not await عميل.is_user_authorized():
                        فشل += 1
                        continue
                    if isinstance(محادثة, str) and محادثة.startswith("+"):
                        checked = await عميل(functions.messages.CheckChatInviteRequest(محادثة[1:]))
                        entity = checked.chat
                    else:
                        entity = await عميل.get_entity(محادثة)
                    await عميل(functions.channels.LeaveChannelRequest(entity))
                    نجح += 1
                except Exception:
                    فشل += 1
                finally:
                    try:
                        await عميل.disconnect()
                    except Exception:
                        pass

        try:
            حلقة.run_until_complete(run())
        except Exception as e:
            سجل(f"مغادرة: {وصف_خطا(e)}", "ERROR")
        finally:
            try:
                حلقة.close()
            except Exception:
                pass

        نص = f"{ملصق_زر()} انتهت المغادرة\n\nنجح: {نجح}\n{ملصق_تحذير()} فشل: {فشل}"
        _تعديل_حالة(user_id, msg_id, نص, لوحة_رجوع())

    threading.Thread(target=worker, daemon=True).start()


# ================= AUTH =================
def _محاولة_كود(هاتف, وضع="app"):
    try:
        حلقة = asyncio.new_event_loop()
    except Exception as e:
        return {"ok": False, "error": وصف_خطا(e)}
    asyncio.set_event_loop(حلقة)
    try:
        عميل = TelegramClient(StringSession(), DEFAULT_API_ID, DEFAULT_API_HASH, lang_code="ar", use_ipv6=False)
    except Exception as e:
        try:
            حلقة.close()
        except Exception:
            pass
        return {"ok": False, "error": وصف_خطا(e)}

    async def _runner():
        try:
            await عميل.connect()
        except Exception:
            return {"ok": False, "error": "تعذر الاتصال"}
        if await عميل.is_user_authorized():
            return {"ok": False, "error": "الحساب مسجل مسبقاً"}
        try:
            if وضع == "sms":
                sent = await عميل(functions.auth.SendCodeRequest(
                    phone_number=هاتف,
                    api_id=DEFAULT_API_ID,
                    api_hash=DEFAULT_API_HASH,
                    settings=types.CodeSettings(allow_flashcall=False),
                ))
            else:
                sent = await عميل.send_code_request(هاتف)
            return {
                "ok": True,
                "session": عميل.session.save(),
                "hash": sent.phone_code_hash,
                "type": type(sent.type).__name__ if getattr(sent, "type", None) else "",
                "timeout": getattr(sent, "timeout", None),
            }
        except errors.FloodWaitError as e:
            return {"ok": False, "flood": e.seconds}
        except errors.PhoneNumberInvalidError:
            return {"ok": False, "error": "الرقم غير صالح"}
        except errors.PhoneNumberBannedError:
            return {"ok": False, "error": "الرقم محظور"}
        except errors.ApiIdInvalidError:
            return {"ok": False, "error": "API غير صالح"}
        except Exception as e:
            return {"ok": False, "error": وصف_خطا(e)}

    try:
        return حلقة.run_until_complete(_runner())
    finally:
        try:
            حلقة.run_until_complete(عميل.disconnect())
        except Exception:
            pass
        try:
            حلقة.close()
        except Exception:
            pass


def _طلب_كود(بيانات):
    هاتف = (بيانات.get("هاتف") or "").strip()

    try:
        نتيجة = _محاولة_كود(هاتف, "app")
    except Exception as e:
        نتيجة = {"ok": False, "error": وصف_خطا(e)}

    if نتيجة.get("ok"):
        بيانات["جلسة"] = نتيجة["session"]
        بيانات["phone_code_hash"] = نتيجة["hash"]
        بيانات["نوع_الكود"] = نتيجة.get("type") or ""
        بيانات["إرسال"] = "app"
        if نتيجة.get("timeout"):
            بيانات["مهلة_الكود"] = نتيجة.get("timeout")
        return {**نتيجة, "recaptcha": "RecaptchaRequired" in (نتيجة.get("type") or "")}

    if نتيجة.get("flood"):
        return {**نتيجة, "recaptcha": False}

    try:
        نتيجة2 = _محاولة_كود(هاتف, "sms")
    except Exception as e:
        نتيجة2 = {"ok": False, "error": وصف_خطا(e)}

    if نتيجة2.get("ok"):
        بيانات["جلسة"] = نتيجة2["session"]
        بيانات["phone_code_hash"] = نتيجة2["hash"]
        بيانات["نوع_الكود"] = نتيجة2.get("type") or ""
        بيانات["إرسال"] = "sms"
        return {**نتيجة2, "recaptcha": "RecaptchaRequired" in (نتيجة2.get("type") or "")}

    return {**نتيجة2, "recaptcha": False}


def _إعادة_ارسال_الكود(بيانات):
    هاتف = (بيانات.get("هاتف") or "").strip()
    هاش = بيانات.get("phone_code_hash")
    جلسة = بيانات.get("جلسة")
    if not (هاتف and هاش and جلسة):
        return {"ok": False, "error": "الجلسة منتهية"}

    حلقة = asyncio.new_event_loop()
    asyncio.set_event_loop(حلقة)
    عميل = TelegramClient(StringSession(جلسة), DEFAULT_API_ID, DEFAULT_API_HASH, lang_code="ar", use_ipv6=False)

    async def _runner():
        await عميل.connect()
        try:
            await عميل(functions.auth.ResendCodeRequest(
                phone_number=هاتف,
                phone_code_hash=هاش,
            ))
            return {"ok": True}
        except errors.FloodWaitError as e:
            return {"ok": False, "flood": e.seconds}
        except Exception as e:
            return {"ok": False, "error": وصف_خطا(e)}

    try:
        return حلقة.run_until_complete(_runner())
    finally:
        try:
            حلقة.run_until_complete(عميل.disconnect())
        except Exception:
            pass
        try:
            حلقة.close()
        except Exception:
            pass


def _إكمال_الدخول(user_id, الرمز=None, كلمة_المرور=None):
    state = get_state(user_id)
    with قفل_حالة:
        بيانات = state.get("بيانات_مؤقتة")
    if not بيانات:
        return {"status": "error", "error": "انتهت صلاحية الجلسة، ابدأ الإضافة من جديد."}

    هاتف = بيانات.get("هاتف")
    جلسة = بيانات.get("جلسة")
    هاش = بيانات.get("phone_code_hash")

    if not جلسة:
        return {"status": "error", "error": "انتهت صلاحية الجلسة، ابدأ الإضافة من جديد."}

    حلقة = asyncio.new_event_loop()
    asyncio.set_event_loop(حلقة)
    عميل = TelegramClient(StringSession(جلسة), DEFAULT_API_ID, DEFAULT_API_HASH, lang_code="ar", use_ipv6=False)

    async def _دخول():
        await عميل.connect()
        if await عميل.is_user_authorized():
            return عميل.session.save()
        if كلمة_المرور is not None:
            await عميل.sign_in(password=كلمة_المرور)
            return عميل.session.save()
        try:
            await عميل.sign_in(phone=هاتف, code=الرمز, phone_code_hash=هاش)
            return عميل.session.save()
        except errors.SessionPasswordNeededError:
            بيانات["جلسة"] = عميل.session.save()
            raise
        except errors.PhoneCodeInvalidError:
            raise RuntimeError("الكود غير صحيح")
        except errors.PhoneCodeExpiredError:
            raise RuntimeError("الكود منتهي، اطلب كود جديد")
        except errors.FloodWaitError as e:
            raise RuntimeError(f"انتظر {e.seconds} ثانية")

    try:
        جلسة = حلقة.run_until_complete(_دخول())
        with قفل_حالة:
            بيانات["جلسة"] = جلسة
            بيانات.pop("phone_code_hash", None)
            accs = تحميل_حسابات_المستخدم(user_id)
            موجود = _حساب_موجود(user_id, هاتف=هاتف, جلسة=جلسة)
            if موجود:
                state["بيانات_مؤقتة"] = None
                return {"status": "duplicate", "phone": موجود}
            if len(accs) >= حد_الحسابات:
                state["بيانات_مؤقتة"] = None
                state["كود_رسالة"] = None
                return {"status": "error", "error": f"وصلت الحد الأقصى ({حد_الحسابات})"}
            سجل_حساب = dict(بيانات)
            سجل_حساب.setdefault("معرف_api", DEFAULT_API_ID)
            سجل_حساب.setdefault("مفتاح_api", DEFAULT_API_HASH)
            سجل_حساب["جلسة"] = تشفير_جلسة(جلسة)
            accs.append(سجل_حساب)
            حفظ_حسابات_المستخدم(user_id, accs)
            state["الحسابات"] = accs
            state["بيانات_مؤقتة"] = None
        return {"status": "ok"}
    except errors.SessionPasswordNeededError:
        return {"status": "need_2fa"}
    except RuntimeError as e:
        return {"status": "error", "error": str(e)}
    except Exception as e:
        return {"status": "error", "error": وصف_خطا(e)}
    finally:
        try:
            حلقة.run_until_complete(عميل.disconnect())
        except Exception:
            pass
        try:
            حلقة.close()
        except Exception:
            pass


# ================= WATCHDOG =================
def _فحص_جلسة_حساب(acc):
    جلسة, خطأ = جلسة_صافية(acc)
    if not جلسة:
        return False, خطأ
    api_id, api_hash, خطأ = بيانات_api_صحية(acc)
    if not api_id:
        return False, خطأ

    حلقة = asyncio.new_event_loop()
    asyncio.set_event_loop(حلقة)
    عميل = TelegramClient(StringSession(جلسة), api_id, api_hash, lang_code="ar", use_ipv6=False)

    async def _runner():
        await عميل.connect()
        try:
            await عميل.get_me()
            return True, ""
        except errors.FloodWaitError:
            return True, ""
        except Exception as e:
            if _جلسة_منتهية(وصف_خطا(e)):
                return False, وصف_خطا(e)
            return True, وصف_خطا(e)

    try:
        return حلقة.run_until_complete(_runner())
    except Exception as e:
        return True, وصف_خطا(e)
    finally:
        try:
            حلقة.run_until_complete(عميل.disconnect())
        except Exception:
            pass
        try:
            حلقة.close()
        except Exception:
            pass


def منظف_الجلسات():
    while RUNNING:
        time.sleep(فاصل_فحص_الجلسات)
        try:
            ترحيل_ملف_الحسابات()
            data = load_json(ملف_الحسابات, {})
            if not isinstance(data, dict):
                continue
            for uid in list(data.keys()):
                accs = data.get(uid)
                if not isinstance(accs, list) or not accs:
                    continue
                for acc in list(accs):
                    if not isinstance(acc, dict):
                        continue
                    سليم, سبب = _فحص_جلسة_حساب(acc)
                    if سليم:
                        continue
                    جلسة = acc.get("جلسة")
                    if not جلسة:
                        continue
                    حذف_حساب_بالجلسة(جلسة)
                    try:
                        _تنبيه_عملية(
                            int(uid),
                            f"خروج جلسة {هروب(رقم_عرض_هاتف(acc.get('هاتف')))} — {هروب(str(سبب))}",
                            animate=False,
                        )
                    except Exception:
                        pass
        except Exception as e:
            سجل(f"منظف الجلسات: {وصف_خطا(e)}", "WARN")


# ================= BROADCAST =================
def بث_للجميع(text):
    if بث_قيد_التنفيذ["v"]:
        send_message(OWNER_ID, "البث يعمل بالفعل.", None)
        return
    بث_قيد_التنفيذ["v"] = True
    try:
        محادثات = _كل_المحادثات()
        نجح = 0
        فشل = 0
        for chat_id in محادثات:
            if not RUNNING:
                break
            try:
                if send_message(chat_id, text, no_tail=True, animate=False):
                    نجح += 1
                else:
                    فشل += 1
            except Exception:
                فشل += 1
            time.sleep(0.05)
        _تنبيه_عملية(OWNER_ID, f"انتهى البث\nنجح: {نجح}\nفشل: {فشل}", animate=False)
    finally:
        بث_قيد_التنفيذ["v"] = False


# ================= CALLBACK HANDLER =================
def _حذف_رسائل_المعلومات(user_id, chat_id):
    with قفل_حالة:
        st = حالات_المستخدمين.get(user_id)
        معرفات = list(st.get("معلومات_رسائل") or []) if st else []
        if st:
            st["معلومات_رسائل"] = []
    for mid in معرفات:
        delete_message(chat_id, mid)


def معالجة_زر(cb):
    رد_تم = {"v": False}

    def رد(text="", تنبيه=False):
        if رد_تم["v"]:
            return
        رد_تم["v"] = True
        answer_callback_query(cb.get("id"), text, تنبيه)

    try:
        msg = cb.get("message") or {}
        chat = msg.get("chat") or {}
        if chat.get("type") and chat.get("type") != "private":
            رد()
            return
        sender = cb.get("from") or {}
        sender_id = sender.get("id")
        if not sender_id:
            return
        data = cb.get("data") or ""
        message_id = msg.get("message_id")
        chat_id = (msg.get("chat") or {}).get("id") or sender_id

        if data == "noop":
            رد()
            return

        with قفل_مستخدم(sender_id):
            state = get_state(sender_id)

            if data == "check_sub":
                رد("جاري التحقق...")
                اشتراكات.pop(int(sender_id), None)
                نتيجة, _ناقصة = _تحقق_اشتراك(sender_id, فرض=True)
                if نتيجة is True:
                    _تنبيه_عملية(chat_id, "تم التحقق بنجاح", animate=False)
                    show_dashboard(chat_id, message_id, user_id=sender_id)
                else:
                    بوابة_اشتراك(chat_id, sender_id, message_id, رد, إعادة=True)
                return

            if data.startswith("code_"):
                بيانات = state.get("بيانات_مؤقتة")
                if data == "code_cancel":
                    رد("تم الالغاء")
                    with قفل_حالة:
                        state["بيانات_مؤقتة"] = None
                        state["كود_رسالة"] = None
                    show_dashboard(chat_id, message_id, user_id=sender_id, إشعار="تم الغاء الاضافة")
                    return
                if data == "code_resend":
                    if not بيانات:
                        رد("انتهت الجلسة")
                        ضع_الخطوة(sender_id, state, "WAITING_PHONE")
                        _ارسل_حالة(chat_id, "أرسل رقم الهاتف من جديد.", لوحة_رجوع())
                        return
                    رد("جاري الطلب...")
                    نتيجة = _إعادة_ارسال_الكود(بيانات)
                    if نتيجة.get("ok"):
                        نص = "تم طلب كود للمره الثانيه"
                        if state.get("كود_رسالة"):
                            _تعديل_حالة(chat_id, state["كود_رسالة"], نص, لوحة_رمز())
                        else:
                            state["كود_رسالة"] = _ارسل_حالة(chat_id, نص, لوحة_رمز())
                    else:
                        _ارسل_حالة(chat_id, f"{ملصق_تحذير()} تعذر الإرسال: {هروب(str(نتيجة.get('error') or 'انتظر'))}", لوحة_رمز())
                    return

            if data == "acc_add_phone":
                رد()
                حسابات = تحميل_حسابات_المستخدم(sender_id)
                if len(حسابات) >= حد_الحسابات:
                    شاشة_الحسابات(sender_id, chat_id, message_id, رد, إشعار=f"وصلت الحد الأقصى ({حد_الحسابات})")
                    return
                ضع_الخطوة(sender_id, state, "WAITING_PHONE")
                _تعديل_حالة(chat_id, message_id, "أرسل رقم الهاتف مع رمز الدولة.", لوحة_رجوع())
                return

            if data == "acc_add_session":
                رد()
                ضع_الخطوة(sender_id, state, "WAITING_API_ID_SESSION")
                _تعديل_حالة(chat_id, message_id, "أرسل API ID.", لوحة_رجوع())
                return

            if data.startswith("acc_del:"):
                فهرس = رقم_من_بيانات(data)
                حسابات = تحميل_حسابات_المستخدم(sender_id)
                if فهرس is None or فهرس >= len(حسابات):
                    رد("الحساب غير موجود")
                    return
                acc = حسابات[فهرس]
                حسابات.pop(فهرس)
                حفظ_حسابات_المستخدم(sender_id, حسابات)
                with قفل_حالة:
                    state["الحسابات"] = حسابات
                رد("تم الحذف")
                شاشة_الحسابات(sender_id, chat_id, message_id, رد, إشعار=f"تم حذف الحساب {رقم_عرض_هاتف(acc.get('هاتف'))}")
                return

            if data == "acc_check":
                _فحص_الحسابات(sender_id, chat_id, رد)
                return

            if data.startswith("lnk_del:"):
                خام = data.split(":", 1)[1]
                مفتاح, _, معرف = خام.rpartition("|")
                k = رقم_او_نص(مفتاح)
                حُذف = False
                with قفل_حالة:
                    v = state["المجموعات"].get(k)
                    if v and معرف.isdigit() and int(معرف) in v["معرفات"]:
                        v["معرفات"].remove(int(معرف))
                        if not v["معرفات"]:
                            state["المجموعات"].pop(k, None)
                        حُذف = True
                    حفظ_إعدادات(sender_id, state)
                رد("تم الحذف" if حُذف else "غير موجود")
                شاشة_الروابط(
                    sender_id, chat_id, message_id, رد,
                    إشعار="تم حذف الرابط" if حُذف else "الرابط غير موجود",
                )
                return

            if data == "lnk_page":
                رد()
                شاشة_الروابط(sender_id, chat_id, message_id, رد)
                return

            if data.startswith("lnk_page:"):
                صفحة = رقم_من_بيانات(data)
                رد()
                شاشة_الروابط(sender_id, chat_id, message_id, رد, صفحة=صفحة or 0)
                return

            if data.startswith("lnk_tgt_del:"):
                فهرس = رقم_من_بيانات(data)
                d = _هيكل_الاشتراك()
                أهداف = d["targets"]
                if فهرس is None or فهرس >= len(أهداف):
                    رد("غير موجود")
                    return
                هـ = أهداف.pop(فهرس)
                _حفظ_الاشتراك(d)
                رد("تم الحذف")
                شاشة_الروابط(sender_id, chat_id, message_id, رد, إشعار=f"تم حذف {_نوع_هدف_عربي(هـ)}")
                return

            if data == "lnk_clear_all":
                with قفل_حالة:
                    state["المجموعات"] = {}
                    state["صفحة_روابط"] = 0
                    حفظ_إعدادات(sender_id, state)
                رد("تم حذف جميع الروابط")
                show_dashboard(chat_id, message_id, user_id=sender_id, إشعار="تم حذف جميع الروابط")
                return

            if data.startswith("tpl_del:"):
                فهرس = رقم_من_بيانات(data)
                with قفل_حالة:
                    if فهرس is not None and فهرس < len(state["الكلايش"]):
                        state["الكلايش"].pop(فهرس)
                        تحديث_نص_السبب(state)
                        حفظ_إعدادات(sender_id, state)
                رد("تم الحذف")
                شاشة_الكليشه(sender_id, chat_id, message_id, رد, إشعار="تم حذف الكليشه")
                return

            if data == "clear_yes":
                with قفل_حالة:
                    state["المجموعات"] = {}
                    state["مسار_المخالفة"] = []
                    state["الكلايش"] = []
                    state["نص_السبب"] = ""
                    state["عدد_البلاغات"] = 1
                    state["سليب"] = ادنى_سليب
                    حفظ_إعدادات(sender_id, state)
                رد("تم المسح")
                show_dashboard(chat_id, message_id, user_id=sender_id, إشعار="تم حذف المعلومات")
                return

            if data == "menu_back":
                رد()
                with قفل_حالة:
                    في_معلومات = bool(state.get("في_معلومات"))
                    التنقل = list(state.get("مسار_التنقل") or [])
                    if التنقل:
                        state["مسار_التنقل"] = التنقل[:-1]
                        في_الشجرة = True
                    else:
                        في_الشجرة = False
                    if state.get("الخطوة") != "DASHBOARD":
                        state["الخطوة"] = "DASHBOARD"
                    مسار = list(state.get("مسار_التنقل") or [])
                if في_معلومات:
                    with قفل_حالة:
                        state["معلومات_رسائل"] = [
                            mid for mid in (state.get("معلومات_رسائل") or [])
                            if mid != message_id
                        ]
                    _حذف_رسائل_المعلومات(sender_id, chat_id)
                    with قفل_حالة:
                        state["في_معلومات"] = False
                if في_الشجرة:
                    ارسال_قائمة_المخالفة(sender_id, chat_id, مسار, message_id, رد)
                else:
                    show_dashboard(chat_id, message_id, user_id=sender_id)
                return

            if data.startswith("menu:"):
                فهرس = رقم_من_بيانات(data)
                رد()
                with قفل_حالة:
                    مسار = list(state["مسار_التنقل"])
                عقدة = _عقدة_من_مسار(مسار)
                if not isinstance(عقدة, dict):
                    show_dashboard(chat_id, message_id, user_id=sender_id)
                    return
                مفاتيح = list(عقدة.keys())
                if فهرس is None or فهرس >= len(مفاتيح):
                    رد("عنصر غير موجود")
                    return
                اسم = مفاتيح[فهرس]
                ابن = عقدة.get(اسم)
                if isinstance(ابن, dict):
                    with قفل_حالة:
                        state["مسار_التنقل"] = مسار + [اسم]
                        if state.get("الخطوة") != "DASHBOARD":
                            state["الخطوة"] = "DASHBOARD"
                    ارسال_قائمة_المخالفة(sender_id, chat_id, مسار + [اسم], message_id, رد)
                else:
                    with قفل_حالة:
                        state["مسار_المخالفة"] = مسار + [اسم]
                        تحديث_نص_السبب(state)
                        حفظ_إعدادات(sender_id, state)
                    show_dashboard(chat_id, message_id, user_id=sender_id, إشعار=f"تم اختيار: {هروب(اسم)}")
                return

            if data == "dash_stop":
                with قفل_حالة:
                    نشط = bool(state.get("جاري_الإرسال"))
                    state["إيقاف"] = True
                    state["العملية"] = int(state.get("العملية", 0)) + 1
                أوقف_تشغيل(sender_id)
                رد("تم الايقاف")
                if نشط:
                    _تنبيه_عملية(chat_id, "تم ايقاف الابلاغ", animate=False)
                show_dashboard(chat_id, message_id, user_id=sender_id)
                return

            if data == "dash_info":
                رد()
                with قفل_حالة:
                    مجموعات = {k: list(v["معرفات"]) for k, v in state["المجموعات"].items()}
                    مسار = list(state["مسار_المخالفة"])
                    كلايش = list(state["الكلايش"])
                    عدد = state["عدد_البلاغات"]
                    سليب = state["سليب"]
                    state["في_معلومات"] = True
                    state["معلومات_رسائل"] = []

                مجموع = sum(len(v) for v in مجموعات.values())
                م = ملصق()
                نص = f"{م} المعلومات\n====================\n\n"
                نص += f"{م} الحسابات: {len(state['الحسابات'])}\n"
                نص += f"{م} الروابط: {مجموع}\n"
                نص += f"{م} المخالفة: {هروب(' > '.join(مسار)) if مسار else 'غير محددة'}\n"
                نص += f"{م} عدد البلاغات: {عدد}\n"
                نص += f"{م} التأخير: {سليب}\n"
                نص += f"{م} الكليشه: {len(كلايش)}\n"
                if مجموعات:
                    نص += "\nالروابط:\n"
                    for k, معرفات in مجموعات.items():
                        for معرف in معرفات:
                            نص += f"• {رابط_من(k, [معرف])}\n"
                معرفات = _عرض_طويل(chat_id, message_id, قطع(نص, 3900), لوحة_رجوع())
                with قفل_حالة:
                    for mid in معرفات or []:
                        if mid != message_id and mid not in state["معلومات_رسائل"]:
                            state["معلومات_رسائل"].append(mid)
                return

            if not بوابة_اشتراك(chat_id, sender_id, message_id, رد):
                return

            with قفل_حالة:
                state["الخطوة"] = "DASHBOARD"
                state["في_معلومات"] = False

            if data == "dash_home":
                رد()
                show_dashboard(chat_id, message_id, user_id=sender_id)
                return

            if data == "dash_add_links":
                رد()
                with قفل_حالة:
                    state["الخطوة"] = "WAITING_LINKS"
                    state["رابط_رسالة"] = None
                    state["صفحة_روابط"] = 0
                حفظ_إعدادات(sender_id, state)
                نص = (
                    f"{ملصق()} أرسل الروابط الآن\n\n"
                    "كل رابط في سطر  \n"
                    "رابط رسالة قناة أو كروب، أو يوزر قناة \n"
                    "مثال:\n"
                    "https://t.me/channel/123\n\n"
                    "https://t.me/c/1234567890/55"
                )
                mid = edit_message_text(chat_id, message_id, نص, {"inline_keyboard": [[زر_رجوع()]]})
                with قفل_حالة:
                    state["رابط_رسالة"] = mid or message_id
                return

            if data == "dash_links":
                with قفل_حالة:
                    state["صفحة_روابط"] = 0
                شاشة_الروابط(sender_id, chat_id, message_id, رد)
                return

            if data == "dash_clear_all":
                شاشة_تأكيد_المسح(chat_id, message_id, رد)
                return

            if data == "dash_violation":
                with قفل_حالة:
                    state["مسار_التنقل"] = []
                ارسال_قائمة_المخالفة(sender_id, chat_id, [], message_id, رد)
                return

            if data == "dash_template":
                شاشة_الكليشه(sender_id, chat_id, message_id, رد)
                return

            if data == "dash_count":
                رد()
                ضع_الخطوة(sender_id, state, "WAITING_COUNT")
                _تعديل_حالة(
                    chat_id, message_id,
                    f"{ملصق()} ارسل عدد البلاغات (1 - {اقصى_بلاغات_للمستخدم(sender_id)})",
                    لوحة_رجوع(),
                )
                return

            if data == "dash_sleep":
                رد()
                ضع_الخطوة(sender_id, state, "WAITING_SLEEP")
                _تعديل_حالة(
                    chat_id, message_id,
                    f"{ملصق()} ارسل التأخير بالثواني ({int(ادنى_سليب)} - {int(اقصى_سليب)})",
                    لوحة_رجوع(),
                )
                return

            if data == "dash_accounts":
                شاشة_الحسابات(sender_id, chat_id, message_id, رد)
                return

            if data == "dash_join":
                شاشة_انضمام_خاص(sender_id, chat_id, message_id, رد)
                return

            if data == "dash_force":
                if int(sender_id) != OWNER_ID:
                    رد("للمطور فقط", True)
                    return
                شاشة_الاشتراك_الاجباري(chat_id, message_id, رد)
                return

            if data == "fsub_add":
                if int(sender_id) != OWNER_ID:
                    رد("للمطور فقط", True)
                    return
                رد()
                ضع_الخطوة(sender_id, state, "WAITING_FSUB")
                _تعديل_حالة(chat_id, message_id, "أرسل رابط القناة أو الكروب أو معرفها.", لوحة_رجوع())
                return

            if data.startswith("fsub_del:"):
                if int(sender_id) != OWNER_ID:
                    رد("للمطور فقط", True)
                    return
                فهرس = رقم_من_بيانات(data)
                d = _هيكل_الاشتراك()
                if فهرس is None or فهرس >= len(d["subs"]):
                    رد("غير موجود")
                    return
                س = d["subs"].pop(فهرس)
                _حفظ_الاشتراك(d)
                رد("تم الحذف")
                شاشة_الاشتراك_الاجباري(chat_id, message_id, رد, إشعار=f"تم حذف {هروب(str(س.get('title')))}")
                return

            if data == "dash_start":
                with قفل_حالة:
                    if state.get("جاري_الإرسال") and تشغيل_معلّق(sender_id):
                        رد("هناك عملية جارية", True)
                        return
                    حسابات = تحميل_حسابات_المستخدم(sender_id)
                    مجموعات = {k: {"خاص": bool(v["خاص"]), "معرفات": list(v["معرفات"])} for k, v in state["المجموعات"].items()}
                    أهداف = قائمة_الأهداف() if int(sender_id) == OWNER_ID else []
                    عدد = max(1, int(state["عدد_البلاغات"]))
                    سليب = float(state["سليب"])
                    نص_سبب = state["نص_السبب"]
                    مسار = list(state["مسار_المخالفة"])
                    if not حسابات:
                        رد("لا توجد حسابات", True)
                        return
                    if not مجموعات and not أهداف:
                        رد("لا توجد روابط", True)
                        return
                    if not مسار:
                        رد("اختر نوع المخالفة", True)
                        return
                    state["جاري_الإرسال"] = True
                    state["إيقاف"] = False
                    state["_نبض"] = time.time()
                    state["العملية"] = int(state.get("العملية", 0)) + 1
                    معرف_عملية = state["العملية"]
                    state["last_message_id"] = message_id
                    نص_بدء = f"{ملصق_زر()} جاري التحضير..."
                    if message_id:
                        edit_message_text(chat_id, message_id, نص_بدء, _ازرار_تشغيل(True, 0, 0))

                رد("بدأت")
                threading.Thread(
                    target=_تنفيذ_بلاغات,
                    args=(sender_id, chat_id, message_id, عدد, سليب, معرف_عملية, نص_سبب, مجموعات, أهداف),
                    daemon=True,
                ).start()
                return

            رد()
    except Exception as e:
        سجل(f"زر: {وصف_خطا(e)}", "ERROR")
    finally:
        رد()


# ================= MESSAGE HANDLER =================
def معالجة_رسالة(msg):
    try:
        chat = msg.get("chat") or {}
        if chat.get("type") != "private":
            return
        sender = msg.get("from") or {}
        sender_id = sender.get("id")
        if not sender_id:
            return
        chat_id = chat.get("id") or sender_id
        text = msg.get("text") or ""
        msg_id = msg.get("message_id")
        first_name = sender.get("first_name")

        _تسجيل_مستخدم(sender_id, first_name)
        _تسجيل_محادثة(chat_id)

        if text.startswith("/new"):
            if int(sender_id) != OWNER_ID:
                return
            نص_البث = text[4:].strip()
            if not نص_البث:
                send_message(chat_id, "اكتب نص التحديث بعد الأمر /new", None)
                return
            send_message(chat_id, "بدء البث...", None)
            threading.Thread(target=بث_للجميع, args=(نص_البث,), daemon=True).start()
            return

        if text.startswith("/start"):
            if not بوابة_اشتراك(chat_id, sender_id, reply_to_message_id=msg_id, رد=None):
                return
            show_dashboard(chat_id, None, user_id=sender_id, first_name=first_name, reply_to_message_id=msg_id)
            return

        with قفل_مستخدم(sender_id):
            state = get_state(sender_id)
            خطوة = state.get("الخطوة")

            if خطوة in ("WAITING_PHONE", "WAITING_CODE", "WAITING_2FA",
                        "WAITING_API_ID_SESSION", "WAITING_API_HASH_SESSION",
                        "WAITING_SESSION", "WAITING_LINKS", "WAITING_TEMPLATE",
                        "WAITING_COUNT", "WAITING_SLEEP",
                        "WAITING_FSUB", "WAITING_JOIN_LINK"):
                if not بوابة_اشتراك(chat_id, sender_id):
                    return

            if خطوة == "WAITING_PHONE":
                رقم = ارقام_فقط(text)
                if len(رقم) < 7:
                    _ارسل_حالة(chat_id, f"{ملصق_تحذير()} رقم غير صالح.", لوحة_رجوع())
                    return
                هاتف = "+" + رقم
                موجود = _حساب_موجود(sender_id, هاتف=هاتف)
                if موجود:
                    _تنبيه_حساب_موجود(sender_id, chat_id, هاتف, msg_id)
                    return
                حسابات = تحميل_حسابات_المستخدم(sender_id)
                if len(حسابات) >= حد_الحسابات:
                    _ارسل_حالة(chat_id, f"{ملصق_تحذير()} وصلت الحد الأقصى ({حد_الحسابات}).", لوحة_رجوع())
                    return
                mid = _ارسل_حالة(chat_id, "جاري إرسال الكود...", None)
                بيانات = {"هاتف": هاتف, "معرف_api": DEFAULT_API_ID, "مفتاح_api": DEFAULT_API_HASH}
                نتيجة = _طلب_كود(بيانات)
                with قفل_حالة:
                    state["بيانات_مؤقتة"] = بيانات
                    state["كود_رسالة"] = mid
                if نتيجة.get("ok"):
                    نص = f"{ملصق_زر()} أرسل كود الدخول"
                    if نتيجة.get("recaptcha"):
                        نص += "\nمطلوب تحقق reCAPTCHA"
                    _تعديل_حالة(chat_id, mid, نص, لوحة_رمز())
                    ضع_الخطوة(sender_id, state, "WAITING_CODE")
                elif نتيجة.get("flood"):
                    _تعديل_حالة(chat_id, mid, f"{ملصق_تحذير()} انتظر {نتيجة['flood']} ثانية", لوحة_رمز())
                    ضع_الخطوة(sender_id, state, "WAITING_CODE")
                else:
                    _تعديل_حالة(chat_id, mid, f"{ملصق_تحذير()} {هروب(str(نتيجة.get('error') or 'تعذر'))}", لوحة_رجوع())
                    with قفل_حالة:
                        state["بيانات_مؤقتة"] = None
                    ضع_الخطوة(sender_id, state, "DASHBOARD")
                return

            if خطوة == "WAITING_CODE":
                رمز = ارقام_فقط(text)
                if len(رمز) < 4:
                    _ارسل_حالة(chat_id, f"{ملصق_تحذير()} كود غير صالح.", لوحة_رمز())
                    return
                نتيجة = _إكمال_الدخول(sender_id, الرمز=رمز)
                حالة = نتيجة.get("status")
                if حالة == "ok":
                    with قفل_حالة:
                        state["كود_رسالة"] = None
                    _تنبيه_عملية(chat_id, "تم اضافة الحساب", animate=False)
                    شاشة_الحسابات(sender_id, chat_id, None)
                    ضع_الخطوة(sender_id, state, "DASHBOARD")
                    return
                if حالة == "need_2fa":
                    ضع_الخطوة(sender_id, state, "WAITING_2FA")
                    قديم = state.get("كود_رسالة")
                    if قديم:
                        _تعديل_حالة(
                            chat_id, قديم,
                            f"{ملصق_زر()} تم استلام الكود\n\nبانتظار التحقق الثنائي...",
                            None,
                        )
                    نص_2fa = (
                        f"{ملصق()} هذا الحساب محمي بالتحقق بخطوتين (2FA)\n\n"
                        "أرسل كلمة مرور التحقق بخطوتين الآن."
                    )
                    جديد = _ارسل_حالة(chat_id, نص_2fa, لوحة_رجوع())
                    with قفل_حالة:
                        state["كود_رسالة"] = جديد or قديم or msg_id
                    return
                if حالة == "duplicate":
                    _تنبيه_حساب_موجود(sender_id, chat_id, نتيجة.get("phone"), state.get("كود_رسالة"))
                    ضع_الخطوة(sender_id, state, "DASHBOARD")
                    return
                _تعديل_حالة(
                    chat_id, state.get("كود_رسالة") or msg_id,
                    f"{ملصق_تحذير()} {هروب(str(نتيجة.get('error')))}",
                    لوحة_رمز(),
                )
                return

            if خطوة == "WAITING_2FA":
                نتيجة = _إكمال_الدخول(sender_id, كلمة_المرور=text.strip())
                حالة = نتيجة.get("status")
                if حالة == "ok":
                    قديم_2fa = state.get("كود_رسالة")
                    if قديم_2fa:
                        _تعديل_حالة(chat_id, قديم_2fa, f"{ملصق_زر()} تم التحقق — تم اضافة الحساب", None)
                    with قفل_حالة:
                        state["كود_رسالة"] = None
                    _تنبيه_عملية(chat_id, "تم اضافة الحساب", animate=False)
                    شاشة_الحسابات(sender_id, chat_id, None)
                    ضع_الخطوة(sender_id, state, "DASHBOARD")
                    return
                if حالة == "duplicate":
                    _تنبيه_حساب_موجود(sender_id, chat_id, نتيجة.get("phone"), state.get("كود_رسالة"))
                    ضع_الخطوة(sender_id, state, "DASHBOARD")
                    return
                _تعديل_حالة(
                    chat_id, state.get("كود_رسالة") or msg_id,
                    f"{ملصق_تحذير()} {هروب(str(نتيجة.get('error')))}",
                    لوحة_رجوع(),
                )
                return

            if خطوة == "WAITING_API_ID_SESSION":
                if not ارقام_فقط(text):
                    _ارسل_حالة(chat_id, f"{ملصق_تحذير()} API ID أرقام فقط.", لوحة_رجوع())
                    return
                with قفل_حالة:
                    state["بيانات_مؤقتة"] = {"معرف_api": int(ارقام_فقط(text))}
                ضع_الخطوة(sender_id, state, "WAITING_API_HASH_SESSION")
                _ارسل_حالة(chat_id, "أرسل API HASH.", لوحة_رجوع())
                return

            if خطوة == "WAITING_API_HASH_SESSION":
                بيانات = state.get("بيانات_مؤقتة") or {}
                بيانات["مفتاح_api"] = text.strip()
                with قفل_حالة:
                    state["بيانات_مؤقتة"] = بيانات
                ضع_الخطوة(sender_id, state, "WAITING_SESSION")
                _ارسل_حالة(chat_id, "أرسل الجلسة.", لوحة_رجوع())
                return

            if خطوة == "WAITING_SESSION":
                بيانات = state.get("بيانات_مؤقتة") or {}
                جلسة = text.strip()
                try:
                    StringSession(جلسة)
                except Exception:
                    _ارسل_حالة(chat_id, f"{ملصق_تحذير()} جلسة غير صالحة.", لوحة_رجوع())
                    return
                with قفل_حالة:
                    accs = تحميل_حسابات_المستخدم(sender_id)
                    موجود = _حساب_موجود(sender_id, جلسة=جلسة)
                    if موجود:
                        _تنبيه_حساب_موجود(sender_id, chat_id, موجود, msg_id)
                        return
                    if len(accs) >= حد_الحسابات:
                        _ارسل_حالة(chat_id, f"{ملصق_تحذير()} وصلت الحد الأقصى ({حد_الحسابات}).", لوحة_رجوع())
                        return
                    بيانات.setdefault("معرف_api", DEFAULT_API_ID)
                    بيانات.setdefault("مفتاح_api", DEFAULT_API_HASH)
                    بيانات["جلسة"] = تشفير_جلسة(جلسة)
                    بيانات["هاتف"] = رقم_عرض_هاتف("حساب")
                    accs.append(dict(بيانات))
                    حفظ_حسابات_المستخدم(sender_id, accs)
                    state["الحسابات"] = accs
                    state["بيانات_مؤقتة"] = None
                _تنبيه_عملية(chat_id, "تم اضافة الحساب", animate=False)
                شاشة_الحسابات(sender_id, chat_id, None)
                ضع_الخطوة(sender_id, state, "DASHBOARD")
                return

            if خطوة == "WAITING_LINKS":
                أسطر = [س.strip() for س in text.splitlines() if س.strip()]
                أضيف = 0
                مكرر = 0
                أخطاء = []

                محللات = []
                for سطر in أسطر:
                    تحليل = _تحليل_رابط_موحد(سطر)
                    if not تحليل:
                        أخطاء.append(سطر)
                    else:
                        محللات.append((سطر, تحليل))

                محلولة = []
                for سطر, (نوع, قيمة, معرف) in محللات:
                    if نوع == "public":
                        كيان, _تفصيل = _حل_قناة("public", قيمة)
                        محلولة.append((سطر, نوع, قيمة, معرف, كيان))
                    else:
                        محلولة.append((سطر, نوع, قيمة, معرف, None))

                d = _هيكل_الاشتراك()
                تغير_اشتراك = False
                with قفل_حالة:
                    مجموعات = state["المجموعات"]
                    for سطر, نوع, قيمة, معرف, كيان in محلولة:
                        if نوع in ("msg_private", "msg_public"):
                            محادثة = رقم_او_نص(قيمة)
                            v = مجموعات.setdefault(محادثة, {"خاص": نوع == "msg_private", "معرفات": []})
                            if معرف in v["معرفات"]:
                                مكرر += 1
                                continue
                            if sum(len(x["معرفات"]) for x in مجموعات.values()) >= اقصى_أهداف_بلاغ:
                                أخطاء.append(سطر)
                                continue
                            v["معرفات"].append(معرف)
                            أضيف += 1
                        elif نوع == "public":
                            if str((كيان or {}).get("type")) == "private":
                                if len(d["targets"]) >= اقصى_أهداف_بلاغ:
                                    أخطاء.append(سطر)
                                    continue
                                if any(str(x.get("value") or "").lower() == قيمة.lower() for x in d["targets"]):
                                    مكرر += 1
                                    continue
                                d["targets"].append({
                                    "kind": "user",
                                    "value": قيمة,
                                    "title": str((كيان or {}).get("first_name") or قيمة),
                                    "url": f"https://t.me/{قيمة}",
                                })
                                تغير_اشتراك = True
                                أضيف += 1
                            else:
                                if كيان is not None:
                                    مفتاح = رقم_او_نص(كيان.get("id") or قيمة)
                                    خاص = True
                                else:
                                    مفتاح = قيمة
                                    خاص = False
                                v = مجموعات.setdefault(مفتاح, {"خاص": خاص, "معرفات": []})
                                if v["معرفات"]:
                                    مكرر += 1
                                    continue
                                v["معرفات"].append(1)
                                أضيف += 1
                        elif نوع == "id":
                            مفتاح = رقم_او_نص(قيمة)
                            v = مجموعات.setdefault(مفتاح, {"خاص": True, "معرفات": []})
                            if v["معرفات"]:
                                مكرر += 1
                                continue
                            v["معرفات"].append(1)
                            أضيف += 1
                        else:
                            أخطاء.append(سطر)
                    حفظ_إعدادات(sender_id, state)
                if تغير_اشتراك:
                    _حفظ_الاشتراك(d)

                إشعار = f"تمت إضافة {أضيف}"
                if مكرر:
                    إشعار += f"\nمكرر: {مكرر}"
                if أخطاء:
                    إشعار += f"\nأخطاء: {len(أخطاء)}"

                with قفل_حالة:
                    state["الخطوة"] = "DASHBOARD"
                    رابط_رسالة = state.get("رابط_رسالة")
                    if not رابط_رسالة:
                        رابط_رسالة = msg_id
                حفظ_إعدادات(sender_id, state)
                شاشة_الروابط(sender_id, chat_id, رابط_رسالة, None, إشعار=إشعار)
                return

            if خطوة == "WAITING_TEMPLATE":
                نص = text.strip()[:900]
                if not نص:
                    _ارسل_حالة(chat_id, f"{ملصق_تحذير()} نص فارغ.", لوحة_رجوع())
                    return
                with قفل_حالة:
                    if نص not in state["الكلايش"]:
                        state["الكلايش"].append(نص)
                    تحديث_نص_السبب(state)
                    حفظ_إعدادات(sender_id, state)
                شاشة_الكليشه(sender_id, chat_id, msg_id, None, تمت_اضافة=True)
                return

            if خطوة == "WAITING_COUNT":
                رقم = ارقام_فقط(text)
                if not رقم:
                    _ارسل_حالة(chat_id, f"{ملصق_تحذير()} أرقام فقط.", لوحة_رجوع())
                    return
                عدد = max(1, min(int(رقم), اقصى_بلاغات_للمستخدم(sender_id)))
                with قفل_حالة:
                    state["عدد_البلاغات"] = عدد
                    حفظ_إعدادات(sender_id, state)
                show_dashboard(chat_id, None, user_id=sender_id, إشعار=f"تم ضبط العدد: {عدد}")
                return

            if خطوة == "WAITING_SLEEP":
                try:
                    ثواني = float(ارقام_لاتينية(text).replace(",", "."))
                except ValueError:
                    _ارسل_حالة(chat_id, f"{ملصق_تحذير()} رقم غير صالح.", لوحة_رجوع())
                    return
                ثواني = max(ادنى_سليب, min(ثواني, اقصى_سليب))
                with قفل_حالة:
                    state["سليب"] = ثواني
                    حفظ_إعدادات(sender_id, state)
                show_dashboard(chat_id, None, user_id=sender_id, إشعار=f"تم ضبط التأخير: {ثواني}")
                return

            if خطوة == "WAITING_FSUB":
                if int(sender_id) != OWNER_ID:
                    return
                تحليل = _تحليل_رابط_موحد(text.strip())
                if not تحليل:
                    _ارسل_حالة(chat_id, f"{ملصق_تحذير()} رابط غير صالح.", لوحة_رجوع())
                    return
                نوع, قيمة, _معرف = تحليل
                if نوع == "msg_private" or نوع == "msg_public":
                    _ارسل_حالة(chat_id, f"{ملصق_تحذير()} أرسل رابط القناة لا الرسالة.", لوحة_رجوع())
                    return
                if نوع not in ("public", "id", "invite"):
                    _ارسل_حالة(chat_id, f"{ملصق_تحذير()} نوع غير مدعوم.", لوحة_رجوع())
                    return
                كيان, تفصيل = _حل_قناة(نوع, قيمة)
                if كيان is None:
                    _ارسل_حالة(chat_id, f"{ملصق_تحذير()} {هروب(تفصيل)}", لوحة_رجوع())
                    return
                d = _هيكل_الاشتراك()
                رابط = f"https://t.me/{قيمة}" if نوع == "public" else (f"https://t.me/+{قيمة}" if نوع == "invite" else "")
                d["subs"].append({
                    "id": كيان.get("id"),
                    "chat": كيان.get("username") or كيان.get("id") or قيمة,
                    "title": str(كيان.get("title") or قيمة),
                    "url": رابط,
                    "type": str(كيان.get("type") or "channel"),
                })
                _حفظ_الاشتراك(d)
                ضع_الخطوة(sender_id, state, "DASHBOARD")
                شاشة_الاشتراك_الاجباري(chat_id, None, None, إشعار="تمت الإضافة")
                return

            if خطوة == "WAITING_JOIN_LINK":
                تحليل = تحليل_رابط_انضمام(text.strip())
                if not تحليل:
                    _ارسل_حالة(chat_id, f"{ملصق_تحذير()} رابط غير صالح.", لوحة_رجوع())
                    return
                نوع, قيمة = تحليل
                with قفل_حالة:
                    روابط = state.setdefault("روابط_انضمام", [])
                    if len(روابط) >= اقصى_روابط_انضمام:
                        _ارسل_حالة(chat_id, f"{ملصق_تحذير()} وصلت الحد الأقصى.", لوحة_رجوع())
                        return
                    if {"kind": نوع, "value": قيمة} in روابط:
                        _ارسل_حالة(chat_id, f"{ملصق_تحذير()} مكرر.", لوحة_رجوع())
                        return
                    روابط.append({"kind": نوع, "value": قيمة})
                    حسابات = [dict(h) for h in تحميل_حسابات_المستخدم(sender_id)]
                    أهداف = [{"kind": نوع, "value": قيمة}]
                    state["جاري_الانضمام"] = True
                    state["إيقاف"] = False
                    حفظ_إعدادات(sender_id, state)
                _انضمام_الحسابات(sender_id, حسابات, أهداف, msg_id)
                return

            if not بوابة_اشتراك(chat_id, sender_id, reply_to_message_id=msg_id):
                return
            _تنبيه_عملية(
                chat_id,
                "أرسل أمر /start لعرض القائمة الرئيسية.",
                animate=False,
            )
    except Exception as e:
        سجل(f"رسالة: {وصف_خطا(e)}", "ERROR")


def ازرار_القائمة_الحالية(state):
    with قفل_حالة:
        مسار = list(state.get("مسار_التنقل") or [])
    عقدة = _عقدة_من_مسار(مسار)
    if not isinstance(عقدة, dict):
        return None, None
    kb = []
    for i, اسم in enumerate(عقدة.keys()):
        زر = {"text": _تسمية_عقدة(اسم, عقدة[اسم]), "callback_data": f"menu:{i}", "style": "primary"}
        if ICON:
            زر["icon_custom_emoji_id"] = ICON
        kb.append([زر])
    kb.append([زر_رجوع()])
    return {"inline_keyboard": kb}, عقدة


def ارسال_قائمة_المخالفة(user_id, chat_id, مسار, message_id=None, رد=None):
    kb, عقدة = ازرار_القائمة_الحالية(get_state(user_id))
    if kb is None:
        show_dashboard(chat_id, message_id, user_id=user_id)
        return
    نص = f"{ملصق()} نوع المخالفة\n\n"
    if مسار:
        نص += f"{ملصق_زر()} {' > '.join(هروب(str(س)) for س in مسار)}\n\n"
    نص += "اختر من القائمة:"
    if رد:
        رد()
    edit_message_text(chat_id, message_id, نص, kb)


# ================= POLLING =================
def _تشغيل_آمن(دالة, بيانات):
    try:
        دالة(بيانات)
    except Exception as e:
        سجل(f"خطأ في {getattr(دالة, '__name__', 'المعالج')}: {وصف_خطا(e)}", "ERROR")
        traceback.print_exc()


def حلقة_الاستقبال():
    offset = 0
    مرة = 0
    while RUNNING:
        try:
            r = HTTP.get(
                API + "getUpdates",
                params={"offset": offset, "timeout": POLL_TIMEOUT, "allowed_updates": '["message","callback_query"]'},
                timeout=POLL_TIMEOUT + 15,
            ).json()
            if not isinstance(r, dict) or not r.get("ok"):
                time.sleep(2)
                continue
            for upd in r.get("result") or []:
                offset = int(upd["update_id"]) + 1
                try:
                    if "callback_query" in upd:
                        threading.Thread(
                            target=_تشغيل_آمن, args=(معالجة_زر, upd["callback_query"]), daemon=True
                        ).start()
                    elif "message" in upd:
                        threading.Thread(
                            target=_تشغيل_آمن, args=(معالجة_رسالة, upd["message"]), daemon=True
                        ).start()
                except Exception as e:
                    سجل(f"معالجة تحديث: {e}", "WARN")
            مرة += 1
            if مرة % 500 == 0:
                offset = اعادة_مزامنة(offset)
        except Exception:
            time.sleep(2)


def main():
    global RUNNING
    ok, pid = احصل_على_قفل_النسخة()
    if not ok:
        print(f"[!] نسخة أخرى تعمل (pid={pid}). أوقفها أولاً.", flush=True)
        sys.exit(1)

    atexit.register(حرر_قفل_النسخة)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    signal.signal(signal.SIGINT, lambda *_: sys.exit(0))

    تحميل_الملصقات()
    init_image()

    if not فحص_التوكن():
        sys.exit(1)

    فحص_المظهر()
    فحص_قناة_الاشتراك()
    ازل_الويب_هوك()

    threading.Thread(target=منظف_الحالات, daemon=True).start()
    threading.Thread(target=منظف_الجلسات, daemon=True).start()

    threading.Thread(target=حلقة_الاستقبال, daemon=True).start()

    سجل("البوت يعمل.")
    while RUNNING:
        time.sleep(1)


if __name__ == "__main__":
    main()
