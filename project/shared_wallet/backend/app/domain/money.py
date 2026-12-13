from decimal import ROUND_HALF_UP, Decimal

# the largest single expense allowed: ten lakh rupees, in paise
MAX_AMOUNT_PAISE = 10_00_000 * 100


def rupees_to_paise(text: str) -> int:
    """ turns "900", "900.5" or "900.50" into 90050 paise; raises ValueError for anything else """
    value = Decimal(text.strip().replace(",", ""))
    if value != value.quantize(Decimal("0.01")):
        raise ValueError(f"{text!r} has more than 2 decimal places")
    return int((value * 100).to_integral_value(rounding=ROUND_HALF_UP))


def paise_to_text(paise: int) -> str:
    """ 90050 -> "900.50", used in messages and the activity history """
    sign = "-" if paise < 0 else ""
    return f"{sign}{abs(paise) // 100}.{abs(paise) % 100:02d}"


def format_rupees(paise: int) -> str:
    """ 10000000 -> "₹1,00,000.00", -3666 -> "-₹36.66": indian grouping, for messages people read """
    rupees, rest = divmod(abs(paise), 100)
    digits = str(rupees)
    # the last three digits stay together, then commas every two digits (lakh, crore)
    head, tail = digits[:-3], digits[-3:]
    while len(head) > 2:
        tail = head[-2:] + "," + tail
        head = head[:-2]
    grouped = f"{head},{tail}" if head else tail
    return f"{'-' if paise < 0 else ''}₹{grouped}.{rest:02d}"
