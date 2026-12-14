# Shared Wallet, doc 5 of 5: the whole backend as call chains, by topic (part 2 of 4)

This is part 2 of doc 5. Doc 3 explained every file line by line, and doc 4 followed every button from the screen to the database. This doc takes the **third view**: it groups the code by **topic** (log in, add an expense, settle up, budget alerts, import, recurring bills, the audit trail, the tests) and shows, for each topic, the chain of functions that runs, in order, with the files they live in. Every chain was recorded from the real running app (not drawn from memory), and the pieces that doc 3 and doc 4 already explain are linked instead of repeated.

**All the parts of doc 5:**

- [part 1 (`05 call chains_1.md`): how to read the chains, login and the JWT, adding and splitting an expense](05%20call%20chains_1.md)
- **part 2 (`05 call chains_2.md`): balances and settle-up, budget alerts over the websocket** (this part)
- [part 3 (`05 call chains_3.md`): importing a statement in the background, recurring bills and the scheduler](05%20call%20chains_3.md)
- [part 4 (`05 call chains_4.md`): the audit trail, the tests, and the map of which file is in which chain](05%20call%20chains_4.md)

**Common questions about this doc, and where each one is answered:**

- How does balances and settling up work, call by call? → [Balances and settling up](#4-balances-and-settling-up)
- What is the call chain of "Reading the balances"? → [Balances and settling up](#4-balances-and-settling-up)
- What is the call chain of "Recording a payment"? → [Balances and settling up](#4-balances-and-settling-up)
- What is the call chain of "Deleting a payment"? → [Balances and settling up](#4-balances-and-settling-up)
- Which tests cover "balances and settling up", which fixtures do they use and what do they check? → [Balances and settling up](#4-balances-and-settling-up)
- How does budget alerts and the live messages work, call by call? → [Budget alerts and the live messages](#5-budget-alerts-and-the-live-messages)
- What is the call chain of "Setting a budget"? → [Budget alerts and the live messages](#5-budget-alerts-and-the-live-messages)
- What is the call chain of "The alert check inside "add an expense""? → [Budget alerts and the live messages](#5-budget-alerts-and-the-live-messages)
- What is the call chain of "Both levels in one go"? → [Budget alerts and the live messages](#5-budget-alerts-and-the-live-messages)
- What is the call chain of "Opening a wallet page (websocket)"? → [Budget alerts and the live messages](#5-budget-alerts-and-the-live-messages)
- What is the call chain of "Opening the bell (websocket)"? → [Budget alerts and the live messages](#5-budget-alerts-and-the-live-messages)
- Which tests cover "budget alerts and the live messages", which fixtures do they use and what do they check? → [Budget alerts and the live messages](#5-budget-alerts-and-the-live-messages)

---

## 4. Balances and settling up

### Simple version

Nobody stores "Ravi is owed 913 rupees" anywhere. The app adds up what each person paid, subtracts what they owe in shares, adjusts for the payments people already made to each other, and shows the result. A second small calculation then suggests the fewest payments that bring everyone back to zero.

### Real-life example

A shared notebook of a flat. At month end, someone adds up every bill (who paid, who owes what share), writes the net figure next to each name, and then says "Priya pays Ravi 200, Arjun pays Ravi 1,400, and then we are even". If a bill is later found to be wrong, they fix the bill and add up again, instead of correcting the net figures by hand.

### Real-world use case

Computing balances from the saved facts, instead of storing balances, means they can never drift out of step with the expenses: add, edit or delete an expense and the next look at the balances is right by construction. Banks and ledgers use the same idea (balance = sum of entries).

### Technical deep dive

Three chains follow: reading the balances (with the suggestions), recording a payment someone made outside the app, and deleting such a payment. Money is whole **paise** (integers) everywhere, so the sums add up exactly and the balances of all people always add up to zero.

![The balance calculation: four queries feed compute_balances, then suggest_payments; recording a payment feeds the next calculation](../diagrams/wallet_chain_balances.png)

**How to read this diagram:** Read from the top. The route calls `load_balances`, which runs four small queries (what each person paid, what each person's shares add up to, the payments sent and received, and who takes part). Their results go into the pure function `compute_balances` (paid minus owed plus sent minus received), and the balances go into `suggest_payments`. The dashed arrow at the bottom is the key idea: recording a payment adds one row, and the **next** calculation simply includes it.

**11. Reading the balances**

Ravi opens the Balances tab. The wallet holds expenses worth 1,370 rupees that Ravi paid, and every expense is split equally between three people.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1  (front door: the route's dependencies run first: get_current_user finds who is asking; on a wallet route get_wallet_access also checks the membership; get_service builds the service)
 2  balances(access=WalletAccess(wallet=1, user=1, role=OWNER), service=BalanceS...)    [app/api/balances.py:20]
 3    BalanceService.balances(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/balances.py:23]
 4      load_balances(wallet_id=1)    [app/services/base.py:40]
 5        ExpenseRepository.paid_totals(wallet_id=1)    [app/repositories/expenses.py:68]
 6          SQL  SELECT expenses where wallet_id, deleted (sum)
 7        ExpenseRepository.share_totals(wallet_id=1)    [app/repositories/expenses.py:76]
 8          SQL  SELECT expense_shares where wallet_id, deleted (sum)
 9        ExpenseRepository.settlement_totals(wallet_id=1)    [app/repositories/expenses.py:143]
10          SQL  SELECT settlements where wallet_id, deleted
11        WalletRepository.money_member_ids(wallet_id=1)    [app/repositories/wallets.py:55]
12          SQL  SELECT memberships where wallet_id, role
13        compute_balances(paid={1: 137000}, owed={1: 45694, 3: 45653, 2: 45653}, sent={}, rec...)    [app/domain/balances.py:13]
14          -> {1: 91306, 2: -45653, 3: -45653}
15      WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
16        SQL  SELECT memberships where wallet_id
17      UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
18        SQL  SELECT users where id
19      suggest_payments(balances={1: 91306, 2: -45653, 3: -45653})    [app/domain/balances.py:18]
20        -> [SuggestedPayment(from_user_id=3, to_user_id=1, amount_paise=45653), SuggestedPayment(from_user_id=2, to_user_id=1, amount_paise=45653)]
21  SQL  ROLLBACK
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | dependencies | The dependencies run first. |  |
| 2 | route | The route function (`api/balances.py` line 20). | [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes) |
| 3 | service | The service starts (`services/balances.py` line 23). | [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments) |
| 4 | service | The shared helper of `services/base.py` that the dashboard and the leave rule also use. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 5 to 6 | repository | One SQL `sum ... group by`: how much each person **paid**, over expenses that are not deleted. | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) |
| 7 to 8 | repository | One SQL `sum ... group by`: how much each person **owes** in shares, over the same expenses. | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) |
| 9 to 10 | repository | The payments already recorded (not deleted): who sent and who received how much. This recording has none yet, so both are empty. | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) |
| 11 to 12 | repository | Who takes part: the owners and members (viewers never owe or get anything). | [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships) |
| 13 to 14 | domain | The pure function: paid minus owed plus sent minus received, for every person. Positive means the others owe that person. | [`backend/app/domain/balances.py`](03%20code%20walkthrough_2.md#16-backendappdomainbalancespy-who-owes-whom) |
| 15 to 16 | repository | The roles, so that the answer can show them and hide people who left with a zero balance. | [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships) |
| 17 to 18 | repository | The names of the people. | [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) |
| 19 to 21 | domain | Another pure function builds the suggestions: the biggest debtor pays the biggest creditor, and so on until everyone is at zero. | [`backend/app/domain/balances.py`](03%20code%20walkthrough_2.md#16-backendappdomainbalancespy-who-owes-whom) |

**What to notice:**

- The numbers are visible in the recorded lines: `compute_balances` was called with `paid={1: 137000}` and `owed={1: 45694, 3: 45653, 2: 45653}` and returned `{1: 91306, 2: -45653, 3: -45653}`. The three results add up to zero, which is the property the test below asserts.
- `suggest_payments` returned two payments, Arjun to Ravi 45653 and Priya to Ravi 45653 paise. Two payments is the fewest possible for this situation; the algorithm is greedy, which is optimal here and in general gives a payment count that is at most "people minus one".
- There is no `commit` and no `record`: reading changes nothing, and the transaction ends with `ROLLBACK`.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes) | `balances` |
| [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments) | `BalanceService.balances` |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | `load_balances` |
| [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) | `ExpenseRepository.paid_totals`, `ExpenseRepository.share_totals`, `ExpenseRepository.settlement_totals` |
| [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships) | `WalletRepository.money_member_ids`, `WalletRepository.roles` |
| [`backend/app/domain/balances.py`](03%20code%20walkthrough_2.md#16-backendappdomainbalancespy-who-owes-whom) | `compute_balances`, `suggest_payments` |
| [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) | `UserRepository.names` |

**12. Recording a payment**

Arjun pays Ravi what the app suggested (45653 paise) outside the app, with cash or a bank transfer, and records it with the button on the suggestion.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1  (front door: the route's dependencies run first: get_current_user finds who is asking; on a wallet route get_wallet_access also checks the membership; get_service builds the service)
 2  record_payment(data=SettlementIn(from_user_id=3, to_user_id=1, amount_paise=45653,...)    [app/api/balances.py:32]
 3    BalanceService.record_payment(access=WalletAccess(wallet=1, user=3, role=MEMBER), data=Settlement...)    [app/services/balances.py:49]
 4      require_money_role(access=WalletAccess(wallet=1, user=3, role=MEMBER), action='record ...)    [app/services/base.py:34]
 5      ensure_open(access=WalletAccess(wallet=1, user=3, role=MEMBER))    [app/services/base.py:22]
 6      WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
 7        SQL  SELECT memberships where wallet_id
 8      ExpenseRepository.add(obj=Settlement())    [app/repositories/expenses.py:30]
 9      SQL  INSERT settlements
10      BalanceService._settlements_out(settlements=[Settlement(id=1)])    [app/services/balances.py:38]
11        UserRepository.names(user_ids={1, 3})    [app/repositories/users.py:29]
12          SQL  SELECT users where id
13      BaseService.record(wallet_id=1, actor_id=3, action='settlement.recorded', entity_type=...)    [app/services/base.py:57]
14      BaseService.notify(user_ids={1}, wallet_id=1, kind='settlement', message='Arjun paid R...)    [app/services/base.py:63]
15      BaseService.broadcast(wallet_id=1, message={type: 'settlement_added', settlement_id: 1})    [app/services/base.py:69]
16      BaseService.commit()    [app/services/base.py:73]
17        SQL  INSERT activity
18        SQL  INSERT notifications
19        SQL  COMMIT
20        ConnectionManager.to_user(user_id=1, message={type: 'notification', kind: 'settlement', messa...)    [app/core/realtime.py:39]
21        ConnectionManager.to_wallet(wallet_id=1, message={type: 'settlement_added', settlement_id: 1})    [app/core/realtime.py:35]
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | dependencies | The dependencies run first. Arjun is a member, not the owner. |  |
| 2 | route | The route receives the validated `SettlementIn`. | [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes) |
| 3 | service | The service starts (`services/balances.py` line 49). | [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments) |
| 4 | service | Viewers may not record payments. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 5 | service | An archived wallet is read-only. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 6 to 7 | repository | Both people named in the payment must be owners or members of this wallet. The service also checks, without calling any function, that the two people are different, that the date is not in the future, and that a member records only a payment he or she is part of (the owner may record any). | [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships) |
| 8 | repository | The `Settlement` row is added to the session. | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) |
| 9 | database | `flush()` sends the INSERT so that the new id exists. |  |
| 10 to 12 | service | The names for the answer. | [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments) |
| 13 | service | The history line `settlement.recorded` is queued. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 14 | service | A notification is queued for the **other** person of the payment (the set `{from, to}` minus the person who acted), here only Ravi. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 15 | service | The live message `settlement_added` is queued. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 16 to 21 | service | One transaction writes the INSERTs of the history line and the notification and COMMITs, then the two messages are sent. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |

**What to notice:**

- No balance is stored or changed. The only change is **one new row** in `settlements`; the next call of chain 11 ("Reading the balances", in [section 4](05%20call%20chains_2.md#4-balances-and-settling-up)) will include it in `sent` and `received`, and both people's balances move towards zero by that amount.
- The same rules as expenses apply to the live side: nothing is announced unless the COMMIT worked.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes) | `record_payment` |
| [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments) | `BalanceService.record_payment`, `BalanceService._settlements_out` |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | `require_money_role`, `ensure_open`, `BaseService.record`, `BaseService.notify`, `BaseService.broadcast`, `BaseService.commit` |
| [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships) | `WalletRepository.roles` |
| [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) | `ExpenseRepository.add` |
| [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) | `UserRepository.names` |
| [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) | `ConnectionManager.to_user`, `ConnectionManager.to_wallet` |

**13. Deleting a payment**

Ravi deletes the payment because it was recorded by mistake. Like expenses, payments are soft-deleted.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1  (front door: the route's dependencies run first: get_current_user finds who is asking; on a wallet route get_wallet_access also checks the membership; get_service builds the service)
 2  delete_payment(settlement_id=1, access=WalletAccess(wallet=1, user=1, role=OWNER),...)    [app/api/balances.py:38]
 3    BalanceService.delete_payment(access=WalletAccess(wallet=1, user=1, role=OWNER), settlement_id=1)    [app/services/balances.py:74]
 4      require_money_role(access=WalletAccess(wallet=1, user=1, role=OWNER), action='delete p...)    [app/services/base.py:34]
 5      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
 6      ExpenseRepository.get_settlement(wallet_id=1, settlement_id=1)    [app/repositories/expenses.py:132]
 7        SQL  SELECT settlements where wallet_id, id
 8      BalanceService._settlements_out(settlements=[Settlement(id=1)])    [app/services/balances.py:38]
 9        UserRepository.names(user_ids={1, 3})    [app/repositories/users.py:29]
10          SQL  UPDATE settlements set deleted
11          SQL  SELECT users where id
12      BaseService.record(wallet_id=1, actor_id=1, action='settlement.deleted', entity_type='...)    [app/services/base.py:57]
13      BaseService.broadcast(wallet_id=1, message={type: 'settlement_deleted', settlement_id: 1})    [app/services/base.py:69]
14      BaseService.commit()    [app/services/base.py:73]
15        SQL  INSERT activity
16        SQL  COMMIT
17        ConnectionManager.to_wallet(wallet_id=1, message={type: 'settlement_deleted', settlement_id: 1})    [app/core/realtime.py:35]
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | dependencies | The dependencies run first. |  |
| 2 | route | The route receives the payment id. | [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes) |
| 3 | service | The service starts (`services/balances.py` line 74). | [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments) |
| 4 | service | Viewers may not delete payments. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 5 | service | An archived wallet is read-only. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 6 to 7 | repository | The payment is loaded (it must belong to this wallet). | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) |
| 8 to 11 | service | The names are loaded for the history line. Only the person who recorded the payment, or the owner, may delete it. | [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments) |
| 12 | service | The history line `settlement.deleted` is queued. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 13 | service | The live message `settlement_deleted` is queued. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 14 to 17 | service | INSERT of the history line, COMMIT, then the message. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |

**What to notice:**

- The `UPDATE settlements set deleted` shows up **under** `UserRepository.names`, not under `commit`. The service set `settlement.deleted = True` earlier; the first SELECT afterwards (the names) made SQLAlchemy send the UPDATE first, the same autoflush effect explained in chain 7 ("Adding an expense", in [section 3](05%20call%20chains_1.md#3-adding-splitting-editing-and-deleting-an-expense)).
- From the next `settlement_totals` on, the payment is ignored (`deleted = false` is part of that query) and the balances go back to what they were before it was recorded.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes) | `delete_payment` |
| [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments) | `BalanceService.delete_payment`, `BalanceService._settlements_out` |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | `require_money_role`, `ensure_open`, `BaseService.record`, `BaseService.broadcast`, `BaseService.commit` |
| [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) | `ExpenseRepository.get_settlement` |
| [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) | `UserRepository.names` |
| [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) | `ConnectionManager.to_wallet` |

**Tests that cover this topic** (the numbers are the HTTP requests made by the fixtures, then by the test body):

| Test (line) | Fixtures it asks for | HTTP requests: fixtures, test | What it checks |
|---|---|---|---|
| `test_balances_add_up_to_zero_and_suggestions_clear_them` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 121) | `api`, `flat` | 12, 7 | doc 1 section 9's example (arjun plays ani): ₹3,000 electricity paid by ravi, ₹1,200 groceries paid by priya |
| `test_settle_up_rules` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 136) | `api`, `flat` | 12, 6 | members only record payments they're in; the owner records any; two different people |

**A test followed step by step: `test_balances_add_up_to_zero_and_suggestions_clear_them`**

The test plays the example of doc 1: Ravi pays 3,000 rupees of electricity and Priya pays 1,200 rupees of groceries, both split equally. It checks the three chains of this topic against numbers computed by hand.

**The code:** from [`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), lines 121 to 133:

```text
121  def test_balances_add_up_to_zero_and_suggestions_clear_them(api, flat):
122      """ doc 1 section 9's example (arjun plays ani): ₹3,000 electricity paid by ravi, ₹1,200 groceries paid by priya """
123      add_expense(api, flat, "ravi", 300000, "ravi", EVERYONE, category="Electricity", description="Electricity")
124      add_expense(api, flat, "priya", 120000, "priya", EVERYONE)
125      before = balances(api, flat)
126      assert before == {"arjun": -140000, "ravi": 160000, "priya": -20000}
127      assert sum(before.values()) == 0
128      suggestions = api.get("ravi", f"{flat.url}/balances").json()["suggestions"]
129      assert [(s["from_name"], s["to_name"], s["amount_paise"]) for s in suggestions] == [("Arjun", "Ravi", 140000), ("Priya", "Ravi", 20000)]
130      for s in suggestions:
131          assert api.post("ravi", f"{flat.url}/settlements", json={"from_user_id": s["from_user_id"], "to_user_id": s["to_user_id"],
132                                                                  "amount_paise": s["amount_paise"], "settled_on": TODAY.isoformat()}).status_code == 201
133      assert balances(api, flat) == {"ravi": 0, "priya": 0, "arjun": 0}
```

**What each part does:**

- Lines 123 and 124: two `add_expense(...)` helper calls (the "add" chain twice), with amounts in paise.
- Lines 125 and 126: `balances(api, flat)` is a helper of `conftest.py`: it calls `GET .../balances` and turns the answer into `{username: paise}`. The expected values come from the arithmetic: total 4,200 rupees, each owes 1,400; Ravi paid 3,000 so he is owed 1,600; Priya paid 1,200 so she owes 200; Arjun paid nothing so he owes 1,400.
- Line 127: the three balances must add up to exactly zero.
- Lines 128 and 129: the suggestions must be Arjun to Ravi 140000 and Priya to Ravi 20000 paise.
- Lines 130 to 132: **every suggestion is turned into a real payment** with `POST .../settlements` (the "record a payment" chain), and each must answer `201`.
- Line 133: after the payments, every balance must be exactly `0`.

**The fixtures pytest set up for it, as pytest itself printed them** (`pytest -v --setup-show`; `S` is session scope, `F` is function scope; deeper indentation is the order of the dependency chain):

```text
        SETUP    F client
        SETUP    F api (fixtures used: client)
        SETUP    F flat (fixtures used: api)
        tests/test_expenses.py::test_balances_add_up_to_zero_and_suggestions_clear_them (fixtures used: api, client, database, flat) .
        TEARDOWN F flat
        TEARDOWN F api
        TEARDOWN F client
```

**The HTTP requests it caused, in order** (recorded from the same run: 12 by the fixtures before the test body started, then 7 by the test itself; websocket connections are not in this list):

```text
setup  POST /auth/register -> 201
setup  POST /auth/token -> 200
setup  POST /auth/register -> 201
setup  POST /auth/token -> 200
setup  POST /auth/register -> 201
setup  POST /auth/token -> 200
setup  POST /wallets -> 201
setup  POST /wallets/1/invites -> 201
setup  POST /invites/1/accept -> 204
setup  POST /wallets/1/invites -> 201
setup  POST /invites/2/accept -> 204
setup  GET /wallets/1/categories -> 200
test   POST /wallets/1/expenses -> 201
test   POST /wallets/1/expenses -> 201
test   GET /wallets/1/balances -> 200
test   GET /wallets/1/balances -> 200
test   POST /wallets/1/settlements -> 201
test   POST /wallets/1/settlements -> 201
test   GET /wallets/1/balances -> 200
```

**What to notice:**

- The test ends with the property that justifies the design: following the suggestions leaves the wallet at zero, with no rounding left over, because everything is integer paise.
- The request list below is the complete record of what the test did: the fixture's requests first, then the two expenses, the reads of the balances, the two payments, and the last read.

### Connecting back

Doc 3 explains [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes), [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), [`backend/app/domain/balances.py`](03%20code%20walkthrough_2.md#16-backendappdomainbalancespy-who-owes-whom) and the totals queries in [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups). The screens are button 17 ("Opening the Balances tab", in [section 12](04%20frontend%20to%20backend_4.md#12-screen-7-balances-and-settling-up)), button 19 ("Record payment button", in [section 12](04%20frontend%20to%20backend_4.md#12-screen-7-balances-and-settling-up)) and button 20 ("Delete (payment) button", in [section 12](04%20frontend%20to%20backend_4.md#12-screen-7-balances-and-settling-up)) in doc 4. The expenses that feed these sums are created in [section 3](05%20call%20chains_1.md#3-adding-splitting-editing-and-deleting-an-expense).

---

## 5. Budget alerts and the live messages

### Simple version

When the money spent in a category passes 80 per cent and later 100 per cent of its monthly limit, the app tells everybody once per level, with a line in the bell and a banner on the open page. "Live" means the message reaches the page without a refresh, through a connection that stays open (a websocket).

### Real-life example

A fuel gauge with two warning lights. The first light comes on at 80 per cent, the second at 100 per cent, and each light comes on once per tank, not every time the needle moves. Anyone looking at the dashboard sees it come on while they are looking.

### Real-world use case

Budgets are only useful if the warning comes while there is still time to act. Live messages are also what makes a shared app feel shared: when Priya adds an expense, Ravi's open page changes without his doing anything.

### Technical deep dive

Five chains follow: setting a budget (which re-checks the alerts at once), the alert check inside the add-expense chain, the case where **both** levels fire at once, and the two websocket connections that carry the messages (`/ws/wallets/{id}` for the open wallet and `/ws/me` for the bell). One rule explains the order of everything: **messages are queued during the request and sent only after COMMIT** (the "outbox" of `BaseService`).

![Inside one request before COMMIT the budget check decides whether to queue an alert; after COMMIT the queued messages are sent to the bell and the wallet page](../diagrams/wallet_chain_alerts.png)

**How to read this diagram:** Follow the arrows from the left box. Everything in the purple group happens **inside one request, before COMMIT**: the expense is saved, `check_budget` compares this month's spending with the limit, and the diamond asks whether 80 or 100 per cent has been reached. `record_alert` is the guard: it answers true only the first time (the unique key rejects the second try), and only then are the notification and the live message queued. After the COMMIT (green group) the manager sends the queued messages to the person's bell and to the wallet page.

**14. Setting a budget**

Ravi sets a limit of 1,000 rupees (100000 paise) for Groceries. The owner-only action is followed, in the same request, by a first alert check: if the month's spending were already above the new limit, the alerts would fire right away.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1  (front door: the route's dependencies run first: get_current_user finds who is asking; on a wallet route get_wallet_access also checks the membership; get_service builds the service)
 2  set_budget(category_id=2, data=BudgetIn(limit_paise=100000), access=WalletAcce...)    [app/api/budgets.py:28]
 3    BudgetService.set(access=WalletAccess(wallet=1, user=1, role=OWNER), category_id=2, d...)    [app/services/budgets.py:58]
 4      require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='set budg...)    [app/services/base.py:28]
 5      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
 6      CategoryRepository.get(wallet_id=1, category_id=2)    [app/repositories/categories.py:28]
 7        SQL  SELECT categories where wallet_id, id
 8      BudgetRepository.for_category(wallet_id=1, category_id=2)    [app/repositories/budgets.py:26]
 9        SQL  SELECT budgets where wallet_id, category_id
10      BudgetRepository.add(budget=Budget())    [app/repositories/budgets.py:14]
11      SQL  INSERT budgets
12      BaseService.record(wallet_id=1, actor_id=1, action='budget.set', entity_type='budget',...)    [app/services/base.py:57]
13      check_budget(service=BudgetService, wallet_id=1, category_id=2, day=2027-01-15)    [app/services/budgets.py:28]
14        BudgetRepository.for_category(wallet_id=1, category_id=2)    [app/repositories/budgets.py:26]
15          SQL  INSERT activity
16          SQL  SELECT budgets where wallet_id, category_id
17        ExpenseRepository.spent_by_category(wallet_id=1, start=2027-01-01, end=2027-02-01)    [app/repositories/expenses.py:84]
18          SQL  SELECT expenses where wallet_id, deleted, expense_date (sum)
19        CategoryRepository.get(wallet_id=1, category_id=2)    [app/repositories/categories.py:28]
20          SQL  SELECT categories where wallet_id, id
21      BaseService.broadcast(wallet_id=1, message={type: 'budgets_changed'})    [app/services/base.py:69]
22      BaseService.commit()    [app/services/base.py:73]
23        SQL  COMMIT
24        ConnectionManager.to_wallet(wallet_id=1, message={type: 'budgets_changed'})    [app/core/realtime.py:35]
25      BudgetService.for_month(access=WalletAccess(wallet=1, user=1, role=OWNER), day=2027-01-15)    [app/services/budgets.py:54]
26        budget_statuses(wallet_id=1, day=2027-01-15)    [app/services/budgets.py:17]
27          ExpenseRepository.spent_by_category(wallet_id=1, start=2027-01-01, end=2027-02-01)    [app/repositories/expenses.py:84]
28            SQL  BEGIN
29            SQL  SELECT expenses where wallet_id, deleted, expense_date (sum)
30          BudgetRepository.list_with_categories(wallet_id=1)    [app/repositories/budgets.py:18]
31            SQL  SELECT budgets where wallet_id
32  SQL  ROLLBACK
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | dependencies | The dependencies run first. |  |
| 2 | route | The route receives the category id and the validated `BudgetIn`. | [`backend/app/api/budgets.py`](03%20code%20walkthrough_8.md#65-backendappapibudgetspy-budget-routes) |
| 3 | service | The service starts (`services/budgets.py` line 58). | [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) |
| 4 | service | Only the owner sets budgets. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 5 | service | An archived wallet is read-only. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 6 to 7 | repository | The category must belong to this wallet. | [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories) |
| 8 to 9 | repository | Is there already a budget for it? Here there is not. | [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts) |
| 10 | repository | A new `Budget` row is added. | [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts) |
| 11 | database | `flush()` sends the INSERT. |  |
| 12 | service | The history line `budget.set` is queued, with `{"limit": ["none", "₹1,000.00"]}`. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 13 to 20 | service | The alert check runs with today's date: it reads the budget back, adds up this month's spending of the category (nothing yet) and finds 0 per cent, so nothing is queued. | [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) |
| 21 | service | `budgets_changed` is queued, so other open pages reload their budget bars. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 22 to 24 | service | INSERT of the history line (shown inside `for_category`, by autoflush), COMMIT, then the message. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 25 to 32 | service | The answer is the budgets screen's data for the current month. | [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) |

**What to notice:**

- `INSERT activity` is again displayed inside the first SELECT after `record`, which is the `for_category` read inside `check_budget`.
- If the owner **lowers** a limit below what has already been spent this month, the same `check_budget` queues the alerts in this request. That is why setting a budget calls it.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/budgets.py`](03%20code%20walkthrough_8.md#65-backendappapibudgetspy-budget-routes) | `set_budget` |
| [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) | `BudgetService.set`, `check_budget`, `BudgetService.for_month`, `budget_statuses` |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | `require_owner`, `ensure_open`, `BaseService.record`, `BaseService.broadcast`, `BaseService.commit` |
| [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories) | `CategoryRepository.get` |
| [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts) | `BudgetRepository.for_category`, `BudgetRepository.add`, `BudgetRepository.list_with_categories` |
| [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) | `ExpenseRepository.spent_by_category` |
| [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) | `ConnectionManager.to_wallet` |

**15. The alert check inside "add an expense"**

This is lines 25 to 49 of the add-expense chain (chain 7 ("Adding an expense", in [section 3](05%20call%20chains_1.md#3-adding-splitting-editing-and-deleting-an-expense))), repeated alone: the budget check, the commit and the sends. The expense of 900 rupees takes Groceries to 90 per cent of a 1,000 rupee limit, so the 80 per cent alert fires and the 100 per cent one does not.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1      check_budget(service=ExpenseService, wallet_id=1, category_id=2, day=2027-01-15)    [app/services/budgets.py:28]
 2        BudgetRepository.for_category(wallet_id=1, category_id=2)    [app/repositories/budgets.py:26]
 3          SQL  INSERT activity
 4          SQL  INSERT notifications
 5          SQL  SELECT budgets where wallet_id, category_id
 6        ExpenseRepository.spent_by_category(wallet_id=1, start=2027-01-01, end=2027-02-01)    [app/repositories/expenses.py:84]
 7          SQL  SELECT expenses where wallet_id, deleted, expense_date (sum)
 8        CategoryRepository.get(wallet_id=1, category_id=2)    [app/repositories/categories.py:28]
 9          SQL  SELECT categories where wallet_id, id
10        BudgetRepository.record_alert(wallet_id=1, category_id=2, month='2027-01', level=80)    [app/repositories/budgets.py:34]
11          SQL  INSERT budget_alerts
12        WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
13          SQL  SELECT memberships where wallet_id
14        BaseService.notify(user_ids=<dict_keys>, wallet_id=1, kind='budget_alert', message='Gr...)    [app/services/base.py:63]
15        BaseService.broadcast(wallet_id=1, message={type: 'budget_alert', category: 'Groceries', ...)    [app/services/base.py:69]
16      BaseService.commit()    [app/services/base.py:73]
17        SQL  INSERT notifications
18        SQL  COMMIT
19        ConnectionManager.to_user(user_id=2, message={type: 'notification', kind: 'expense_added', me...)    [app/core/realtime.py:39]
20        ConnectionManager.to_user(user_id=3, message={type: 'notification', kind: 'expense_added', me...)    [app/core/realtime.py:39]
21        ConnectionManager.to_wallet(wallet_id=1, message={type: 'expense_added', expense_id: 1})    [app/core/realtime.py:35]
22        ConnectionManager.to_user(user_id=1, message={type: 'notification', kind: 'budget_alert', mes...)    [app/core/realtime.py:39]
23        ConnectionManager.to_user(user_id=2, message={type: 'notification', kind: 'budget_alert', mes...)    [app/core/realtime.py:39]
24        ConnectionManager.to_user(user_id=3, message={type: 'notification', kind: 'budget_alert', mes...)    [app/core/realtime.py:39]
25        ConnectionManager.to_wallet(wallet_id=1, message={type: 'budget_alert', category: 'Groceries', ...)    [app/core/realtime.py:35]
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | service | The check starts; it has the wallet, the category and the expense's date (the month is taken from it). | [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) |
| 2 to 5 | repository | The category's budget is loaded (its INSERTs of the history line and notifications are sent first, by autoflush). If there were no budget the function would return here. | [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts) |
| 6 to 7 | repository | The month's spending of the category is summed in SQL: `expense_date >= first of month and < first of next month`, deleted rows excluded. | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) |
| 8 to 9 | repository | The category's name, for the message. | [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories) |
| 10 to 11 | repository | The guard for level 80: an INSERT into `budget_alerts` with `ON CONFLICT DO NOTHING`; it returns true only if the row was new. The 100 per cent level is not attempted for this expense, because the percentage (90) is below 100: the condition `percent >= level` is checked first. | [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts) |
| 12 to 13 | repository | Everybody in the wallet, including viewers, gets the alert. | [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships) |
| 14 | service | A notification row per person, and a bell message per person, queued. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 15 | service | The banner message for the open wallet page, queued. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 16 to 18 | service | COMMIT writes the rows; the queue is then emptied. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 19 to 25 | core | The bell messages and the wallet messages go out in the order they were queued: first those of the expense, then those of the alert. | [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) |

**What to notice:**

- The condition is `percent >= level and await record_alert(...)`: Python stops at the first false part, so `record_alert` is **not called** for a level that has not been reached. That is why the `INSERT budget_alerts` appears once, for level 80.
- The unique key of `budget_alerts` is (wallet, category, month, level). A new month starts with no rows, so a category can alert again next month (`test_a_new_month_can_alert_again`).
- `spent` includes the new expense because the expense was flushed before the check; the check sees uncommitted rows of its own transaction.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) | `check_budget` |
| [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts) | `BudgetRepository.for_category`, `BudgetRepository.record_alert` |
| [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) | `ExpenseRepository.spent_by_category` |
| [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories) | `CategoryRepository.get` |
| [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships) | `WalletRepository.roles` |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | `BaseService.notify`, `BaseService.broadcast`, `BaseService.commit` |
| [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) | `ConnectionManager.to_user`, `ConnectionManager.to_wallet` |

**16. Both levels in one go**

A recurring bill of 30,000 rupees is added to a Rent budget of 30,000 rupees. Spending goes from 0 to 100 per cent in one step, so both alerts fire in the same call of `check_budget`. (This is lines 30 to 51 of the scheduler chain chain 22 ("The scheduled run on the due date", in [section 7](05%20call%20chains_3.md#7-recurring-bills-and-the-scheduler)).)

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1        check_budget(service=RecurringService, wallet_id=1, category_id=1, day=2027-01-15)    [app/services/budgets.py:28]
 2          BudgetRepository.for_category(wallet_id=1, category_id=1)    [app/repositories/budgets.py:26]
 3            SQL  INSERT activity
 4            SQL  INSERT notifications
 5            SQL  SELECT budgets where wallet_id, category_id
 6          ExpenseRepository.spent_by_category(wallet_id=1, start=2027-01-01, end=2027-02-01)    [app/repositories/expenses.py:84]
 7            SQL  SELECT expenses where wallet_id, deleted, expense_date (sum)
 8          CategoryRepository.get(wallet_id=1, category_id=1)    [app/repositories/categories.py:28]
 9            SQL  SELECT categories where wallet_id, id
10          BudgetRepository.record_alert(wallet_id=1, category_id=1, month='2027-01', level=80)    [app/repositories/budgets.py:34]
11            SQL  INSERT budget_alerts
12          WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
13            SQL  SELECT memberships where wallet_id
14          BaseService.notify(user_ids=<dict_keys>, wallet_id=1, kind='budget_alert', message='Re...)    [app/services/base.py:63]
15          BaseService.broadcast(wallet_id=1, message={type: 'budget_alert', category: 'Rent', perce...)    [app/services/base.py:69]
16          BudgetRepository.record_alert(wallet_id=1, category_id=1, month='2027-01', level=100)    [app/repositories/budgets.py:34]
17            SQL  INSERT notifications
18            SQL  INSERT budget_alerts
19          WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
20            SQL  SELECT memberships where wallet_id
21          BaseService.notify(user_ids=<dict_keys>, wallet_id=1, kind='budget_alert', message='Re...)    [app/services/base.py:63]
22          BaseService.broadcast(wallet_id=1, message={type: 'budget_alert', category: 'Rent', perce...)    [app/services/base.py:69]
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | service | The check starts. | [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) |
| 2 to 5 | repository | The budget is loaded. | [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts) |
| 6 to 7 | repository | The spending is 30000 rupees: 100 per cent. | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) |
| 8 to 9 | repository | The category's name. | [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories) |
| 10 to 13 | repository | Level 80 is first: its alert row is new, so it is queued. | [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts) |
| 14 | service | The notification for the 80 per cent alert ("passed 80% of..."). | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 15 | service | The live message `budget_alert` with `level: 80`. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 16 to 20 | repository | Level 100 follows in the same loop; its row is also new. | [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts) |
| 21 | service | The notification for the 100 per cent alert ("has reached..."). | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 22 | service | The live message with `level: 100`. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |

**What to notice:**

- Two alerts for one expense is correct: the person who sees the bell gets "passed 80%" and "reached" as two lines, and the order is always 80 first.
- The same function runs for any cause: an expense added, an edit, an import, a recurring bill, a changed limit.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) | `check_budget` |
| [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts) | `BudgetRepository.for_category`, `BudgetRepository.record_alert` |
| [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) | `ExpenseRepository.spent_by_category` |
| [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories) | `CategoryRepository.get` |
| [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships) | `WalletRepository.roles` |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | `BaseService.notify`, `BaseService.broadcast` |

**17. Opening a wallet page (websocket)**

Ravi's browser opens the wallet page and connects to `/ws/wallets/1?token=...`. A websocket cannot send an `Authorization` header from a browser, so the token travels in the address and the route checks it by hand.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1  wallet_updates(wallet_id=1, token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/api/ws.py:38]
 2    _check(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....', wallet_id=1)    [app/api/ws.py:13]
 3      read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      SQL  BEGIN
 5      SQL  SELECT users where id
 6      load_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:45]
 7        SQL  SELECT memberships where wallet_id, user_id
 8        SQL  SELECT wallets where id
 9  SQL  ROLLBACK
10    _listen(channel='wallet:1')    [app/api/ws.py:28]
11      ConnectionManager.connect(channel='wallet:1')    [app/core/realtime.py:14]
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | route | The route function starts, with the wallet id and the token from the query string. | [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints) |
| 2 | route | A helper that answers "is this token good, and is this person in this wallet?". It opens a short session of its own. | [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints) |
| 3 to 4 | core | The same token reading as everywhere (line 28 of `core/security.py`). | [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens) |
| 5 | database | The user is loaded. |  |
| 6 to 8 | core | The same membership check as the front door of a wallet route (chain 6 ("The front door of a wallet route", in [section 2](05%20call%20chains_1.md#2-login-and-the-jwt))). | [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller) |
| 9 | database | The short session of `_check` ends (the tracer shows this line one level higher than the code that caused it). |  |
| 10 | route | The socket is kept open. | [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints) |
| 11 | core | The socket is accepted and added to the channel `wallet:1`. | [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) |

**What to notice:**

- A bad token or a person who is not in the wallet makes `_check` return `None` and the route closes the socket with code **1008** ("policy violation"): the test `test_sockets_need_a_good_token_and_membership` checks all three cases.
- Nothing is sent by this chain. The messages of the other chains arrive later, from `ConnectionManager.to_wallet(wallet_id, message)`, which sends to every socket on `wallet:1`.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints) | `wallet_updates`, `_check`, `_listen` |
| [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens) | `read_access_token` |
| [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller) | `load_wallet_access` |
| [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) | `ConnectionManager.connect` |

**18. Opening the bell (websocket)**

Right after the login, every page opens a second socket, `/ws/me?token=...`, for the person's own notifications. This recording ends when the page closes it.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
1  my_updates(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/api/ws.py:47]
2    _check(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....', wallet_id=None)    [app/api/ws.py:13]
3      read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
4      SQL  BEGIN
5      SQL  SELECT users where id
6  SQL  ROLLBACK
7    _listen(channel='user:1')    [app/api/ws.py:28]
8      ConnectionManager.connect(channel='user:1')    [app/core/realtime.py:14]
9      ConnectionManager.disconnect(channel='user:1')    [app/core/realtime.py:19]
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | route | The route function starts with the token. | [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints) |
| 2 | route | The same helper, with no wallet id: only the token is checked. | [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints) |
| 3 to 4 | core | The token is read. | [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens) |
| 5 | database | The user is loaded. |  |
| 6 | database | The short session ends. |  |
| 7 | route | The socket is kept open on the channel `user:1`. | [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints) |
| 8 | core | The socket is accepted and added to `user:1`. | [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) |
| 9 | core | The page was closed: `WebSocketDisconnect` is raised inside `_listen`, and the manager forgets the socket (and removes the channel when nobody is left). | [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) |

**What to notice:**

- One person can have several open sockets (several tabs), and `to_user` sends to all of them.
- The server never reads what the browser sends (`receive_text` just waits). The only way to find out that the browser went away is the exception.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints) | `my_updates`, `_check`, `_listen` |
| [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens) | `read_access_token` |
| [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) | `ConnectionManager.connect`, `ConnectionManager.disconnect` |

**Tests that cover this topic** (the numbers are the HTTP requests made by the fixtures, then by the test body):

| Test (line) | Fixtures it asks for | HTTP requests: fixtures, test | What it checks |
|---|---|---|---|
| `test_alerts_fire_once_at_80_and_once_at_100` ([`backend/tests/test_budgets_and_live.py`](03%20code%20walkthrough_10.md#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets), line 17) | `api`, `flat` | 12, 10 | ₹1,000 limit: ₹850 crosses 80%, ₹1,050 crosses 100%, more spending sends nothing new |
| `test_a_new_month_can_alert_again` ([`backend/tests/test_budgets_and_live.py`](03%20code%20walkthrough_10.md#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets), line 36) | `api`, `flat` | 12, 4 | the once-only rule is per category per month |
| `test_dashboard` ([`backend/tests/test_budgets_and_live.py`](03%20code%20walkthrough_10.md#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets), line 47) | `api`, `flat` | 12, 9 | my balance, this month's budget bars, the five newest expenses |
| `test_live_messages_reach_people_with_the_wallet_open` ([`backend/tests/test_budgets_and_live.py`](03%20code%20walkthrough_10.md#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets), line 57) | `api`, `flat` | 12, 2 | after the commit, everyone on the wallet's socket hears about the expense and the alert |
| `test_sockets_need_a_good_token_and_membership` ([`backend/tests/test_budgets_and_live.py`](03%20code%20walkthrough_10.md#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets), line 69) | `api`, `flat` | 12, 2 | a bad token or a stranger is turned away with code 1008 |
| `test_viewers_can_listen` ([`backend/tests/test_budgets_and_live.py`](03%20code%20walkthrough_10.md#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets), line 79) | `api`, `flat` | 12, 5 | viewers can't change anything, but they see changes live |

**A test followed step by step: `test_live_messages_reach_people_with_the_wallet_open`**

The test proves the claim in the title of this topic: after the commit, **everyone** with the wallet open hears about the expense, and then about the alert, in that order.

**The code:** from [`backend/tests/test_budgets_and_live.py`](03%20code%20walkthrough_10.md#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets), lines 57 to 66:

```text
57  def test_live_messages_reach_people_with_the_wallet_open(api, flat):
58      """ after the commit, everyone on the wallet's socket hears about the expense and the alert """
59      api.put("ravi", f"{flat.url}/budgets/{flat.cat['Groceries']}", json={"limit_paise": 10000})
60      with api.client.websocket_connect(f"/ws/wallets/{flat.id}?token={api.tokens['priya']}") as wallet_socket, \
61           api.client.websocket_connect(f"/ws/me?token={api.tokens['priya']}") as bell:
62          expense = add_expense(api, flat, "ravi", 9000, "ravi", EVERYONE).json()
63          assert wallet_socket.receive_json() == {"type": "expense_added", "expense_id": expense["id"]}
64          assert wallet_socket.receive_json() == {"type": "budget_alert", "category": "Groceries", "percent": 90, "level": 80}
65          assert bell.receive_json()["kind"] == "expense_added"
66          assert bell.receive_json()["kind"] == "budget_alert"
```

**What each part does:**

- Line 59: Ravi sets a Groceries budget of 10000 paise (the "set budget" chain).
- Lines 60 and 61: the test client opens **two** websockets for Priya: the wallet socket (the "wallet socket" chain) and her bell socket (the "bell" chain). `with ... as` closes them at the end of the block, which is the `disconnect` of the bell chain.
- Line 62: Ravi adds an expense of 9000 paise, 90 per cent of the limit (the "add" chain, with the alert slice). The call returns after the COMMIT and the sends.
- Line 63: Priya's wallet socket receives `{"type": "expense_added", "expense_id": ...}` first.
- Line 64: then `{"type": "budget_alert", "category": "Groceries", "percent": 90, "level": 80}`.
- Lines 65 and 66: her bell socket receives a notification of kind `expense_added` and then one of kind `budget_alert`.

**The fixtures pytest set up for it, as pytest itself printed them** (`pytest -v --setup-show`; `S` is session scope, `F` is function scope; deeper indentation is the order of the dependency chain):

```text
        SETUP    F client
        SETUP    F api (fixtures used: client)
        SETUP    F flat (fixtures used: api)
        tests/test_budgets_and_live.py::test_live_messages_reach_people_with_the_wallet_open (fixtures used: api, client, database, flat) .
        TEARDOWN F flat
        TEARDOWN F api
        TEARDOWN F client
```

**The HTTP requests it caused, in order** (recorded from the same run: 12 by the fixtures before the test body started, then 2 by the test itself; websocket connections are not in this list):

```text
setup  POST /auth/register -> 201
setup  POST /auth/token -> 200
setup  POST /auth/register -> 201
setup  POST /auth/token -> 200
setup  POST /auth/register -> 201
setup  POST /auth/token -> 200
setup  POST /wallets -> 201
setup  POST /wallets/1/invites -> 201
setup  POST /invites/1/accept -> 204
setup  POST /wallets/1/invites -> 201
setup  POST /invites/2/accept -> 204
setup  GET /wallets/1/categories -> 200
test   PUT /wallets/1/budgets/2 -> 200
test   POST /wallets/1/expenses -> 201
```

**What to notice:**

- `receive_json()` takes the **next** message in line, so the order of the assertions is the order of the outbox: expense first, alert second. If the messages were sent before the COMMIT or in another order, this test would fail.
- Ravi's own bell would also ring for the alert (he is in the wallet), but not for his own expense: `announce_new_expense` notifies the **others** only.

### Connecting back

Doc 3 explains [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts), [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints), [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) and [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) line by line. The screens are button 22 ("Set (budget) button", in [section 13](04%20frontend%20to%20backend_4.md#13-screen-8-budgets-and-the-monthly-report)) and button 12 ("Add expense button", in [section 11](04%20frontend%20to%20backend_3.md#11-screen-6-the-expense-form)) in doc 4, and doc 4 section [section 4](04%20frontend%20to%20backend_1.md#4-the-live-update-loop) follows the live messages inside the browser. The calls that fire alerts are the add chain of [section 3](05%20call%20chains_1.md#3-adding-splitting-editing-and-deleting-an-expense) and the scheduler chain of [section 7](05%20call%20chains_3.md#7-recurring-bills-and-the-scheduler).

---
