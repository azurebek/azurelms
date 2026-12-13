"""Plain-language impact and available next steps for the owner status page."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Guidance:
    impact: str
    next_step: str
    route: str = ""
    link_label: str = ""


GUIDANCE = {
    "database": Guidance(
        "Kurslar, hisoblar va natijalarni ochish yoki saqlash ma’lumotlar bazasiga bog‘liq.",
        "Ma’lumotlar bazasiga ulanishni server mas’uli bilan tekshiring.",
    ),
    "cache": Guidance(
        "Saytning ayrim sahifalari umumiy vaqtinchalik xotiradan foydalanadi.",
        "Sahifalar sekinlashsa yoki tez-tez xato chiqsa, vaqtinchalik xotira xizmatini tekshirtiring.",
    ),
    "realtime": Guidance(
        "Suhbat va jonli darsdagi yangiliklar sahifa yangilanmasdan ko‘rinishi shu xizmatga bog‘liq.",
        "Tezkor yangilanishlar kelmasa, avval sahifani yangilang va muammo davom etsa server mas’uliga xabar bering.",
    ),
    "jobs": Guidance(
        "AI javoblari va yuboriladigan bildirishnomalar kabi ishlar fonda bajariladi.",
        "Kutilayotgan ishlar kechiksa, yuborilmagan xabarlar ro‘yxatini ko‘ring.",
        "backoffice_dead_letter", "Yuborilmagan xabarlarni ko‘rish",
    ),
    "telegram_outbox": Guidance(
        "Saytdagi bildirishnomalar Telegramga navbat bilan yetkaziladi.",
        "Yetkazilmagan xabarlar sababini oching. Xatoni tuzatgach, kerakli xabarni qayta yuborishingiz mumkin.",
        "backoffice_dead_letter", "Yetkazilmagan xabarlar",
    ),
    "telegram_dispatcher": Guidance(
        "Botga yuborilgan buyruq va xabarlarni qabul qilish shu xizmatga bog‘liq.",
        "Bot javob bermasa, Telegram orqali xabar qabul qiluvchi xizmatni tekshirtiring.",
    ),
    "media_storage": Guidance(
        "Dars fayllari, o‘quvchi javoblari va to‘lov cheklari shu xizmat orqali saqlanadi va ochiladi.",
        "Fayl ochilmasa yoki yuklanmasa, fayllar saqlanadigan joyni tekshirtiring.",
    ),
    "ai_provider": Guidance(
        "AI yordamchi javob bera olishi va uning so‘rovlar uchun ajratilgan budjeti shu yerda kuzatiladi.",
        "AI javoblari kutdira boshlasa, sarf va qolgan budjetni ko‘ring.",
        "backoffice_ai_cost", "AI sarfini ko‘rish",
    ),
    "rag": Guidance(
        "AI yordamchi javobida kurs va dars materiallariga tayana olishi shu tayyorgarlikka bog‘liq.",
        "Yangi material javoblarda topilmasa, tayyorgarlikni yangilashni server mas’ulidan so‘rang.",
    ),
    "security": Guidance(
        "Kirish va sahifalar orqali yuboriladigan ma’lumotlar himoyasi kuzatiladi.",
        "Ogohlantirish sababini server mas’uli bilan tekshiring.",
    ),
    "workers": Guidance(
        "Navbatdagi vazifalarni bajaruvchi xizmatlardan yaqinda xabar kelganini ko‘rsatadi.",
        "Xizmat ishlayotgani tasdiqlanmasa, to‘xtab qolgan vazifalar borligini tekshirtiring.",
    ),
    "backup": Guidance(
        "Zaxira nusxasi ma’lumotlar yo‘qolsa bazani tiklashga yordam beradi.",
        "Zaxira eskirgan bo‘lsa yangisini olishni va undan tiklashni tekshirtiring.",
    ),
    "media_backup": Guidance(
        "Yuklangan fayllar alohida zaxiralanadi. Ular baza zaxirasidan o‘z-o‘zidan tiklanmaydi.",
        "So‘nggi fayl zaxirasini tekshirtiring. Kerak bo‘lsa yangisini oling.",
    ),
    "auth_throttle": Guidance(
        "Ketma-ket ko‘p marta kirishga urinishlar vaqtincha cheklanishi hisoblarni himoya qiladi.",
        "Kirish cheklovlari va ularning amaldagi qiymatlarini oching.",
        "backoffice_runtime_settings", "Kirish cheklovlari",
    ),
    "public_content": Guidance(
        "Mehmonlar maxfiylik siyosati va foydalanish shartlari kabi e’lon qilingan hujjatlarni ko‘radi.",
        "Reliz sahifasida yetishmayotgan hujjatlarni toping va tegishli tahrir sahifasini oching.",
        "backoffice_release_readiness", "Ochiq sayt tayyorligi",
    ),
    "public_release": Guidance(
        "Ochiq saytni sinovga chiqarish uchun aloqa, to‘lov va boshqa majburiy bandlar tekshiriladi.",
        "Tayyorlik ro‘yxatini ochib, qizil bandlarni tekshiring.",
        "backoffice_release_readiness", "Tayyorlik ro‘yxati",
    ),
    "email": Guidance(
        "Email o‘quvchilarga parolni tiklash havolasini yetkazish uchun ishlatiladi.",
        "Xat bormasa, email yuborish xizmatini tekshirtiring.",
    ),
    "memory": Guidance(
        "AI yordamchi keyingi suhbatda foydalanishi mumkin bo‘lgan oldingi ma’lumotlarning tayyorligi kuzatiladi.",
        "Oldingi ma’lumotlar ishlatilmasa, ularni qidirishga tayyorlash holatini tekshirtiring.",
    ),
    "release": Guidance(
        "Serverda qaysi versiya ishlayotgani va zarur bo‘lsa qaysi versiyaga qaytish mumkinligi kuzatiladi.",
        "Versiya noma’lum bo‘lsa, reliz yozuvini serverdagi versiya bilan solishtiring.",
    ),
}


STATUS_GUIDANCE = {
    "green": "Joriy tekshiruvda muammo topilmadi.",
    "amber": "Xizmat cheklangan yoki uning ishlashi to‘liq tasdiqlanmagan.",
    "red": "Tekshiruv muammo topdi. Bog‘liq vazifalar bajarilmasligi mumkin.",
}
