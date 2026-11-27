"""Структурований контент інфо-сторінок (shipping / returns / privacy / offer)."""

from __future__ import annotations

from django.utils.translation import get_language


def _lang() -> str:
    return (get_language() or "uk")[:2]


def _pick(uk: str, ru: str, en: str = "") -> str:
    lang = _lang()
    if lang == "en" and en:
        return en
    if lang == "ru" and ru:
        return ru
    return uk


def shipping_sections() -> list[dict[str, str]]:
    return [
        {
            "label": _pick("Нова Пошта", "Новая Почта", 'Nova Poshta'),
            "value": _pick(
                "Відділення або поштомат",
                "Отделение или почтомат",
            'Branch or parcel locker'),
            "text": _pick(
                "Оформлюєте замовлення на сайті, обираєте місто та відділення "
                "або поштомат Нової Пошти. Після комплектації ми створюємо ТТН "
                "і надсилаємо номер для відстеження. Термін доставки зазвичай "
                "1–3 робочі дні залежно від міста (за графіком перевізника).",
                "Оформляете заказ на сайте, выбираете город и отделение "
                "или почтомат Новой Почты. После комплектации мы создаём ТТН "
                "и отправляем номер для отслеживания. Срок доставки обычно "
                "1–3 рабочих дня в зависимости от города (по графику перевозчика).",
            'You place an order on the site and choose a city and a Nova Poshta branch or parcel locker. After packing we create a waybill (TTN) and send you the tracking number. Delivery usually takes 1–3 business days depending on the city (according to the carrier’s schedule).'),
        },
        {
            "label": _pick("Курʼєр", "Курьер", 'Courier'),
            "value": _pick(
                "Адресна доставка Новою Поштою",
                "Адресная доставка Новой Почтой",
            'Nova Poshta address delivery'),
            "text": _pick(
                "Вказуєте місто, вулицю, будинок і квартиру. Курʼєр Нової Пошти "
                "доставляє посилку за адресою. Вартість і строки — за тарифами "
                "перевізника для вашого населеного пункту.",
                "Указываете город, улицу, дом и квартиру. Курьер Новой Почты "
                "доставляет посылку по адресу. Стоимость и сроки — по тарифам "
                "перевозчика для вашего населённого пункта.",
            'You enter the city, street, building and apartment. A Nova Poshta courier delivers the parcel to the address. The cost and timing follow the carrier’s rates for your locality.'),
        },
        {
            "label": _pick("Оплата онлайн", "Оплата онлайн", 'Online payment'),
            "value": "Monobank",
            "text": _pick(
                "Оплата карткою Visa / Mastercard через захищений платіжний "
                "сервіс Monobank. Після підтвердження оплати замовлення переходить "
                "у комплектацію. Чек і статус доступні в кабінеті / листі з "
                "підтвердженням.",
                "Оплата картой Visa / Mastercard через защищённый платёжный "
                "сервис Monobank. После подтверждения оплаты заказ переходит "
                "в комплектацию. Чек и статус доступны в кабинете / письме с "
                "подтверждением.",
            'Pay with a Visa / Mastercard through the secure Monobank payment service. After the payment is confirmed, the order goes to packing. The receipt and status are available in your account or in the confirmation email.'),
        },
        {
            "label": _pick("Оплата при отриманні", "Оплата при получении", 'Pay on delivery'),
            "value": _pick(
                "Накладений платіж / готівка",
                "Наложенный платёж / наличные",
            'Cash on delivery / cash'),
            "text": _pick(
                "Оплачуєте замовлення у відділенні, поштоматі або курʼєру при "
                "отриманні — за правилами Нової Пошти. Комісія перевізника за "
                "накладений платіж може стягуватися окремо (за тарифами НП).",
                "Оплачиваете заказ в отделении, почтомате или курьеру при "
                "получении — по правилам Новой Почты. Комиссия перевозчика за "
                "наложенный платёж может взиматься отдельно (по тарифам НП).",
            'You pay at the branch, parcel locker or to the courier on receipt — according to Nova Poshta rules. The carrier may charge a separate cash-on-delivery fee (at Nova Poshta rates).'),
        },
        {
            "label": _pick("Оплата на картку / рахунок ФОП", "Оплата на карту / счёт ФОП", 'Payment to a card / sole-proprietor account'),
            "value": _pick("IBAN / картка", "IBAN / карта", 'IBAN / card'),
            "text": _pick(
                "Після оформлення замовлення ви отримаєте реквізити для оплати. "
                "Менеджер звʼяжеться для підтвердження. У призначенні платежу "
                "вкажіть номер замовлення.",
                "После оформления заказа вы получите реквизиты для оплаты. "
                "Менеджер свяжется для подтверждения. В назначении платежа "
                "укажите номер заказа.",
            'After you place the order you will receive the payment details. A manager will contact you to confirm. Please put the order number in the payment reference.'),
        },
        {
            "label": _pick("Вартість доставки", "Стоимость доставки", 'Delivery cost'),
            "value": _pick(
                "За тарифами Нової Пошти",
                "По тарифам Новой Почты",
            'At Nova Poshta rates'),
            "text": _pick(
                "Вартість доставки залежить від ваги, габаритів і типу "
                "відправлення (відділення / поштомат / курʼєр). Точну суму "
                "показує калькулятор Нової Пошти під час оформлення або "
                "менеджер після створення ТТН.",
                "Стоимость доставки зависит от веса, габаритов и типа "
                "отправления (отделение / почтомат / курьер). Точную сумму "
                "показывает калькулятор Новой Почты при оформлении или "
                "менеджер после создания ТТН.",
            'Delivery cost depends on the weight, size and shipment type (branch / parcel locker / courier). The exact amount is shown by the Nova Poshta calculator at checkout, or by a manager after the waybill (TTN) is created.'),
        },
        {
            "label": _pick("Отримання", "Получение", 'Collection'),
            "value": _pick(
                "Зберігання на відділенні",
                "Хранение в отделении",
            'Held at the branch'),
            "text": _pick(
                "Посилку потрібно забрати у строк зберігання Нової Пошти. "
                "Якщо не забрати вчасно, відправлення можуть повернути "
                "відправнику — тоді повторну доставку узгоджуємо окремо.",
                "Посылку нужно забрать в срок хранения Новой Почты. "
                "Если не забрать вовремя, отправление могут вернуть "
                "отправителю — тогда повторную доставку согласовываем отдельно.",
            'Please collect the parcel within the Nova Poshta storage period. If it is not collected in time, the shipment may be returned to the sender — a new delivery would then be arranged separately.'),
        },
    ]


