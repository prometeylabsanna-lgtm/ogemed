"""English copy for OGEMED fields and hardcoded CMS strings.

Apply on a database (local or later production):

    python manage.py fill_english_translations
    python manage.py fill_english_translations --dry-run
    python manage.py fill_english_translations --overwrite
"""

from __future__ import annotations

import re

# Exact Ukrainian source string -> English. Used for legal/_pick defaults
# and as a fallback when a field is not keyed by slug.
BY_UK: dict[str, str] = {}

CATEGORIES: dict[str, str] = {
    "kosmetyka": "Cosmetics",
    "uhodova-kosmetyka": "Skincare",
    "pilinhy": "Peels",
    "masky": "Masks",
    "ochyshchennya": "Cleansing",
    "tonizatsiya": "Toning",
    "inektsijni-preparaty": "Injectable products",
    "filery": "Fillers",
    "biorevitalizanty": "Biorevitalizants",
    "mezokoktejli": "Mesotherapy cocktails",
    "kolagenostymulyatory": "Collagen stimulators",
    "lipolityky": "Lipolytics",
}

BRAND_TAGLINES: dict[str, str] = {
    "pharmely": (
        "Pharmaceutical quality and clinically proven efficacy — "
        "formulas trusted by professionals."
    ),
    "sesderma": (
        "Spanish dermocosmetics with nanotechnology — serums and care "
        "for visible skin renewal."
    ),
    "esthemax": (
        "Next-level aesthetic cosmetology — innovative solutions "
        "for visible results."
    ),
}

ATTRIBUTES: dict[str, str] = {
    "obyem": "Volume",
    "kolir": "Color",
    "rozmir": "Size",
    "kraina": "Country of origin",
    "zastosuvannya": "Use",
    "typ-shkiry": "Skin type",
    "aktyvni-ingredienty": "Active ingredients",
}

# (attribute slug, name_uk) -> name_en
ATTRIBUTE_VALUES: dict[tuple[str, str], str] = {
    ("kraina", "Україна"): "Ukraine",
    ("kraina", "Корея"): "Korea",
    ("kraina", "Франція"): "France",
    ("zastosuvannya", "Для домашнього догляду"): "For home care",
    ("zastosuvannya", "Для косметологів"): "For professionals",
    ("typ-shkiry", "Чутлива"): "Sensitive",
    ("typ-shkiry", "Суха"): "Dry",
    ("typ-shkiry", "Нормальна"): "Normal",
    ("typ-shkiry", "Комбінована"): "Combination",
    ("typ-shkiry", "Зріла"): "Mature",
    ("typ-shkiry", "Тьмяна"): "Dull",
    ("aktyvni-ingredienty", "Ніацинамід, пантенол"): "Niacinamide, panthenol",
    ("aktyvni-ingredienty", "Вітамін C, ферулова кислота"): "Vitamin C, ferulic acid",
    ("aktyvni-ingredienty", "Цераміди, сквалан"): "Ceramides, squalane",
    ("aktyvni-ingredienty", "Пептиди, колоїдне золото"): "Peptides, colloidal gold",
    ("aktyvni-ingredienty", "Гіалуронова кислота"): "Hyaluronic acid",
    ("aktyvni-ingredienty", "Олія ши, сквалан"): "Shea oil, squalane",
    ("aktyvni-ingredienty", "Олія жожоба, сквалан"): "Jojoba oil, squalane",
    ("aktyvni-ingredienty", "Ретинол 0,3%, бурштинова кислота"): "Retinol 0.3%, succinic acid",
    ("aktyvni-ingredienty", "Пантенол, гідролат троянди"): "Panthenol, rose hydrosol",
    ("aktyvni-ingredienty", "Гідролізований колаген, пептиди"): "Hydrolyzed collagen, peptides",
}

