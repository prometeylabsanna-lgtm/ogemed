"""Політика конфіденційності та публічна оферта — структурований контент."""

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


def privacy_sections() -> list[dict[str, str]]:
    return [
        {
            "title": _pick("1. Хто обробляє дані", "1. Кто обрабатывает данные", '1. Who processes the data'),
            "body": _pick(
                "Контролер персональних даних — інтернет-магазин OGEMED for you "
                "(далі — «Ми»). Контакт для звернень щодо персональних даних: "
                "hello@ogemed.ua, телефон +380 44 123 45 67 "
                "(демо-реквізити; буде оновлено).",
                "Контроллер персональных данных — интернет-магазин OGEMED for you "
                "(далее — «Мы»). Контакт для обращений по персональным данным: "
                "hello@ogemed.ua, телефон +380 44 123 45 67 "
                "(демо-реквизиты; будут обновлены).",
            'The personal-data controller is the OGEMED for you online store (hereinafter “We”). Contact for personal-data requests: hello@ogemed.ua, phone +380 44 123 45 67 (demo details; to be updated).'),
        },
        {
            "title": _pick(
                "2. Які дані ми збираємо",
                "2. Какие данные мы собираем",
            '2. What data we collect'),
            "body": _pick(
                "Під час оформлення замовлення, заявки на дзвінок або "
                "реєстрації можемо отримувати: ПІБ, номер телефону, email, "
                "адресу доставки, місто / відділення Нової Пошти, історію "
                "замовлень, технічні дані (IP, cookies, тип пристрою) для "
                "роботи сайту та аналітики.",
                "При оформлении заказа, заявки на звонок или "
                "регистрации можем получать: ФИО, номер телефона, email, "
                "адрес доставки, город / отделение Новой Почты, историю "
                "заказов, технические данные (IP, cookies, тип устройства) для "
                "работы сайта и аналитики.",
            'When you place an order, request a call or register, we may receive: your name, phone number, email, delivery address, city / Nova Poshta branch, order history, and technical data (IP, cookies, device type) needed for the site and analytics.'),
        },
        {
            "title": _pick(
                "3. Мета і підстави обробки",
                "3. Цель и основания обработки",
            '3. Purpose and legal grounds'),
            "body": _pick(
                "Дані обробляємо, щоб: прийняти й виконати замовлення; "
                "звʼязатися щодо доставки / оплати; провести оплату через "
                "Monobank; відповісти на звернення; виконувати вимоги "
                "законодавства. Підстави — виконання договору (оферти), "
                "згода користувача та законні інтереси сервісу в межах "
                "Закону України «Про захист персональних даних».",
                "Данные обрабатываем, чтобы: принять и выполнить заказ; "
                "связаться по доставке / оплате; провести оплату через "
                "Monobank; ответить на обращения; выполнять требования "
                "законодательства. Основания — исполнение договора (оферты), "
                "согласие пользователя и законные интересы сервиса в пределах "
                "Закона Украины «О защите персональных данных».",
            'We process data in order to: accept and fulfil an order; contact you about delivery / payment; process a Monobank payment; reply to enquiries; and meet legal requirements. The grounds are performance of a contract (the offer), the user’s consent, and the legitimate interests of the service, within Ukraine’s Law on Personal Data Protection.'),
        },
        {
            "title": _pick(
                "4. Передача третім сторонам",
                "4. Передача третьим сторонам",
            '4. Sharing with third parties'),
            "body": _pick(
                "Дані можуть передаватися лише для виконання замовлення: "
                "Новій Пошті (доставка), Monobank / платіжному провайдеру "
                "(оплата), хостинг-/email-провайдерам, державним органам — "
                "лише за законною вимогою. Ми не продаємо персональні дані.",
                "Данные могут передаваться только для выполнения заказа: "
                "Новой Почте (доставка), Monobank / платёжному провайдеру "
                "(оплата), хостинг-/email-провайдерам, государственным органам — "
                "только по законному требованию. Мы не продаём персональные данные.",
            'Data may be shared only to fulfil an order: with Nova Poshta (delivery), Monobank / a payment provider (payment), hosting / email providers, and public authorities — only when legally required. We do not sell personal data.'),
        },
        {
            "title": _pick("5. Cookies", "5. Cookies", '5. Cookies'),
            "body": _pick(
                "Сайт використовує необхідні cookies для сесії кошика, "
                "авторизації та безпеки, а також (за наявності) аналітичні "
                "cookies для покращення сервісу. Ви можете обмежити cookies "
                "у налаштуваннях браузера; частина функцій сайту може "
                "стати недоступною.",
                "Сайт использует необходимые cookies для сессии корзины, "
                "авторизации и безопасности, а также (при наличии) аналитические "
                "cookies для улучшения сервиса. Вы можете ограничить cookies "
                "в настройках браузера; часть функций сайта может "
                "стать недоступной.",
            'The site uses necessary cookies for the cart session, sign-in and security, and (where used) analytics cookies to improve the service. You can restrict cookies in your browser settings; some site features may then be unavailable.'),
        },
        {
            "title": _pick("6. Ваші права", "6. Ваши права", '6. Your rights'),
            "body": _pick(
                "Ви можете звернутися з запитом на доступ, виправлення, "
                "видалення або обмеження обробки персональних даних, а також "
                "відкликати згоду (якщо обробка ґрунтується на згоді), "
                "напишіть на hello@ogemed.ua. Відповідь надаємо у строки, "
                "передбачені законодавством.",
                "Вы можете обратиться с запросом на доступ, исправление, "
                "удаление или ограничение обработки персональных данных, а также "
                "отозвать согласие (если обработка основана на согласии), "
                "напишите на hello@ogemed.ua. Ответ предоставляем в сроки, "
                "предусмотренные законодательством.",
            'You may request access to, correction, deletion or restriction of processing of your personal data, and you may withdraw consent (where processing is based on consent) by writing to hello@ogemed.ua. We reply within the time limits set by law.'),
        },
        {
            "title": _pick("7. Зберігання", "7. Хранение", '7. Retention'),
            "body": _pick(
                "Дані замовлень зберігаємо стільки, скільки потрібно для "
                "виконання договору, бухгалтерського та податкового обліку "
                "і вирішення спорів, після чого видаляємо або знеособлюємо "
                "у межах закону.",
                "Данные заказов храним столько, сколько нужно для "
                "исполнения договора, бухгалтерского и налогового учёта "
                "и разрешения споров, после чего удаляем или обезличиваем "
                "в пределах закона.",
            'We keep order data for as long as needed to perform the contract, meet accounting and tax obligations, and resolve disputes, after which we delete or anonymise it as required by law.'),
        },
    ]