def shipping_note() -> dict:
    return {
        "title": _pick("Як це відбувається", "Как это происходит", 'How it works'),
        "steps": [
            {
                "text": _pick(
                    "Оформлюєте замовлення",
                    "Оформляете заказ",
                'You place an order'),
            },
            {
                "text": _pick(
                    "Оплачуєте онлайн, на ФОП або обираєте оплату при отриманні",
                    "Оплачиваете онлайн, на ФОП или выбираете оплату при получении",
                'You pay online, to a sole-proprietor account, or choose to pay on delivery'),
            },
            {
                "text": _pick(
                    "Ми комплектуємо і відправляємо Новою Поштою",
                    "Мы комплектуем и отправляем Новой Почтой",
                'We pack the order and ship it with Nova Poshta'),
            },
            {
                "text": _pick(
                    "Отримуєте ТТН і забираєте посилку",
                    "Получаете ТТН и забираете посылку",
                'You receive the waybill (TTN) and collect the parcel'),
            },
        ],
    }


def returns_sections() -> list[dict[str, str]]:
    return [
        {
            "label": _pick("Належна якість", "Надлежащее качество", 'Proper quality'),
            "value": _pick(
                "Обмін / повернення не передбачені",
                "Обмен / возврат не предусмотрены",
            'No exchange or return'),
            "text": _pick(
                "Парфумерно-косметичні вироби належної якості входять до "
                "Переліку товарів, що не підлягають обміну (поверненню) "
                "(постанова КМУ № 172 від 19.03.1994). Тому косметику "
                "без дефектів, з цілою заводською упаковкою, не повертаємо "
                "і не обмінюємо «тому що передумали» або «не підійшов відтінок».",
                "Парфюмерно-косметические изделия надлежащего качества входят в "
                "Перечень товаров, не подлежащих обмену (возврату) "
                "(постановление КМУ № 172 от 19.03.1994). Поэтому косметику "
                "без дефектов, с целой заводской упаковкой, не возвращаем "
                "и не обмениваем «потому что передумали» или «не подошёл оттенок».",
            'Perfumery and cosmetic products of proper quality are included in the list of goods that cannot be exchanged or returned (Cabinet of Ministers Resolution No. 172 of 19 March 1994). We therefore do not take back or exchange defect-free cosmetics in intact original packaging “because you changed your mind” or “the shade did not suit you”.'),
        },
        {
            "label": _pick("Невідповідна якість", "Ненадлежащее качество", 'Inadequate quality'),
            "value": _pick(
                "Повернення або заміна",
                "Возврат или замена",
            'Return or replacement'),
            "text": _pick(
                "Якщо товар має виробничий брак, пошкоджений до отримання, "
                "протермінований або ви отримали не те, що замовляли — "
                "зверніться до нас. За Законом України «Про захист прав "
                "споживачів» маєте право на заміну, усунення недоліків "
                "або повернення коштів за товар неналежної якості.",
                "Если товар имеет производственный брак, повреждён до получения, "
                "просрочен или вы получили не то, что заказывали — "
                "обратитесь к нам. По Закону Украины «О защите прав "
                "потребителей» имеете право на замену, устранение недостатков "
                "или возврат средств за товар ненадлежащего качества.",
            'If the product has a manufacturing defect, was damaged before you received it, is past its expiry date, or you received the wrong item — please contact us. Under Ukraine’s Law on Consumer Rights Protection you are entitled to a replacement, a repair of the defect, or a refund for goods of inadequate quality.'),
        },
        {
            "label": _pick("Як подати звернення", "Как подать обращение", 'How to file a request'),
            "value": _pick("Кроки", "Шаги", 'Steps'),
            "text": _pick(
                "1) Напишіть у Telegram / email або залиште заявку з номером "
                "замовлення протягом розумного строку після отримання.\n"
                "2) Додайте фото упаковки, етикетки, дефекту та ТТН.\n"
                "3) Менеджер підтверджує підставу і узгоджує заміну або "
                "повернення коштів.\n"
                "4) Товар повертаєте Новою Поштою за інструкцією менеджера "
                "(зазвичай за наш рахунок, якщо вина магазину / перевізника).",
                "1) Напишите в Telegram / email или оставьте заявку с номером "
                "заказа в разумный срок после получения.\n"
                "2) Добавьте фото упаковки, этикетки, дефекта и ТТН.\n"
                "3) Менеджер подтверждает основание и согласовывает замену или "
                "возврат средств.\n"
                "4) Товар возвращаете Новой Почтой по инструкции менеджера "
                "(обычно за наш счёт, если вина магазина / перевозчика).",
            '1) Write on Telegram / email or leave a request with your order number within a reasonable time after receipt.\n2) Attach photos of the packaging, the label, the defect and the waybill (TTN).\n3) A manager confirms the grounds and agrees a replacement or a refund.\n4) You return the item with Nova Poshta following the manager’s instructions (usually at our expense if the store or the carrier is at fault).'),
        },
        {
            "label": _pick("Повернення коштів", "Возврат средств", 'Refunds'),
            "value": _pick(
                "На ту саму оплату",
                "На ту же оплату",
            'Back to the same payment method'),
            "text": _pick(
                "Після отримання та перевірки товару повертаємо кошти тим "
                "самим способом, яким була оплата: на картку через Monobank "
                "або інший погоджений спосіб. Строк зарахування залежить від "
                "банку / платіжної системи (зазвичай до кількох робочих днів).",
                "После получения и проверки товара возвращаем средства тем "
                "же способом, которым была оплата: на карту через Monobank "
                "или другой согласованный способ. Срок зачисления зависит от "
                "банка / платёжной системы (обычно до нескольких рабочих дней).",
            'After we receive and inspect the item, we refund you by the same method used for payment: to the card via Monobank or another agreed method. The credit time depends on the bank / payment system (usually a few business days).'),
        },
        {
            "label": _pick("Пошкодження в дорозі", "Повреждение в пути", 'Damage in transit'),
            "value": _pick(
                "Претензія до перевізника",
                "Претензия к перевозчику",
            'A claim against the carrier'),
            "text": _pick(
                "Оглядайте посилку при отриманні. Якщо упаковка пошкоджена — "
                "складіть акт у відділенні Нової Пошти до підтвердження "
                "отримання і одразу повідомте нас. Без акту претензію щодо "
                "транспорту вирішити складніше.",
                "Осматривайте посылку при получении. Если упаковка повреждена — "
                "составьте акт в отделении Новой Почты до подтверждения "
                "получения и сразу сообщите нам. Без акта претензию по "
                "транспорту решить сложнее.",
            'Inspect the parcel when you collect it. If the packaging is damaged — make a report at the Nova Poshta branch before confirming receipt and tell us straight away. Without a report, a transport claim is harder to resolve.'),
        },
    ]


def returns_note() -> dict[str, str]:
    return {
        "title": _pick("Коротко", "Кратко", 'In brief'),
        "text": _pick(
            "Косметика без дефектів — без повернення за законом. Брак, "
            "помилка комплектації чи пошкодження в дорозі — допоможемо "
            "замінити або повернути кошти після перевірки.",
            "Косметика без дефектов — без возврата по закону. Брак, "
            "ошибка комплектации или повреждение в пути — поможем "
            "заменить или вернуть средства после проверки.",
        'Defect-free cosmetics cannot be returned under the law. If there is a defect, a packing error or damage in transit — we will help replace the item or refund you after a check.'),
    }