SITE_BLOCKS: dict[str, str] = {
    "brands_section_title": "Brands",
    "care_cta_label": "To the catalog",
    "care_section_text": "Choose a category or a brand — and build your routine.",
    "care_section_title": "Find your ideal routine",
    "cta_label": "Call me back",
    "footer_about_text": "OGEMED for you — cosmetics made with care for you.",
    "footer_copyright": "© OGEMED for you. All rights reserved.",
    "header_search_placeholder": "Search by name or SKU",
    "hero_fallback_subtitle": "OGEMED for you — care you can trust",
    "hero_fallback_title": "Cosmetics made with care for you",
    "intro_text": "Write or call us — we will reply within business hours.",
    "intro_title": "Contacts",
    "products_hits_title": "Bestsellers",
    "products_new_title": "New arrivals",
}

# Keys whose value is not prose (flags, URLs, image ids) — copy uk to en as-is.
SITE_BLOCK_COPY_AS_IS = {
    "brands_section_visible",
    "care_cta_url",
    "care_section_image",
    "care_section_visible",
    "hero_section_visible",
    "products_hits_visible",
    "products_new_visible",
}

SITE_SETTINGS = {
    "brand_tagline": "Cosmetics made with care for you",
}

# Hero slides keyed by current Ukrainian title.
HERO_SLIDES: dict[str, dict[str, str]] = {
    "Догляд, який відчувається на шкірі": {
        "title": "Care you can feel on your skin",
        "subtitle": (
            "Professional formulas for home — concentrates of active ingredients "
            "in their pure form."
        ),
        "cta_label": "To the catalog",
    },
    "Сезон оновлення шкіри": {
        "title": "Season of skin renewal",
        "subtitle": (
            "Acid peels and serums for gentle renewal without irritation."
        ),
        "cta_label": "View bestsellers",
    },
    "OGEMED for you: краса, якій довіряють": {
        "title": "OGEMED for you: beauty you can trust",
        "subtitle": (
            "Cosmetics developed by aestheticians for salon results at home."
        ),
        "cta_label": "About the brand",
    },
}

CMS_PAGES: dict[str, dict[str, str]] = {
    "dostavka-i-oplata": {
        "title": "Delivery and payment",
        "body": (
            "We ship orders with Nova Poshta across Ukraine — to a branch, "
            "a parcel locker, or by courier. Pay by card via Monobank or "
            "on delivery."
        ),
    },
    "povernennya": {
        "title": "Returns",
        "body": (
            "Cosmetics of proper quality cannot be exchanged or returned "
            "under the law. If an item is defective, damaged in transit, "
            "or sent by mistake — we will help replace it or refund you."
        ),
    },
    "polityka-konfidentsiynosti": {
        "title": "Privacy policy",
        "body": (
            "This page explains what data OGEMED for you collects, why it is "
            "needed, and how you can exercise your rights. The controller’s "
            "legal details will be updated later."
        ),
    },
    "publichna-oferta": {
        "title": "Public offer",
        "body": (
            "A distance sales contract. By placing an order on the site, "
            "you accept the terms of this offer. The seller’s full legal "
            "details will be added once official data is received."
        ),
    },
    "pro-nas": {
        "title": "About us",
        "body": (
            "OGEMED for you is an online cosmetics store that takes care "
            "of your beauty.\n\n"
            "We select quality products and provide convenient delivery "
            "across Ukraine."
        ),
        "title_uk": "Про нас",
        "title_ru": "О нас",
        "body_uk": (
            "OGEMED for you — інтернет-магазин косметики з турботою про вашу красу.\n\n"
            "Ми підбираємо якісні засоби та дбаємо про зручний сервіс доставки в Україні."
        ),
        "body_ru": (
            "OGEMED for you — интернет-магазин косметики с заботой о вашей красоте.\n\n"
            "Мы подбираем качественные средства и заботимся об удобной доставке в Украине."
        ),
        "page_key": "about",
        "sort_order": 10,
    },
    "kontakty": {
        "title": "Contacts",
        "body": (
            "We are always in touch: we will help you choose a routine, "
            "advise on delivery, or answer questions about brands in the catalog.\n\n"
            "Write on Telegram, call us, or leave a callback request — "
            "an OGEMED for you manager will reply during business hours."
        ),
        "title_uk": "Контакти",
        "title_ru": "Контакты",
        "body_uk": (
            "Ми завжди на звʼязку: підберемо догляд, підкажемо щодо доставки "
            "або відповімо на запитання про бренди з каталогу.\n\n"
            "Напишіть у Telegram, зателефонуйте або залиште заявку на зворотний дзвінок — "
            "менеджер OGEMED for you відповість у робочі години."
        ),
        "body_ru": (
            "Мы всегда на связи: подберём уход, подскажем по доставке "
            "или ответим на вопросы о брендах из каталога.\n\n"
            "Напишите в Telegram, позвоните или оставьте заявку на обратный звонок — "
            "менеджер OGEMED for you ответит в рабочие часы."
        ),
        "page_key": "contacts",
        "sort_order": 20,
    },
}

