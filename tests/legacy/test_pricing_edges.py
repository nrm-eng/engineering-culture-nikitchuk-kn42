"""Межові випадки calculate_order_total. Очікувані суми пораховані вручну."""

from legacy.pricing import calculate_order_total


def item(price, quantity):
    return {"price": price, "quantity": quantity}


def total(items, customer="guest", promo=None, region="local"):
    return calculate_order_total(items, customer, promo, region)


def test_empty_order_costs_nothing():
    assert total([]) == 0


def test_item_with_zero_quantity_is_skipped():
    assert total([item(100, 0), item(50, 1)]) == 50


def test_item_with_negative_price_is_skipped():
    assert total([item(-20, 1), item(50, 1)]) == 50


def test_single_cheap_item_costs_its_price():
    assert total([item(1, 1)]) == 2


def test_nine_items_do_not_get_the_bulk_discount():
    assert total([item(10, 9)]) == 90


def test_ten_items_get_five_percent_off():
    assert total([item(10, 10)]) == 95


def test_regular_customer_at_exactly_500_pays_full_price():
    assert total([item(500, 1)], customer="regular") == 500


def test_regular_customer_just_above_500_gets_five_percent_off():
    assert total([item(501, 1)], customer="regular") == 475.95


def test_regular_customer_at_exactly_1000_gets_only_five_percent_off():
    assert total([item(1000, 1)], customer="regular") == 950


def test_regular_customer_just_above_1000_gets_ten_percent_off():
    assert total([item(1001, 1)], customer="regular") == 900.9


def test_vip_customer_at_exactly_500_pays_full_price():
    assert total([item(500, 1)], customer="vip") == 500


def test_vip_customer_just_above_500_gets_ten_percent_off():
    assert total([item(501, 1)], customer="vip") == 450.9


def test_vip_customer_at_exactly_1000_gets_only_ten_percent_off():
    assert total([item(1000, 1)], customer="vip") == 900


def test_vip_customer_just_above_1000_gets_fifteen_percent_off():
    assert total([item(1001, 1)], customer="vip") == 850.85


def test_staff_customer_at_exactly_500_pays_full_price():
    assert total([item(500, 1)], customer="staff") == 500


def test_staff_customer_just_above_500_gets_fifteen_percent_off():
    assert total([item(501, 1)], customer="staff") == 425.85


def test_staff_customer_at_exactly_1000_gets_only_fifteen_percent_off():
    assert total([item(1000, 1)], customer="staff") == 850


def test_staff_customer_just_above_1000_gets_twenty_percent_off():
    assert total([item(1001, 1)], customer="staff") == 800.8


def test_unknown_customer_type_gets_no_discount():
    assert total([item(2000, 1)], customer="guest") == 2000


def test_welcome_code_gives_five_percent_off():
    assert total([item(100, 1)], promo="WELCOME") == 95


def test_spring_code_takes_50_off_just_above_300():
    assert total([item(301, 1)], promo="SPRING") == 251


def test_spring_code_does_nothing_at_exactly_300():
    assert total([item(300, 1)], promo="SPRING") == 300


def test_unknown_promo_code_changes_nothing():
    assert total([item(100, 1)], promo="SUMMER") == 100


def test_promo_code_applies_after_customer_discount():
    assert total([item(2000, 1)], customer="vip", promo="WELCOME") == 1615


def test_national_delivery_costs_60_at_exactly_800():
    assert total([item(800, 1)], region="national") == 860


def test_national_delivery_is_free_above_800():
    assert total([item(801, 1)], region="national") == 801


def test_international_delivery_costs_150_at_exactly_800():
    assert total([item(800, 1)], region="international") == 950


def test_international_delivery_costs_100_above_800():
    assert total([item(801, 1)], region="international") == 901


def test_sum_is_rounded_to_cents():
    assert total([item(0.234, 1)]) == 0.23


def test_delivery_is_counted_from_discounted_sum():
    assert total([item(830, 1)], customer="regular", region="national") == 848.5
