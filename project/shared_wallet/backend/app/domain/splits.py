from dataclasses import dataclass
from enum import StrEnum

from app.domain.money import format_rupees


class SplitType(StrEnum):
    """ the three ways an expense can be divided """

    EQUAL = "equal"
    EXACT = "exact"
    PERCENT = "percent"


@dataclass
class ShareInput:
    """ one person in a split; value is paise for exact, basis points (1% = 100) for percent, unused for equal """

    user_id: int
    value: int = 0


class SplitError(ValueError):
    """ a split that does not add up or is otherwise impossible """


def compute_shares(total_paise: int, split_type: SplitType, people: list[ShareInput], payer_id: int) -> dict[int, int]:
    """ returns user_id -> share in paise; the shares always add up to total_paise exactly """
    if total_paise <= 0:
        raise SplitError("amount must be more than zero")
    if not people:
        raise SplitError("split between at least one person")
    ids = [p.user_id for p in people]
    if len(set(ids)) != len(ids):
        raise SplitError("each person can appear only once in a split")

    if split_type == SplitType.EXACT:
        if any(p.value <= 0 for p in people):
            raise SplitError("every exact share must be more than zero")
        given = sum(p.value for p in people)
        if given != total_paise:
            raise SplitError(f"exact shares add up to {format_rupees(given)}, but the amount is {format_rupees(total_paise)}")
        return {p.user_id: p.value for p in people}

    if split_type == SplitType.PERCENT:
        if any(p.value <= 0 for p in people):
            raise SplitError("every percentage must be more than zero")
        if sum(p.value for p in people) != 100_00:
            raise SplitError("percentages must add up to 100")
        shares = {p.user_id: total_paise * p.value // 100_00 for p in people}
    else:
        shares = {uid: total_paise // len(ids) for uid in ids}

    # the paise lost to rounding go to the payer if they are in the split, otherwise to the first person
    leftover = total_paise - sum(shares.values())
    shares[payer_id if payer_id in shares else ids[0]] += leftover
    return shares
