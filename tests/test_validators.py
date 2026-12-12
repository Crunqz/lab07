"""Unit-тести чистих валідаторів і парсерів полів API."""
import math

import pytest

from routes.api_common import (
    is_int,
    is_number,
    is_valid_email,
    parse_optional_nonnegative_float,
    parse_optional_positive_int,
    parse_pagination_values,
    validate_feedback_payload,
    validate_order_payload,
    validate_product_payload,
)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (0, True),
        (-1, True),
        (10**100, True),
        (1.0, False),
        (True, False),
        (None, False),
        ("12", False),
    ],
)
def test_is_int(value, expected):
    # Arrange
    candidate = value

    # Act
    result = is_int(candidate)

    # Assert
    assert result is expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (0, True),
        (-2.5, True),
        (1e308, True),
        pytest.param(10**10000, False, id="huge-integer"),
        (True, False),
        ("2.5", False),
        (math.inf, False),
        (-math.inf, False),
        (math.nan, False),
    ],
)
def test_is_number(value, expected):
    # Arrange
    candidate = value

    # Act
    result = is_number(candidate)

    # Assert
    assert result is expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("student@example.com", True),
        (" student@example.com ", True),
        ("", False),
        (None, False),
        ("missing-at.example.com", False),
        ("student@localhost", False),
        ("student @example.com", False),
        ("a" * 250 + "@example.com", False),
    ],
)
def test_is_valid_email(value, expected):
    # Arrange
    candidate = value

    # Act
    result = is_valid_email(candidate)

    # Assert
    assert result is expected


@pytest.mark.parametrize(
    ("raw_value", "expected_value", "has_error"),
    [
        (None, None, False),
        ("", None, False),
        ("0", 0.0, False),
        ("12.5", 12.5, False),
        ("-0.1", None, True),
        ("nan", None, True),
        ("inf", None, True),
        ("not-a-number", None, True),
        pytest.param(10**10000, None, True, id="huge-integer"),
    ],
)
def test_parse_optional_nonnegative_float(raw_value, expected_value, has_error):
    # Arrange
    raw = raw_value

    # Act
    value, error = parse_optional_nonnegative_float(raw)

    # Assert
    assert value == expected_value
    assert (error is not None) is has_error


@pytest.mark.parametrize(
    ("raw_value", "expected_value", "has_error"),
    [
        (None, None, False),
        ("", None, False),
        ("1", 1, False),
        ("25", 25, False),
        (10**100, 10**100, False),
        ("0", None, True),
        ("-1", None, True),
        ("1.5", None, True),
        ("None", None, True),
        (math.inf, None, True),
    ],
)
def test_parse_optional_positive_int(raw_value, expected_value, has_error):
    # Arrange
    raw = raw_value

    # Act
    value, error = parse_optional_positive_int(raw)

    # Assert
    assert value == expected_value
    assert (error is not None) is has_error


@pytest.mark.parametrize(
    ("raw_page", "raw_per_page", "expected"),
    [
        ("1", "20", (1, 20, {})),
        ("3", "1", (3, 1, {})),
        ("0", "20", (None, None, {"page": "Параметр page має бути додатним цілим числом."})),
        ("-1", "20", (None, None, {"page": "Параметр page має бути додатним цілим числом."})),
        ("abc", "20", (None, None, {"page": "Параметр page має бути додатним цілим числом."})),
        ("1", "0", (None, None, {"per_page": "Параметр per_page має бути цілим числом від 1 до 100."})),
        ("1", "101", (None, None, {"per_page": "Параметр per_page має бути цілим числом від 1 до 100."})),
        ("1.5", "20", (None, None, {"page": "Параметр page має бути додатним цілим числом."})),
    ],
)
def test_parse_pagination_values(raw_page, raw_per_page, expected):
    # Arrange
    page_input = raw_page
    per_page_input = raw_per_page

    # Act
    result = parse_pagination_values(page_input, per_page_input)

    # Assert
    assert result == expected


@pytest.mark.parametrize(
    ("quantity", "expected_valid"),
    [
        (1, True),
        (0, False),
        (-1, False),
        (True, False),
        (1.5, False),
        (None, False),
    ],
)
def test_validate_order_payload_quantity_boundaries(quantity, expected_valid):
    # Arrange
    payload = {
        "product_id": 1,
        "quantity": quantity,
        "customer_name": "  Олена  ",
        "customer_email": "olena@example.com",
    }

    # Act
    parsed, errors = validate_order_payload(payload)

    # Assert
    assert (not errors) is expected_valid
    if expected_valid:
        assert parsed["quantity"] == 1
        assert parsed["customer_name"] == "Олена"
    else:
        assert "quantity" in errors


def test_validate_product_payload_defaults_and_rounds_price():
    # Arrange
    payload = {"weapon": " AK-47 ", "skin": " Redline ", "quality": " FT ", "price": 12.346}

    # Act
    parsed, errors = validate_product_payload(payload)

    # Assert
    assert errors == {}
    assert parsed["weapon"] == "AK-47"
    assert parsed["price"] == 12.35
    assert parsed["stock"] == 10
    assert parsed["category_id"] is None


@pytest.mark.parametrize(
    ("price", "expected_valid"),
    [
        (0, True),
        (-0.01, False),
        (math.inf, False),
        (math.nan, False),
        pytest.param(10**10000, False, id="huge-integer"),
        (True, False),
    ],
)
def test_validate_product_price_boundaries(price, expected_valid):
    # Arrange
    payload = {"weapon": "AK-47", "skin": "Redline", "quality": "FT", "price": price}

    # Act
    parsed, errors = validate_product_payload(payload)

    # Assert
    assert (not errors) is expected_valid
    if expected_valid:
        assert parsed["price"] == 0.0
    else:
        assert "price" in errors


@pytest.mark.parametrize(
    ("stock", "expected_valid"),
    [
        (0, True),
        (1, True),
        (-1, False),
        (True, False),
        (1.0, False),
        (None, False),
    ],
)
def test_validate_product_stock_boundaries(stock, expected_valid):
    # Arrange
    payload = {
        "weapon": "AK-47",
        "skin": "Redline",
        "quality": "FT",
        "price": 10,
        "stock": stock,
    }

    # Act
    parsed, errors = validate_product_payload(payload)

    # Assert
    assert (not errors) is expected_valid
    if expected_valid:
        assert parsed["stock"] == stock
    else:
        assert "stock" in errors


def test_validate_feedback_payload_rejects_empty_fields_and_normalizes_valid_data():
    # Arrange
    valid_payload = {"name": "  Марія  ", "email": " maria@example.com ", "message": "  Все добре  "}
    invalid_payload = {"name": "   ", "email": "bad-address", "message": ""}

    # Act
    parsed, valid_errors = validate_feedback_payload(valid_payload)
    invalid_parsed, invalid_errors = validate_feedback_payload(invalid_payload)

    # Assert
    assert valid_errors == {}
    assert parsed == {"name": "Марія", "email": "maria@example.com", "message": "Все добре"}
    assert invalid_parsed is None
    assert set(invalid_errors) == {"name", "email", "message"}
