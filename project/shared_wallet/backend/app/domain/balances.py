from dataclasses import dataclass


@dataclass
class SuggestedPayment:
    """ one payment that helps settle the wallet: from_user pays to_user """

    from_user_id: int
    to_user_id: int
    amount_paise: int


def compute_balances(paid: dict[int, int], owed: dict[int, int], sent: dict[int, int], received: dict[int, int], people: list[int]) -> dict[int, int]:
    """ balance = paid - own shares + settle-ups sent - settle-ups received; positive means others owe you """
    return {uid: paid.get(uid, 0) - owed.get(uid, 0) + sent.get(uid, 0) - received.get(uid, 0) for uid in people}


def suggest_payments(balances: dict[int, int]) -> list[SuggestedPayment]:
    """ greedy: the person who owes most pays the person owed most, until everyone is at zero """
    debtors = sorted(((-b, uid) for uid, b in balances.items() if b < 0), reverse=True)
    creditors = sorted(((b, uid) for uid, b in balances.items() if b > 0), reverse=True)
    payments: list[SuggestedPayment] = []
    i = j = 0
    while i < len(debtors) and j < len(creditors):
        owe, debtor = debtors[i]
        due, creditor = creditors[j]
        amount = min(owe, due)
        payments.append(SuggestedPayment(debtor, creditor, amount))
        debtors[i] = (owe - amount, debtor)
        creditors[j] = (due - amount, creditor)
        if debtors[i][0] == 0:
            i += 1
        if creditors[j][0] == 0:
            j += 1
    return payments