PRODUCTS: dict[str, dict[str, str]] = {
    "107": {
        "name": "Bioactive Peptide Serum",
        "short_description": "Bioactive multi-peptide serum, 30 ml",
        "description": (
            "This bioactive multi-peptide serum is designed for professional care "
            "of mature skin that needs lifting and nourishment. The serum hydrates, "
            "nourishes and comprehensively rejuvenates the skin.\n\n"
            "Line: ReAge Solution.\n"
            "Concerns: loss of firmness and elasticity, wrinkles, dehydration, "
            "signs of ageing.\n"
            "Skin types: oily and combination, normal, dry and dehydrated, "
            "sensitive and allergy-prone."
        ),
        "seo_title": "Bioactive Peptide Serum | OGEMED",
        "seo_description": (
            "Bioactive multi-peptide serum, 30 ml — lifting and nourishment "
            "for mature skin. Pharmely, ReAge Solution."
        ),
    },
}

ABOUT_DEFAULTS: dict[str, str] = {
    "hero_kicker": "OGEMED for you",
    "hero_title": "Beauty made with care for you",
    "hero_text": (
        "We help you choose care you can trust — calmly, honestly, "
        "and with attention to your skin."
    ),
    "history_kicker": "Our story",
    "history_title": "How OGEMED for you began",
    "history_card_1_title": "How OGEMED for you began",
    "history_card_1_body": (
        "OGEMED for you began with a simple wish — to make choosing cosmetics "
        "clear and calm. Instead of a jumble of promises, we wanted a space "
        "where you can choose your routine without pressure.\n\n"
        "At first these were recommendations for friends and family. Later — "
        "a catalogue of brands we trust ourselves, and a service that pays "
        "attention to the details: from the formula to storage conditions."
    ),
    "history_card_2_title": "What we select for the catalogue",
    "history_card_2_body": (
        "We look at more than a beautiful jar. What matters is the formula, "
        "the maker’s reputation, logistics, and how the product works in a "
        "daily routine — without extra noise or pressure.\n\n"
        "Every brand in the catalogue goes through an internal review: are the "
        "descriptions clear, are the expectations honest, and can we explain "
        "to a client why this product in particular."
    ),
    "history_card_3_title": "How we support your order",
    "history_card_3_body": (
        "We are with you at every step: we help you choose, advise on Nova Poshta "
        "or courier delivery, and follow up after the parcel arrives if anything "
        "needs clarifying.\n\n"
        "OGEMED for you is more than a storefront. It is care so that the path "
        "from choosing a product to your shelf in Ukraine stays calm, clear, "
        "and free of unwelcome surprises."
    ),
    "philosophy_kicker": "Care philosophy",
    "philosophy_title": "Less noise — more attention to the skin",
    "philosophy_body": "Three principles that shape our catalogue and service.",
    "philosophy_thesis_1_title": "Care",
    "philosophy_thesis_1_text": "A gentle approach to skin, without extra pressure.",
    "philosophy_thesis_2_title": "Trust",
    "philosophy_thesis_2_text": "Honest formulas and brands we trust ourselves.",
    "philosophy_thesis_3_title": "Balance",
    "philosophy_thesis_3_text": "A measure between efficacy and gentleness — without extremes.",
    "philosophy_thesis_4_title": "Confident choice",
    "philosophy_thesis_4_text": "Calm in the decision, instead of fatigue from endless noise.",
    "cta_title": "Ready to find your routine?",
    "cta_text": (
        "Browse the catalogue or write to us — we will advise on the brand, "
        "skin type, or delivery."
    ),
    "cta_catalog_label": "To the catalog",
    "cta_contacts_label": "Contacts",
}