def offer_sections() -> list[dict[str, str]]:
    return [
        {
            "title": _pick("1. Загальні положення", "1. Общие положения", '1. General provisions'),
            "body": _pick(
                "Ця Публічна оферта є пропозицією інтернет-магазину "
                "OGEMED for you (далі — Продавець) укласти договір купівлі-продажу "
                "товарів дистанційним способом. Акцепт оферти — оформлення "
                "замовлення на сайті. Реквізити Продавця (ЄДРПОУ / ФОП, "
                "юридична адреса) будуть додані пізніше; наразі контакт: "
                "hello@ogemed.ua, +380 44 123 45 67.",
                "Настоящая Публичная оферта является предложением интернет-магазина "
                "OGEMED for you (далее — Продавец) заключить договор купли-продажи "
                "товаров дистанционным способом. Акцепт оферты — оформление "
                "заказа на сайте. Реквизиты Продавца (ЕГРПОУ / ФЛП, "
                "юридический адрес) будут добавлены позже; сейчас контакт: "
                "hello@ogemed.ua, +380 44 123 45 67.",
            'This Public Offer is a proposal by the OGEMED for you online store (the Seller) to enter into a distance contract for the sale of goods. Acceptance of the offer is placing an order on the site. The Seller’s details (EDRPOU / sole proprietor, legal address) will be added later; the current contact is hello@ogemed.ua, +380 44 123 45 67.'),
        },
        {
            "title": _pick("2. Предмет договору", "2. Предмет договора", '2. Subject of the contract'),
            "body": _pick(
                "Продавець передає, а Покупець оплачує та приймає товари "
                "з каталогу на момент оформлення замовлення. Опис, ціна "
                "та наявність зазначені на сторінці товару; у разі помилки "
                "в ціні менеджер уточнює умови до відправлення.",
                "Продавец передаёт, а Покупатель оплачивает и принимает товары "
                "из каталога на момент оформления заказа. Описание, цена "
                "и наличие указаны на странице товара; в случае ошибки "
                "в цене менеджер уточняет условия до отправки.",
            'The Seller transfers, and the Buyer pays for and accepts, goods from the catalogue as at the time the order is placed. The description, price and availability are stated on the product page; if the price is wrong, a manager will confirm the terms before shipment.'),
        },
        {
            "title": _pick(
                "3. Оформлення замовлення",
                "3. Оформление заказа",
            '3. Placing an order'),
            "body": _pick(
                "Замовлення оформлюється через кошик сайту: Покупець "
                "вказує контактні дані, спосіб доставки (Нова Пошта — "
                "відділення / поштомат або курʼєр) та спосіб оплати "
                "(Monobank або оплата при отриманні). Договір вважається "
                "укладеним з моменту підтвердження замовлення Продавцем "
                "(статус у кабінеті / повідомлення / початок комплектації).",
                "Заказ оформляется через корзину сайта: Покупатель "
                "указывает контактные данные, способ доставки (Новая Почта — "
                "отделение / почтомат или курьер) и способ оплаты "
                "(Monobank или оплата при получении). Договор считается "
                "заключённым с момента подтверждения заказа Продавцом "
                "(статус в кабинете / сообщение / начало комплектации).",
            'Orders are placed through the site cart: the Buyer enters contact details, a delivery method (Nova Poshta — branch / parcel locker or courier) and a payment method (Monobank or pay on delivery). The contract is concluded when the Seller confirms the order (account status / a message / packing begins).'),
        },
        {
            "title": _pick("4. Ціна і оплата", "4. Цена и оплата", '4. Price and payment'),
            "body": _pick(
                "Ціна вказана в гривнях і дійсна на момент оформлення. "
                "Оплата онлайн — через Monobank. Оплата при отриманні — "
                "за правилами Нової Пошти (можлива комісія перевізника). "
                "Вартість доставки не входить у ціну товару, якщо інше "
                "не зазначено окремо, і сплачується за тарифами НП.",
                "Цена указана в гривнах и действительна на момент оформления. "
                "Оплата онлайн — через Monobank. Оплата при получении — "
                "по правилам Новой Почты (возможна комиссия перевозчика). "
                "Стоимость доставки не входит в цену товара, если иное "
                "не указано отдельно, и оплачивается по тарифам НП.",
            'Prices are shown in hryvnia and are valid at the time of checkout. Online payment is via Monobank. Pay-on-delivery follows Nova Poshta rules (the carrier may charge a fee). Delivery is not included in the product price unless stated otherwise, and is paid at Nova Poshta rates.'),
        },
        {
            "title": _pick("5. Доставка", "5. Доставка", '5. Delivery'),
            "body": _pick(
                "Доставка здійснюється службою Нова Пошта по Україні. "
                "Ризик випадкового пошкодження / втрати переходить до "
                "Покупця з моменту передачі посилки перевізнику, окрім "
                "випадків, коли претензія оформлена за правилами НП "
                "і підтверджена. Строки доставки — орієнтовні та залежать "
                "від перевізника.",
                "Доставка осуществляется службой Новая Почта по Украине. "
                "Риск случайного повреждения / утраты переходит к "
                "Покупателю с момента передачи посылки перевозчику, кроме "
                "случаев, когда претензия оформлена по правилам НП "
                "и подтверждена. Сроки доставки — ориентировочные и зависят "
                "от перевозчика.",
            'Delivery is provided by Nova Poshta across Ukraine. The risk of accidental damage or loss passes to the Buyer when the parcel is handed to the carrier, except where a claim is filed under Nova Poshta rules and is confirmed. Delivery times are indicative and depend on the carrier.'),
        },
        {
            "title": _pick(
                "6. Повернення і якість",
                "6. Возврат и качество",
            '6. Returns and quality'),
            "body": _pick(
                "Умови повернення та обміну викладені на сторінці "
                "«Повернення». Парфумерно-косметичні товари належної "
                "якості не підлягають обміну / поверненню згідно з "
                "переліком КМУ № 172. Товари неналежної якості "
                "розглядаються за Законом «Про захист прав споживачів».",
                "Условия возврата и обмена изложены на странице "
                "«Возврат». Парфюмерно-косметические товары надлежащего "
                "качества не подлежат обмену / возврату согласно "
                "перечню КМУ № 172. Товары ненадлежащего качества "
                "рассматриваются по Закону «О защите прав потребителей».",
            'Return and exchange terms are set out on the Returns page. Perfumery and cosmetic products of proper quality cannot be exchanged or returned under Cabinet of Ministers list No. 172. Goods of inadequate quality are handled under the Law on Consumer Rights Protection.'),
        },
        {
            "title": _pick(
                "7. Відповідальність сторін",
                "7. Ответственность сторон",
            '7. Liability of the parties'),
            "body": _pick(
                "Продавець не відповідає за затримки через форс-мажор, "
                "дії перевізника чи некоректні дані доставки, вказані "
                "Покупцем. Покупець відповідає за достовірність контактів "
                "і своєчасне отримання посилки. Спори вирішуються шляхом "
                "переговорів, а за неможливості — згідно із законодавством України.",
                "Продавец не отвечает за задержки из-за форс-мажора, "
                "действий перевозчика или некорректных данных доставки, указанных "
                "Покупателем. Покупатель отвечает за достоверность контактов "
                "и своевременное получение посылки. Споры решаются путём "
                "переговоров, а при невозможности — согласно законодательству Украины.",
            'The Seller is not liable for delays caused by force majeure, the carrier, or incorrect delivery details provided by the Buyer. The Buyer is responsible for the accuracy of contact details and for collecting the parcel on time. Disputes are resolved by negotiation and, if that is not possible, under the laws of Ukraine.'),
        },
        {
            "title": _pick(
                "8. Зміни оферти",
                "8. Изменения оферты",
            '8. Changes to the offer'),
            "body": _pick(
                "Продавець може оновлювати текст оферти, публікуючи нову "
                "редакцію на цій сторінці. Для замовлень діє редакція, "
                "актуальна на момент оформлення. Реквізити Продавця будуть "
                "доповнені після отримання офіційних даних.",
                "Продавец может обновлять текст оферты, публикуя новую "
                "редакцию на этой странице. Для заказов действует редакция, "
                "актуальная на момент оформления. Реквизиты Продавца будут "
                "дополнены после получения официальных данных.",
            'The Seller may update the offer by publishing a new version on this page. Orders are governed by the version in force when they are placed. The Seller’s legal details will be completed once official data is received.'),
        },
    ]
