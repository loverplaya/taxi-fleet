"""Проверка и нормализация данных, вводимых пользователем."""
import re
from decimal import ROUND_HALF_UP, Decimal

from errors import ValidationError

# Латинские буквы, похожие на кириллические, приводятся к кириллице
_LATIN_TO_CYRILLIC = str.maketrans("ABEKMHOPCTYX", "АВЕКМНОРСТУХ")

_PLATE_RE = re.compile(r"^[АВЕКМНОРСТУХ]\d{3}[АВЕКМНОРСТУХ]{2}\d{2,3}$")
_LICENSE_RE = re.compile(r"^(\d{2})([\dАВЕКМНОРСТУХ]{2})(\d{6})$")
_NAME_RE = re.compile(r"^[A-Za-zА-Яа-яЁё][A-Za-zА-Яа-яЁё.\- ]*$")
_PHONE_CHARS_RE = re.compile(r"^[\d\s+\-()]+$")
_DISTANCE_RE = re.compile(r"^\d+(\.\d+)?$")

MAX_DISTANCE = Decimal("5000")
TENTH = Decimal("0.1")


def validate_address(value: str, field: str) -> str:
    text = " ".join((value or "").split())
    if not text:
        raise ValidationError(f"Укажите {field}.")
    if len(text) < 3:
        raise ValidationError(f"Поле «{field}» слишком короткое.")
    if len(text) > 200:
        raise ValidationError(f"Поле «{field}» не должно быть длиннее 200 символов.")
    return text


def parse_distance(value: str) -> Decimal:
    """Преобразует текст в расстояние (км) с точностью до 0,1."""
    text = (value or "").strip().replace(",", ".")
    if not text:
        raise ValidationError("Укажите расстояние маршрута.")
    if not _DISTANCE_RE.match(text):
        raise ValidationError("Расстояние должно быть числом, например 5,5.")
    distance = Decimal(text).quantize(TENTH, rounding=ROUND_HALF_UP)
    if distance <= 0:
        raise ValidationError("Расстояние должно быть больше нуля.")
    if distance > MAX_DISTANCE:
        raise ValidationError(f"Расстояние не может превышать {MAX_DISTANCE} км.")
    return distance


def validate_full_name(value: str) -> str:
    text = " ".join((value or "").split())
    if not text:
        raise ValidationError("Укажите ФИО водителя.")
    if len(text) > 100:
        raise ValidationError("ФИО не должно быть длиннее 100 символов.")
    if not _NAME_RE.match(text):
        raise ValidationError("ФИО может содержать только буквы, пробелы, точки и дефисы.")
    if len(text.split()) < 2:
        raise ValidationError("Укажите фамилию и имя (или инициалы), например «Иванов И.И.».")
    return text


def validate_phone(value: str) -> str:
    raw = (value or "").strip()
    if not raw:
        raise ValidationError("Укажите номер телефона водителя.")
    if not _PHONE_CHARS_RE.match(raw):
        raise ValidationError("Номер телефона может содержать только цифры, пробелы, «+», «-» и скобки.")
    digits = re.sub(r"\D", "", raw)
    if len(digits) == 11 and digits[0] in "78":
        digits = digits[1:]
    elif len(digits) != 10:
        raise ValidationError("Введите российский номер телефона, например +7 912 111-24-21.")
    return "+7" + digits


def validate_license(value: str) -> str:
    cleaned = re.sub(r"[\s\-]", "", (value or "").upper()).translate(_LATIN_TO_CYRILLIC)
    if not cleaned:
        raise ValidationError("Укажите номер водительского удостоверения.")
    match = _LICENSE_RE.match(cleaned)
    if not match:
        raise ValidationError("Номер удостоверения должен иметь вид «9900 123456» (10 символов).")
    return f"{match.group(1)}{match.group(2)} {match.group(3)}"


def validate_plate(value: str) -> str:
    cleaned = re.sub(r"[\s\-]", "", (value or "").upper()).translate(_LATIN_TO_CYRILLIC)
    if not cleaned:
        raise ValidationError("Укажите государственный номер автомобиля.")
    if not _PLATE_RE.match(cleaned):
        raise ValidationError("Государственный номер должен иметь вид «А123АА777».")
    return cleaned


def validate_brand_model(value: str) -> str:
    text = " ".join((value or "").split())
    if not text:
        raise ValidationError("Укажите марку и модель автомобиля.")
    if len(text) < 2 or len(text) > 60:
        raise ValidationError("Марка и модель должны содержать от 2 до 60 символов.")
    if not any(ch.isalpha() for ch in text):
        raise ValidationError("Марка и модель должны содержать буквы.")
    return text


def validate_status(value: str, allowed: tuple[str, ...]) -> str:
    if value not in allowed:
        raise ValidationError("Выберите статус из списка.")
    return value
