"""Розрахунок вартості замовлення.

calculate_order_total рахує суму в чотири кроки:

1. items_subtotal: сума рядків. Рядок рахується, лише коли кількість і ціна
   більші за нуль, рядок з кількістю від BULK_QUANTITY дешевший на BULK_DISCOUNT.
2. apply_customer_discount: знижка за типом клієнта з CUSTOMER_DISCOUNTS.
3. apply_promo_code: промокод WELCOME або SPRING.
4. delivery_cost: доставка залежить від регіону і суми.

Від'ємна сума стає нулем, результат округлюється до двох знаків.
Поведінку фіксують тести в `tests/legacy/`.
"""

BULK_QUANTITY = 10
BULK_DISCOUNT = 0.05

LARGE_ORDER = 1000
MEDIUM_ORDER = 500

# Знижка за типом клієнта: (для суми понад LARGE_ORDER, для суми понад MEDIUM_ORDER).
CUSTOMER_DISCOUNTS = {
    "regular": (0.1, 0.05),
    "vip": (0.15, 0.1),
    "staff": (0.2, 0.15),
}

WELCOME_DISCOUNT = 0.05
SPRING_MIN_TOTAL = 300
SPRING_AMOUNT_OFF = 50

# Понад цю суму національна доставка безкоштовна, міжнародна дешевша.
DELIVERY_DISCOUNT_FROM = 800
NATIONAL_DELIVERY = 60
INTERNATIONAL_DELIVERY = 150
INTERNATIONAL_DELIVERY_REDUCED = 100


def calculate_order_total(items, customer_type, promo_code, region):
    total = items_subtotal(items)
    total = apply_customer_discount(total, customer_type)
    total = apply_promo_code(total, promo_code)
    total = total + delivery_cost(total, region)
    if total < 0:
        total = 0
    return round(total, 2)


def items_subtotal(items):
    total = 0
    for item in items:
        # Не спрощувати до <= 0: для NaN порівняння <= 0 дає False, і рядок з NaN
        # потрапив би в суму. Старий код рахував рядок, лише коли обидва значення
        # більші за нуль, і not (... > 0) робить так само.
        if not (item["quantity"] > 0 and item["price"] > 0):
            continue
        line = item["price"] * item["quantity"]
        if item["quantity"] >= BULK_QUANTITY:
            line = line - line * BULK_DISCOUNT
        total = total + line
    return total


def apply_customer_discount(total, customer_type):
    rates = discount_rates(customer_type)
    if rates is None:
        return total
    large_rate, medium_rate = rates
    if total > LARGE_ORDER:
        return total - total * large_rate
    if total > MEDIUM_ORDER:
        return total - total * medium_rate
    return total


def discount_rates(customer_type):
    # Не замінювати на CUSTOMER_DISCOUNTS.get(customer_type): для нехешованого
    # customer_type, наприклад списку, .get дає TypeError. Старий код через ==
    # повертав суму без знижки. Рефакторинг поведінку не міняє.
    for name, rates in CUSTOMER_DISCOUNTS.items():
        if customer_type == name:
            return rates
    return None


def apply_promo_code(total, promo_code):
    if promo_code == "WELCOME":
        return total - total * WELCOME_DISCOUNT
    if promo_code == "SPRING" and total > SPRING_MIN_TOTAL:
        return total - SPRING_AMOUNT_OFF
    return total


def delivery_cost(total, region):
    if region == "local":
        return 0
    if region == "national":
        return 0 if total > DELIVERY_DISCOUNT_FROM else NATIONAL_DELIVERY
    # Сюди доходить будь-який інший регіон, зокрема None і помилка в написанні:
    # як і в старому else, він платить за міжнародну доставку.
    if total > DELIVERY_DISCOUNT_FROM:
        return INTERNATIONAL_DELIVERY_REDUCED
    return INTERNATIONAL_DELIVERY