META_FALLBACKS: dict[str, dict[str, str]] = {
    "shipping": {
        "cta_title": "Need help with an order?",
        "cta_text": (
            "We will clarify Nova Poshta delivery, Monobank payment, or the TTN status."
        ),
    },
    "returns": {
        "cta_title": "Questions about a return?",
        "cta_text": (
            "Send your order number — we will look into a defect, a picking error, "
            "or damage in transit."
        ),
    },
    "privacy": {
        "cta_title": "Questions about your data?",
        "cta_text": (
            "Write to hello@ogemed.ua or leave a request — we will reply during "
            "business hours."
        ),
    },
    "offer": {
        "cta_title": "Need a clarification?",
        "cta_text": (
            "For contract terms, delivery or payment — a manager is available."
        ),
    },
}


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip())


def _register_legal() -> None:
    pairs = {
        "Нова Пошта": "Nova Poshta",
        "Відділення або поштомат": "Branch or parcel locker",
        "Оформлюєте замовлення на сайті, обираєте місто та відділення або поштомат Нової Пошти. Після комплектації ми створюємо ТТН і надсилаємо номер для відстеження. Термін доставки зазвичай 1–3 робочі дні залежно від міста (за графіком перевізника).":
            "You place an order on the site and choose a city and a Nova Poshta branch or parcel locker. After packing we create a waybill (TTN) and send you the tracking number. Delivery usually takes 1–3 business days depending on the city (according to the carrier’s schedule).",
        "Курʼєр": "Courier",
        "Адресна доставка Новою Поштою": "Nova Poshta address delivery",
        "Вказуєте місто, вулицю, будинок і квартиру. Курʼєр Нової Пошти доставляє посилку за адресою. Вартість і строки — за тарифами перевізника для вашого населеного пункту.":
            "You enter the city, street, building and apartment. A Nova Poshta courier delivers the parcel to the address. The cost and timing follow the carrier’s rates for your locality.",
        "Оплата онлайн": "Online payment",
        "Оплата карткою Visa / Mastercard через захищений платіжний сервіс Monobank. Після підтвердження оплати замовлення переходить у комплектацію. Чек і статус доступні в кабінеті / листі з підтвердженням.":
            "Pay with a Visa / Mastercard through the secure Monobank payment service. After the payment is confirmed, the order goes to packing. The receipt and status are available in your account or in the confirmation email.",
        "Оплата при отриманні": "Pay on delivery",
        "Накладений платіж / готівка": "Cash on delivery / cash",
        "Оплачуєте замовлення у відділенні, поштоматі або курʼєру при отриманні — за правилами Нової Пошти. Комісія перевізника за накладений платіж може стягуватися окремо.":
            "You pay at the branch, parcel locker or to the courier on receipt — according to Nova Poshta rules. The carrier may charge a separate cash-on-delivery fee.",
        "Оплата на картку / рахунок ФОП": "Payment to a card / sole-proprietor account",
        "IBAN / картка": "IBAN / card",
        "Після оформлення замовлення ви отримаєте реквізити для оплати. Менеджер звʼяжеться для підтвердження. У призначенні платежу вкажіть номер замовлення.":
            "After you place the order you will receive the payment details. A manager will contact you to confirm. Please put the order number in the payment reference.",
        "Вартість доставки": "Delivery cost",
        "За тарифами Нової Пошти": "At Nova Poshta rates",
        "Вартість доставки залежить від ваги, габаритів і типу відправлення (відділення / поштомат / курʼєр). Точну суму показує калькулятор Нової Пошти під час оформлення.":
            "Delivery cost depends on the weight, size and shipment type (branch / parcel locker / courier). The exact amount is shown by the Nova Poshta calculator when you check out.",
        "Отримання": "Collection",
        "Зберігання на відділенні": "Held at the branch",
        "Посилку потрібно забрати у строк зберігання Нової Пошти. Якщо не забрати вчасно, відправлення можуть повернути відправнику — тоді повторну доставку узгоджуємо окремо.":
            "Please collect the parcel within the Nova Poshta storage period. If it is not collected in time, the shipment may be returned to the sender — a new delivery would then be arranged separately.",
        "Як це відбувається": "How it works",
        "Оформлюєте замовлення": "You place an order",
        "Оплачуєте онлайн, на ФОП або обираєте оплату при отриманні":
            "You pay online, to a sole-proprietor account, or choose to pay on delivery",
        "Ми комплектуємо і відправляємо Новою Поштою":
            "We pack the order and ship it with Nova Poshta",
        "Отримуєте ТТН і забираєте посилку":
            "You receive the waybill (TTN) and collect the parcel",
        "Належна якість": "Proper quality",
        "Обмін / повернення не передбачені": "No exchange or return",
        "Парфумерно-косметичні вироби належної якості входять до Переліку товарів, що не підлягають обміну (поверненню) (постанова КМУ № 172 від 19.03.1994). Тому косметику без дефектів ми не обмінюємо і не приймаємо назад.":
            "Perfumery and cosmetic products of proper quality are included in the list of goods that cannot be exchanged or returned (Cabinet of Ministers Resolution No. 172 of 19 March 1994). We therefore cannot exchange or take back cosmetics that have no defects.",
        "Невідповідна якість": "Inadequate quality",
        "Повернення або заміна": "Return or replacement",
        "Як подати звернення": "How to file a request",
        "Кроки": "Steps",
        "Повернення коштів": "Refunds",
        "На ту саму оплату": "Back to the same payment method",
        "Пошкодження в дорозі": "Damage in transit",
        "Претензія до перевізника": "A claim against the carrier",
        "Коротко": "In brief",
        "Косметика без дефектів — без повернення за законом. Брак, помилка комплектації чи пошкодження в дорозі — допоможемо замінити або повернути кошти після перевірки.":
            "Defect-free cosmetics cannot be returned under the law. If there is a defect, a packing error or damage in transit — we will help replace the item or refund you after a check.",
        "Доставка і оплата": "Delivery and payment",
        "Повернення": "Returns",
        "Політика конфіденційності": "Privacy policy",
        "Публічна оферта": "Public offer",
        "Про нас": "About us",
        "Контакти": "Contacts",
        "Бренди": "Brands",
        "Новинки": "New arrivals",
        "Хіти": "Bestsellers",
        "До каталогу": "To the catalog",
        "Косметика": "Cosmetics",
        "Доглядова косметика": "Skincare",
        "Пілінги": "Peels",
        "Маски": "Masks",
        "Очищення": "Cleansing",
        "Тонізація": "Toning",
        "Ін'єкційні препарати": "Injectable products",
        "Філери": "Fillers",
        "Біоревіталізанти": "Biorevitalizants",
        "Мезококтейлі": "Mesotherapy cocktails",
        "Колагеностимулятори": "Collagen stimulators",
        "Ліполітики": "Lipolytics",
        "Обʼєм": "Volume",
        "Колір": "Color",
        "Розмір": "Size",
        "Країна виробник": "Country of origin",
        "Застосування": "Use",
        "Тип шкіри": "Skin type",
        "Активні інгредієнти": "Active ingredients",
        "Потрібна допомога із замовленням?": "Need help with an order?",
        "Є питання щодо повернення?": "Questions about a return?",
        "Питання щодо даних?": "Questions about your data?",
        "Потрібні уточнення?": "Need a clarification?",
        "Косметика з турботою про вас": "Cosmetics made with care for you",
        "Баланс": "Balance",
    }
    # Longer legal strings added below (may include punctuation differences).
    pairs.update({
        "Парфумерно-косметичні вироби належної якості входять до Переліку товарів, що не підлягають обміну (поверненню) (постанова КМУ № 172 від 19.03.1994). Тому косметику без дефектів ми не обмінюємо і не приймаємо назад.":
            "Perfumery and cosmetic products of proper quality are included in the list of goods that cannot be exchanged or returned (Cabinet of Ministers Resolution No. 172 of 19 March 1994). We therefore cannot exchange or take back cosmetics that have no defects.",
    })
    BY_UK.update({_norm(k): v for k, v in pairs.items()})


def lookup_uk(text: str) -> str | None:
    if not text:
        return None
    direct = BY_UK.get(_norm(text))
    if direct:
        return direct
    return None


def volume_to_en(text: str) -> str | None:
    raw = (text or "").strip()
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*мл", raw, flags=re.I)
    if m:
        return f"{m.group(1).replace(',', '.')} ml"
    return None


def is_latin_or_code(text: str) -> bool:
    s = (text or "").strip()
    if not s:
        return False
    return re.search(r"[А-Яа-яЁёІіЇїЄєҐґ]", s) is None


_register_legal()


_LONG_LEGAL = {
    "Оплачуєте замовлення у відділенні, поштоматі або курʼєру при отриманні — за правилами Нової Пошти. Комісія перевізника за накладений платіж може стягуватися окремо (за тарифами НП).":
        "You pay at the branch, parcel locker or to the courier on receipt — according to Nova Poshta rules. The carrier may charge a separate cash-on-delivery fee (at Nova Poshta rates).",
    "Вартість доставки залежить від ваги, габаритів і типу відправлення (відділення / поштомат / курʼєр). Точну суму показує калькулятор Нової Пошти під час оформлення або менеджер після створення ТТН.":
        "Delivery cost depends on the weight, size and shipment type (branch / parcel locker / courier). The exact amount is shown by the Nova Poshta calculator at checkout, or by a manager after the waybill (TTN) is created.",
    "Парфумерно-косметичні вироби належної якості входять до Переліку товарів, що не підлягають обміну (поверненню) (постанова КМУ № 172 від 19.03.1994). Тому косметику без дефектів, з цілою заводською упаковкою, не повертаємо і не обмінюємо «тому що передумали» або «не підійшов відтінок».":
        "Perfumery and cosmetic products of proper quality are included in the list of goods that cannot be exchanged or returned (Cabinet of Ministers Resolution No. 172 of 19 March 1994). We therefore do not take back or exchange defect-free cosmetics in intact original packaging “because you changed your mind” or “the shade did not suit you”.",
    "Якщо товар має виробничий брак, пошкоджений до отримання, протермінований або ви отримали не те, що замовляли — зверніться до нас. За Законом України «Про захист прав споживачів» маєте право на заміну, усунення недоліків або повернення коштів за товар неналежної якості.":
        "If the product has a manufacturing defect, was damaged before you received it, is past its expiry date, or you received the wrong item — please contact us. Under Ukraine’s Law on Consumer Rights Protection you are entitled to a replacement, a repair of the defect, or a refund for goods of inadequate quality.",
    "1) Напишіть у Telegram / email або залиште заявку з номером замовлення протягом розумного строку після отримання.\n2) Додайте фото упаковки, етикетки, дефекту та ТТН.\n3) Менеджер підтверджує підставу і узгоджує заміну або повернення коштів.\n4) Товар повертаєте Новою Поштою за інструкцією менеджера (зазвичай за наш рахунок, якщо вина магазину / перевізника).":
        "1) Write on Telegram / email or leave a request with your order number within a reasonable time after receipt.\n2) Attach photos of the packaging, the label, the defect and the waybill (TTN).\n3) A manager confirms the grounds and agrees a replacement or a refund.\n4) You return the item with Nova Poshta following the manager’s instructions (usually at our expense if the store or the carrier is at fault).",
    "Після отримання та перевірки товару повертаємо кошти тим самим способом, яким була оплата: на картку через Monobank або інший погоджений спосіб. Строк зарахування залежить від банку / платіжної системи (зазвичай до кількох робочих днів).":
        "After we receive and inspect the item, we refund you by the same method used for payment: to the card via Monobank or another agreed method. The credit time depends on the bank / payment system (usually a few business days).",
    "Оглядайте посилку при отриманні. Якщо упаковка пошкоджена — складіть акт у відділенні Нової Пошти до підтвердження отримання і одразу повідомте нас. Без акту претензію щодо транспорту вирішити складніше.":
        "Inspect the parcel when you collect it. If the packaging is damaged — make a report at the Nova Poshta branch before confirming receipt and tell us straight away. Without a report, a transport claim is harder to resolve.",
    "1. Хто обробляє дані": "1. Who processes the data",
    "Контролер персональних даних — інтернет-магазин OGEMED for you (далі — «Ми»). Контакт для звернень щодо персональних даних: hello@ogemed.ua, телефон +380 44 123 45 67 (демо-реквізити; буде оновлено).":
        "The personal-data controller is the OGEMED for you online store (hereinafter “We”). Contact for personal-data requests: hello@ogemed.ua, phone +380 44 123 45 67 (demo details; to be updated).",
    "2. Які дані ми збираємо": "2. What data we collect",
    "Під час оформлення замовлення, заявки на дзвінок або реєстрації можемо отримувати: ПІБ, номер телефону, email, адресу доставки, місто / відділення Нової Пошти, історію замовлень, технічні дані (IP, cookies, тип пристрою) для роботи сайту та аналітики.":
        "When you place an order, request a call or register, we may receive: your name, phone number, email, delivery address, city / Nova Poshta branch, order history, and technical data (IP, cookies, device type) needed for the site and analytics.",
    "3. Мета і підстави обробки": "3. Purpose and legal grounds",
    "Дані обробляємо, щоб: прийняти й виконати замовлення; звʼязатися щодо доставки / оплати; провести оплату через Monobank; відповісти на звернення; виконувати вимоги законодавства. Підстави — виконання договору (оферти), згода користувача та законні інтереси сервісу в межах Закону України «Про захист персональних даних».":
        "We process data in order to: accept and fulfil an order; contact you about delivery / payment; process a Monobank payment; reply to enquiries; and meet legal requirements. The grounds are performance of a contract (the offer), the user’s consent, and the legitimate interests of the service, within Ukraine’s Law on Personal Data Protection.",
    "4. Передача третім сторонам": "4. Sharing with third parties",
    "Дані можуть передаватися лише для виконання замовлення: Новій Пошті (доставка), Monobank / платіжному провайдеру (оплата), хостинг-/email-провайдерам, державним органам — лише за законною вимогою. Ми не продаємо персональні дані.":
        "Data may be shared only to fulfil an order: with Nova Poshta (delivery), Monobank / a payment provider (payment), hosting / email providers, and public authorities — only when legally required. We do not sell personal data.",
    "5. Cookies": "5. Cookies",
    "Сайт використовує необхідні cookies для сесії кошика, авторизації та безпеки, а також (за наявності) аналітичні cookies для покращення сервісу. Ви можете обмежити cookies у налаштуваннях браузера; частина функцій сайту може стати недоступною.":
        "The site uses necessary cookies for the cart session, sign-in and security, and (where used) analytics cookies to improve the service. You can restrict cookies in your browser settings; some site features may then be unavailable.",
    "6. Ваші права": "6. Your rights",
    "Ви можете звернутися з запитом на доступ, виправлення, видалення або обмеження обробки персональних даних, а також відкликати згоду (якщо обробка ґрунтується на згоді), напишіть на hello@ogemed.ua. Відповідь надаємо у строки, передбачені законодавством.":
        "You may request access to, correction, deletion or restriction of processing of your personal data, and you may withdraw consent (where processing is based on consent) by writing to hello@ogemed.ua. We reply within the time limits set by law.",
    "7. Зберігання": "7. Retention",
    "Дані замовлень зберігаємо стільки, скільки потрібно для виконання договору, бухгалтерського та податкового обліку і вирішення спорів, після чого видаляємо або знеособлюємо у межах закону.":
        "We keep order data for as long as needed to perform the contract, meet accounting and tax obligations, and resolve disputes, after which we delete or anonymise it as required by law.",
    "1. Загальні положення": "1. General provisions",
    "Ця Публічна оферта є пропозицією інтернет-магазину OGEMED for you (далі — Продавець) укласти договір купівлі-продажу товарів дистанційним способом. Акцепт оферти — оформлення замовлення на сайті. Реквізити Продавця (ЄДРПОУ / ФОП, юридична адреса) будуть додані пізніше; наразі контакт: hello@ogemed.ua, +380 44 123 45 67.":
        "This Public Offer is a proposal by the OGEMED for you online store (the Seller) to enter into a distance contract for the sale of goods. Acceptance of the offer is placing an order on the site. The Seller’s details (EDRPOU / sole proprietor, legal address) will be added later; the current contact is hello@ogemed.ua, +380 44 123 45 67.",
    "2. Предмет договору": "2. Subject of the contract",
    "Продавець передає, а Покупець оплачує та приймає товари з каталогу на момент оформлення замовлення. Опис, ціна та наявність зазначені на сторінці товару; у разі помилки в ціні менеджер уточнює умови до відправлення.":
        "The Seller transfers, and the Buyer pays for and accepts, goods from the catalogue as at the time the order is placed. The description, price and availability are stated on the product page; if the price is wrong, a manager will confirm the terms before shipment.",
    "3. Оформлення замовлення": "3. Placing an order",
    "Замовлення оформлюється через кошик сайту: Покупець вказує контактні дані, спосіб доставки (Нова Пошта — відділення / поштомат або курʼєр) та спосіб оплати (Monobank або оплата при отриманні). Договір вважається укладеним з моменту підтвердження замовлення Продавцем (статус у кабінеті / повідомлення / початок комплектації).":
        "Orders are placed through the site cart: the Buyer enters contact details, a delivery method (Nova Poshta — branch / parcel locker or courier) and a payment method (Monobank or pay on delivery). The contract is concluded when the Seller confirms the order (account status / a message / packing begins).",
    "4. Ціна і оплата": "4. Price and payment",
    "Ціна вказана в гривнях і дійсна на момент оформлення. Оплата онлайн — через Monobank. Оплата при отриманні — за правилами Нової Пошти (можлива комісія перевізника). Вартість доставки не входить у ціну товару, якщо інше не зазначено окремо, і сплачується за тарифами НП.":
        "Prices are shown in hryvnia and are valid at the time of checkout. Online payment is via Monobank. Pay-on-delivery follows Nova Poshta rules (the carrier may charge a fee). Delivery is not included in the product price unless stated otherwise, and is paid at Nova Poshta rates.",
    "5. Доставка": "5. Delivery",
    "Доставка здійснюється службою Нова Пошта по Україні. Ризик випадкового пошкодження / втрати переходить до Покупця з моменту передачі посилки перевізнику, окрім випадків, коли претензія оформлена за правилами НП і підтверджена. Строки доставки — орієнтовні та залежать від перевізника.":
        "Delivery is provided by Nova Poshta across Ukraine. The risk of accidental damage or loss passes to the Buyer when the parcel is handed to the carrier, except where a claim is filed under Nova Poshta rules and is confirmed. Delivery times are indicative and depend on the carrier.",
    "6. Повернення і якість": "6. Returns and quality",
    "Умови повернення та обміну викладені на сторінці «Повернення». Парфумерно-косметичні товари належної якості не підлягають обміну / поверненню згідно з переліком КМУ № 172. Товари неналежної якості розглядаються за Законом «Про захист прав споживачів».":
        "Return and exchange terms are set out on the Returns page. Perfumery and cosmetic products of proper quality cannot be exchanged or returned under Cabinet of Ministers list No. 172. Goods of inadequate quality are handled under the Law on Consumer Rights Protection.",
    "7. Відповідальність сторін": "7. Liability of the parties",
    "Продавець не відповідає за затримки через форс-мажор, дії перевізника чи некоректні дані доставки, вказані Покупцем. Покупець відповідає за достовірність контактів і своєчасне отримання посилки. Спори вирішуються шляхом переговорів, а за неможливості — згідно із законодавством України.":
        "The Seller is not liable for delays caused by force majeure, the carrier, or incorrect delivery details provided by the Buyer. The Buyer is responsible for the accuracy of contact details and for collecting the parcel on time. Disputes are resolved by negotiation and, if that is not possible, under the laws of Ukraine.",
    "8. Зміни оферти": "8. Changes to the offer",
    "Продавець може оновлювати текст оферти, публікуючи нову редакцію на цій сторінці. Для замовлень діє редакція, актуальна на момент оформлення. Реквізити Продавця будуть доповнені після отримання офіційних даних.":
        "The Seller may update the offer by publishing a new version on this page. Orders are governed by the version in force when they are placed. The Seller’s legal details will be completed once official data is received.",
}

BY_UK.update({_norm(k): v for k, v in _LONG_LEGAL.items()})
