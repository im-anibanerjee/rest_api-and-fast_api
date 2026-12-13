# Shared Wallet, doc 1 of 5: the app explained

This is the first of the five documents for the Shared Wallet project, the FastAPI phase's project. It describes **what the app does**, for anyone, in plain words: what it is for, who uses it, what each person is allowed to do, every screen, and every feature, with the rules for the tricky cases. It is also the project's **spec**: the code will be written to match it, and section 19 is the checklist for "done". Nothing here is code yet.

The other four documents come after the code: doc 2, the architecture and design (folder structure and flow diagrams); doc 3, every folder and file explained line by line; doc 4, how the frontend and backend connect, button by button; doc 5, the whole code as call chains. Words in **bold** and the money examples use one running story: Ani, Ravi and Priya share Flat 302, and Priya's sister Meera helps them keep track.

**Common questions about this doc, and where each one is answered:**

- What is the app, and what problem does it solve? → [section 1](#1-what-shared-wallet-is)
- What's the difference between an account and a wallet? → [section 2](#2-people-accounts-and-wallets)
- What can the owner, a member and a viewer each do? → [section 3](#3-roles-owner-member-and-viewer)
- What screens are there, and what's on each one? → [section 4](#4-the-screens)
- How do signing up and logging in work? → [section 5](#5-signing-up-and-logging-in)
- How do wallets, invites, leaving and handing over ownership work? → [section 6](#6-wallets-and-invites), [section 7](#7-categories)
- How is an expense added and split, and how does rounding work? → [section 8](#8-adding-an-expense-and-splitting-it)
- How are balances worked out, and how does settling up work? → [section 9](#9-balances-and-settling-up)
- How do budgets and alerts work? → [section 10](#10-budgets-and-alerts), [section 11](#11-live-updates)
- How do recurring bills and statement imports work? → [section 12](#12-recurring-bills), [section 13](#13-importing-a-bank-statement)
- Is anything ever deleted? What do notifications and reports show? → [section 14](#14-activity-history), [section 15](#15-notifications), [section 16](#16-reports-and-search)
- What happens in the tricky cases, and what is left out on purpose? → [section 17](#17-rules-for-tricky-situations), [section 18](#18-what-the-app-will-not-do)
- How will we know the project is finished? → [section 19](#19-how-well-know-its-done)

---

## 1. What Shared Wallet is

### Simple version

Shared Wallet is an app for people who **share money**: flatmates who split rent and bills, a couple running a house, friends on a trip. Everyone writes down what they spent. The app then:

- works out **who owes whom**, so nobody has to do the maths;
- keeps a **monthly budget** for each kind of spending (groceries, electricity, eating out) and warns everyone **before** it runs out;
- shows every change to **everyone at the same moment**, so the numbers on your screen are always the latest.

One group of people sharing money is called a **wallet**. You can be in several wallets at once: one for your flat, one for a trip, one with your family.

### Real-life example

You (Ani), Ravi and Priya share Flat 302.

- Ravi pays the ₹3,000 electricity bill and adds it, split between the three of you. The app now shows: Ani owes Ravi ₹1,000, Priya owes Ravi ₹1,000.
- Priya buys groceries for ₹1,200, split three ways. Now Ani owes Priya ₹400, and Ravi owes Priya ₹400.
- The groceries budget for the month is ₹6,000. When grocery spending reaches ₹4,800 (80%), all three of you see an alert on your screens straight away.
- At the end of the month you press "Settle up". The app shows the fewest payments that clear everything, you pay, you record it, and everyone is back to zero.

### Real-world use case

Apps like this are used by millions of people: flatmates, couples, travel groups, small clubs. For you, it's also a complete, realistic backend + frontend project. It uses every FastAPI topic from docs 01–11 plus a React frontend, and you can open it and explain it in an interview.

### Technical deep dive

Shared Wallet is three programs working together:

| Part | What it is | Built with |
| --- | --- | --- |
| The frontend | The screens you see and click, running in your browser | React + TypeScript |
| The backend | The program that stores data, checks rules and answers the frontend | FastAPI (Python) |
| The database | Where everything is saved | PostgreSQL, with tables managed by Alembic |

The frontend never touches the database. It asks the backend over HTTP (doc 01), for example `POST /wallets/1/expenses` with the expense as JSON. The backend checks who you are (a JWT, doc 07), checks the rules, saves to PostgreSQL, and answers. For live updates, the frontend also keeps a WebSocket open (doc 09).

### Connecting back

- **"Everyone writes down what they spent"** is the frontend sending each expense to the backend.
- **"The app works out who owes whom"** is the backend's rules (the service layer, [doc 06 section 5](../docs/06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#5-why-a-service-and-not-just-depends)).
- **"Everyone sees it at the same moment"** is the WebSocket push from doc 09.

---

## 2. People, accounts and wallets

### Simple version

Two things to keep apart:

- **An account** is *you*: your username, your name and your password. You make it once and use it to log in.
- **A wallet** is *a group you're in*. Each wallet has its own people, expenses, budgets and history. Nothing from one wallet is ever visible inside another.

One account can be in many wallets, and in each wallet you have a **role** ([section 3](#3-roles-owner-member-and-viewer)), which decides what you can do *there*. You might be the owner of "Flat 302" but only a viewer in "Office Lunch Club".

### Real-life example

A WhatsApp account and WhatsApp groups. You have one account (your number). You're in many groups. You're the admin of some groups and an ordinary member of others. A message in one group never appears in another.

### Real-world use case

This "one account, many groups, a role per group" design is used everywhere: Slack workspaces, GitHub organisations, Google Drive shared folders. It's one of the most common things a real backend has to model.

### Technical deep dive

- An account is a row in a `users` table. The password is stored only as a bcrypt hash ([doc 07 section 7](../docs/07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#7-storing-a-password-safely-hashing-not-encryption)).
- A wallet is a row in a `wallets` table.
- "Who is in which wallet, with which role" is a third table, `memberships`: one row per person per wallet, holding the role. This is a **many-to-many** relationship (many users, many wallets), the standard way databases model "people in groups".
- Every request about a wallet first checks that you have a membership row in it. If you don't, the answer is `404 Not Found`, not `403`, so a stranger can't even find out that the wallet exists ([doc 01 section 4](../docs/01%20fastapi%20http%20fundamentals.md#4-status-codes-what-they-actually-tell-the-caller) explains the codes).

### Connecting back

- **Your WhatsApp number** is your row in `users`; **a group** is a row in `wallets`; **"admin of this group"** is the role in your `memberships` row for that wallet.

---

## 3. Roles: owner, member and viewer

### Simple version

Inside each wallet, every person has exactly one role:

- **Owner** — the person in charge of the wallet. There is always exactly one owner.
- **Member** — an ordinary sharer: adds expenses, pays and gets paid back.
- **Viewer** — can look at everything, but can't change anything. For someone who only needs to watch, like a parent keeping an eye on a student's spending, or an accountant.

Only owners and members take part in money: only they can pay for things or have a share of an expense. A viewer never owes anything.

### Real-life example

Flat 302:

- **Ani** created the wallet, so Ani is the **owner**.
- **Ravi** and **Priya** were invited as **members**.
- **Meera**, Priya's elder sister, helps them keep track and was invited as a **viewer**. She sees all the numbers but can't add or change any.

### Real-world use case

Google Docs works the same way: owner, editor, viewer. Interviewers often ask "how did you handle permissions?", and this table is that answer.

### Technical deep dive

What each role can do (yes = allowed):

| Action | Owner | Member | Viewer |
| --- | --- | --- | --- |
| See the dashboard, expenses, balances, budgets, activity, reports | yes | yes | yes |
| Add an expense | yes | yes | |
| Edit or delete an expense **they added** | yes | yes | |
| Edit or delete **anyone's** expense | yes | | |
| Record a settle-up payment they're part of | yes | yes | |
| Record a settle-up payment between any two people | yes | | |
| Import a bank statement | yes | yes | |
| Set or change budgets | yes | | |
| Add, change or stop recurring bills | yes | | |
| Add, rename or hide categories | yes | | |
| Invite people, change roles, remove people | yes | | |
| Hand the owner role to someone else | yes | | |
| Leave the wallet (when their balance is zero) | after handing over ownership | yes | yes |
| Archive the wallet (make it read-only for everyone) | yes | | |

In the backend each row of this table is one check in the service layer, for example "if your role isn't owner, raise `PermissionDenied`". A handler turns that into `403 Forbidden` ([doc 08 section 3](../docs/08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md#3-how-the-exception-handler-is-registered-and-how-it-turns-the-exception-into-an-http-response)). The frontend also hides buttons you can't use, but the backend check is the real protection: someone could call the API directly without the screen.

### Connecting back

- **Meera can look but not touch** is the viewer row, where only the first line is ticked.
- **The backend check is the real protection** is like a bank teller checking your ID even if you somehow got past the door.

---

## 4. The screens

### Simple version

The app has 14 screens. You log in, see your wallets, open one, and inside a wallet there are tabs: expenses, balances, budgets, recurring bills, import, members and activity. A bell at the top shows your notifications from anywhere in the app.

### Real-life example

A bank's mobile app: log in, see your accounts, tap one, and inside it there are tabs for transactions, statements, payees and settings.

### Real-world use case

Drawing the screen map before writing code is standard practice. It tells the backend developer exactly which API calls the screens will need.

### Technical deep dive — the map, and every screen

![Shared Wallet, every screen and how you move between them: 2. Register leads to 1. Log in once the account is made; 1. Log in leads to 3. My wallets (with invites waiting) once logged in; from 3. My wallets you can go up to 14. Profile, or to 13. Notifications (the bell, in the top bar on any screen), or open a wallet into 4. Wallet dashboard; from the dashboard's tabs, green arrows lead to 5. Expenses list, 6. Add / edit expense, 7. Balances & settle up, 8. Budgets, 9. Recurring bills, 10. Import a statement, 11. Members and 12. Activity; a small curved arrow from 5. Expenses list to 6. Add / edit expense is labelled "edit an expense"; the note at the bottom says everyone in a wallet can open every tab, what each person can change on it depends on their role (owner, member or viewer), and a viewer can look at everything but never sees the buttons that change anything](../diagrams/wallet_screen_map.png)

**How to read this diagram:**

- **Each box is one screen**; the number is the screen number used in the list below.
- **The grey boxes on the left are before you're inside the app** (register, log in). The purple box is your home screen: all your wallets.
- **Arrows show how you move**: register → log in → my wallets → open a wallet → the dashboard. The labels on the arrows say what makes you move ("logged in", "open a wallet").
- **The green arrows fan out from the dashboard to its tabs**: the eight blue boxes along the bottom are the tabs of one wallet.
- **Profile and the bell** (top) can be reached from anywhere through the top bar.
- **The note at the bottom** is the most important rule: every tab is visible to everyone in the wallet; your role only changes which buttons you get.

What's on each screen:

| # | Screen | What you see | What you can do |
| --- | --- | --- | --- |
| 1 | Log in | Username and password boxes | Log in; go to Register |
| 2 | Register | Username, display name, email, password | Create your account |
| 3 | My wallets | A card per wallet: its name, your role, "you owe ₹X" or "you are owed ₹X"; a list of invites waiting for you | Open a wallet; create a new wallet; accept or decline an invite |
| 4 | Wallet dashboard | Your balance in this wallet; budget bars for this month; the latest expenses; an alert banner when a budget passes 80% or 100% | Jump to any tab; "Add expense" button |
| 5 | Expenses | All expenses, newest first, 20 per page; filters for dates, category, who paid, amount and text | Search and filter; open one to edit or delete |
| 6 | Add / edit expense | Amount, description, date, category, who paid, how to split (equally, exact amounts or percentages) and between whom | Save; the split is checked before saving |
| 7 | Balances & settle up | Each person's balance; "who should pay whom" with the fewest payments; past settle-ups | Record a payment ("Priya paid Ravi ₹1,000") |
| 8 | Budgets | Each category's limit for the month, spent so far, % used | Owner: set, change or remove a limit |
| 9 | Recurring bills | Bills added automatically (rent, internet…) and when each is next due | Owner: add, edit, pause or stop one |
| 10 | Import a statement | An upload box; past imports with their results | Upload a CSV or Excel file and watch its progress live |
| 11 | Members | Everyone in the wallet with their role and balance; invites still pending | Owner: invite, change roles, remove, hand over ownership; anyone: leave |
| 12 | Activity | A timeline of every change: who did what, when, with old and new values | Read only, for everyone |
| 13 | Notifications | Your alerts across all wallets; unread ones highlighted | Open one; mark as read |
| 14 | Profile | Your username, display name, email | Change display name or password |

### Connecting back

- **The bank app's accounts list** is screen 3; **tapping an account** is screen 4; **its tabs** are screens 5–12.

---

## 5. Signing up and logging in

### Simple version

You create an account once (username, display name, email, password), then log in with your username and password. While you're logged in, the app remembers you. After a while it asks you to log in again, for safety.

### Real-life example

A gym membership card. You sign up once at the desk. After that you show your card at the door and walk in. The card has an expiry date, after which you renew it.

### Real-world use case

Every app with private data has this. It's the most-asked interview topic for backends: how do you store passwords, and how does the app remember who you are?

### Technical deep dive

- **Register** (`POST /auth/register`): username 3–30 characters (letters, numbers, `_`), unique; a valid email address, unique; password at least 8 characters. The password is saved only as a bcrypt hash.
- **Log in** (`POST /auth/token`): the OAuth2 password flow from doc 07. A right username and password gives back a JWT that lasts 60 minutes. A wrong one always gets the same answer, "Incorrect username or password", so nobody can find out which usernames exist.
- **Remembering you**: the frontend keeps the token and sends it on every request as `Authorization: Bearer <token>` ([doc 07 section 6](../docs/07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#6-the-authorization-header-how-the-token-travels)). When it expires, the backend answers `401 Token has expired` and the frontend sends you back to the log-in screen.
- **Profile**: change your display name; change your password (you must type the old one first).

| Rule | Why |
| --- | --- |
| Passwords are never stored or shown, only their hash | A leaked database doesn't leak passwords |
| Same error for "no such user" and "wrong password" | Doesn't reveal which usernames exist |
| Tokens expire after 60 minutes | A stolen token stops working soon |

### Connecting back

- **Showing your card at the door** is sending the token with each request; **the card's expiry date** is the token's 60-minute life.

---

## 6. Wallets and invites

### Simple version

Anyone can create a wallet and becomes its owner. The owner invites people by username and chooses their role. The invited person sees the invite on their "My wallets" screen and accepts or declines it. Nobody is ever added to a wallet without saying yes.

### Real-life example

Creating a WhatsApp group and adding people, except here people must accept first, like a LinkedIn connection request.

### Real-world use case

Invites with accept or decline are how Slack, Google Drive and GitHub handle adding people to shared spaces.

### Technical deep dive

- **Create a wallet**: a name (1–50 characters) and an optional description. You become its owner. It starts with these categories: Rent, Groceries, Electricity, Internet, Eating out, Travel, Shopping, Other.
- **Invite**: the owner enters a username and a role (member or viewer). The invite is "pending" until the person answers. Only one pending invite per person per wallet.
- **Accept / decline**: accepting adds the person with that role; declining just removes the invite. The owner can cancel a pending invite.
- **Change a role**: the owner can switch anyone between member and viewer. A member can only become a viewer when their balance is zero, because viewers can't owe or be owed.
- **Remove someone**: owner only, and only when that person's balance is zero.
- **Leave**: anyone except the owner, when their own balance is zero.
- **Hand over ownership**: the owner picks a member, who becomes the owner; the old owner becomes a member. This is the only way an owner can leave.
- **Archive**: the owner can archive a wallet. It stays visible to everyone but nothing in it can change any more. This is for a finished trip, for example.

### Connecting back

- **The LinkedIn-style request** is the pending invite; **"leave only when your balance is zero"** stops someone walking away from a debt.

---

## 7. Categories

### Simple version

Every expense has a category, like Groceries or Rent. Categories make budgets and reports possible: "how much did we spend on groceries this month?"

### Real-life example

Labelled envelopes for household cash: one for rent, one for groceries, one for bills.

### Real-world use case

Every budgeting and banking app sorts spending into categories.

### Technical deep dive

- Each wallet has its own categories (the eight defaults from [section 6](#6-wallets-and-invites), plus any the owner adds).
- The owner can add (name 1–30 characters, unique in the wallet), rename, or hide one. A hidden category can't be picked for new expenses, but old expenses keep it, so history never changes.

### Connecting back

- **An envelope** is a category; **hiding it** is putting the envelope away without throwing away what's already in it.

---

## 8. Adding an expense and splitting it

### Simple version

When someone pays for something shared, they add an expense: how much, what for, which category, who paid, and how it's split. The split says each person's share, and that's what the app uses to work out who owes whom.

There are three ways to split:

- **Equally** — the amount divided evenly between the people you pick.
- **Exact amounts** — you type each person's share; they must add up to the total.
- **Percentages** — you type each person's percentage; they must add up to 100%.

### Real-life example

Dinner costs ₹900 and Ravi pays.

- **Equally** between Ani, Ravi and Priya: ₹300 each. Ravi paid ₹900 and his own share is ₹300, so Ani and Priya each owe Ravi ₹300.
- **Exact amounts**: Ani had a small meal (₹200), Ravi ₹350, Priya ₹350. Total ₹900, so it's accepted.
- **Percentages**: Ani 20%, Ravi 40%, Priya 40% → ₹180, ₹360, ₹360.

### Real-world use case

Splitting bills fairly is the main reason people use expense-sharing apps. The tricky part, which interviewers like, is **rounding**: ₹100 split three ways is ₹33.33 each, which only adds up to ₹99.99.

### Technical deep dive

| Field | Rule |
| --- | --- |
| Amount | More than ₹0, at most ₹10,00,000, up to 2 decimal places |
| Description | 1–100 characters |
| Date | Any date up to today; it decides which month's budget the expense counts towards |
| Category | One of the wallet's visible categories |
| Paid by | An owner or member of the wallet |
| Split between | At least one owner or member (the payer doesn't have to be one of them) |

- **Rounding rule**: money is stored as whole **paise** (₹100 = 10,000 paise), never as decimals, because decimal numbers in computers can be slightly off (0.1 + 0.2 is not exactly 0.3). If an equal or percentage split doesn't divide exactly, the leftover paise go to the person who paid, if they're in the split, otherwise to the first person in the split. So ₹100 ÷ 3, paid by Ravi, gives Ravi ₹33.34 and the others ₹33.33.
- **Checks before saving**: exact amounts must add up to the total to the paisa; percentages must add up to 100. A wrong split is refused with a clear message (`422`, doc 02).
- **Edit**: changes the expense and its split together; balances update immediately.
- **Delete**: the expense stops counting in balances, budgets and reports, but it stays in the activity history, marked as deleted. Nothing is ever truly wiped ([section 14](#14-activity-history)).
- **Who can**: see [section 3](#3-roles-owner-member-and-viewer). Members can edit or delete only what they added; the owner can edit or delete anything.

### Connecting back

- **₹900 dinner, ₹300 each** is the "equally" split; **the extra paisa going to the payer** is the rounding rule that makes the shares always add up exactly.

---

## 9. Balances and settling up

### Simple version

Your **balance** in a wallet is one number: how much you're owed, or how much you owe, after every expense and every payment.

- A **positive** balance (green): others owe you.
- A **negative** balance (red): you owe others.
- **Zero**: you're even.

All the balances in a wallet always add up to zero: every rupee someone owes, someone else is owed. **Settling up** is paying back. You record a payment ("Ani paid Ravi ₹1,000") and both balances move.

The app also suggests **the fewest payments that clear everything**, so a group doesn't send money in circles.

### Real-life example

From [section 1](#1-what-shared-wallet-is): Ravi paid ₹3,000 (electricity, split three ways), and Priya paid ₹1,200 (groceries, split three ways).

| Person | Paid | Their shares | Balance |
| --- | --- | --- | --- |
| Ani | ₹0 | ₹1,000 + ₹400 = ₹1,400 | −₹1,400 (owes) |
| Ravi | ₹3,000 | ₹1,000 + ₹400 = ₹1,400 | +₹1,600 (is owed) |
| Priya | ₹1,200 | ₹1,000 + ₹400 = ₹1,400 | −₹200 (owes) |

−1,400 + 1,600 − 200 = 0, as it must. Suggested payments: Ani pays Ravi ₹1,400, Priya pays Ravi ₹200. Two payments, and everyone is at zero.

### Real-world use case

The "fewest payments" idea is a classic small algorithm (a greedy method: the person who owes the most pays the person owed the most, and repeat). It's the kind of thing interviewers ask you to explain.

### Technical deep dive

- **Balance** = (everything you paid) − (all your shares) + (payments you received) − (payments you made). It's always worked out from the saved expenses and payments, never typed in by hand, so it can't drift.
- **Recording a payment**: from, to, amount, date, optional note. Both people must be owners or members. A member can record a payment they're part of; the owner can record any.
- **Suggestions**: repeatedly match the person who owes the most with the person owed the most, for as much as possible. This gives at most (number of people − 1) payments.
- A payment can be deleted (by whoever recorded it, or the owner); like expenses, it stays in the history marked deleted.

### Connecting back

- **The red and green numbers** are the balances; **"two payments and everyone is at zero"** is the suggestion algorithm; **"all balances add up to zero"** is the check that proves the maths is right.

---

## 10. Budgets and alerts

### Simple version

The owner can set a **monthly limit** for any category ("Groceries: ₹6,000 a month"). The app shows how much of it is used. When spending in that category reaches **80%**, everyone gets a warning; at **100%**, everyone gets a "budget reached" alert. Each month starts fresh.

### Real-life example

A fuel gauge with a warning light. At 80% used, the light comes on ("getting low"); at 100%, it flashes ("empty"). At the start of the month the tank is full again.

### Real-world use case

Budget alerts are the most-loved feature of personal-finance apps, because a warning *before* overspending is more useful than a report after it.

### Technical deep dive

- A budget is a category, an amount per month, and the wallet. One budget per category.
- **Spent** = the total of non-deleted expenses in that category whose **date** is in the current calendar month.
- **Alerts**: after every new or edited expense, the app recalculates that category. The first time in a month that spending crosses 80% sends a warning, and the first time it crosses 100% sends a "reached" alert. Each alert is sent **once per category per month**, so nobody gets the same alert ten times.
- **Who receives them**: everyone in the wallet, as a live banner if they have the wallet open ([section 11](#11-live-updates)) and as a notification ([section 15](#15-notifications)).
- Changing a budget mid-month recalculates the percentage immediately, but alerts already sent that month aren't sent again.

### Connecting back

- **The warning light at 80%** is the warning alert; **"once per month"** is the light coming on once, not flickering; **the full tank on the 1st** is the new calendar month.

---

## 11. Live updates

### Simple version

If you have a wallet open and someone else adds an expense, records a payment, or a budget alert fires, **your screen updates by itself**. No refresh button needed.

### Real-life example

A cricket score app: the score changes on your phone the moment a run is scored, without you pulling down to refresh.

### Real-world use case

Live updates are what make shared apps feel trustworthy. You're never looking at old numbers while arguing about who owes what.

### Technical deep dive

- When you open a wallet, the frontend opens a WebSocket to `/ws/wallets/{wallet_id}`, sending your token so the backend knows who you are and checks you're in that wallet (doc 09).
- The backend keeps one connection manager: wallet → open connections ([doc 09 section 5](../docs/09%20fastapi%20websockets_2.md#5-watchers-connections-and-the-manager)).
- After something changes and is **committed** to the database ([doc 09 section 10](../docs/09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit)), the backend sends a small message to everyone watching that wallet, for example `{"type": "expense_added", "expense_id": 42}` or `{"type": "budget_alert", "category": "Groceries", "percent": 82}`. The frontend then refreshes the affected part of the screen.
- If the connection drops (Wi-Fi blip), the frontend reconnects by itself and reloads the dashboard.

### Connecting back

- **The score changing by itself** is the WebSocket message; **"only after it's saved"** is commit-then-broadcast, so nobody sees a change that didn't happen.

---

## 12. Recurring bills

### Simple version

Some bills come every month: rent, internet, a streaming subscription. The owner sets them up once ("Rent, ₹30,000, paid by Ani, split equally, on the 1st of every month") and the app adds the expense automatically each time it's due.

### Real-life example

A standing instruction at your bank: "pay the landlord ₹30,000 on the 1st of every month". You set it once and it just happens.

### Real-world use case

Subscriptions, salaries, EMIs and rent are all "recurring" in real systems, run by **scheduled jobs**, which is the third kind of "later" work from [doc 08 section 5](../docs/08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#5-middleware-background-tasks-and-scheduled-jobs-three-different-things).

### Technical deep dive

- A recurring bill has everything an expense has (amount, description, category, who pays, the split) plus **how often**: monthly on day N (1–28, so it exists in every month), or weekly on a weekday.
- A **scheduled job** inside the backend checks once an hour for bills that are due and not yet added, and adds each as a normal expense, recorded in the activity history as "added by recurring bill: Rent".
- **Never twice**: each run is remembered, so a bill due on 1 March is added exactly once, even if the check runs many times that day or the server restarts. If the server was off on the due day, the bill is added at the next check.
- The owner can pause, resume, edit or stop a recurring bill. Changes apply from the next due date; already-added expenses aren't touched.
- Recurring bills count towards budgets and can trigger alerts like any expense.

### Connecting back

- **The bank's standing instruction** is the recurring bill; **"pay on the 1st"** is the scheduled job; **"never twice"** is the remembered last run.

---

## 13. Importing a bank statement

### Simple version

Instead of typing many expenses one by one, an owner or member can **upload a file** from their bank (CSV or Excel). The app reads each row and adds it as an expense paid by the person who uploaded it, split equally between all owners and members. A progress bar shows how it's going, and at the end you see what was added and what was skipped, and why.

### Real-life example

Handing a pile of receipts to someone who types them in for you, and gets back to you with "added 46, 2 were unreadable, 2 were already there".

### Real-world use case

Statement import is a standard feature in finance apps, and the bridge to your next phase (Pandas, ETL and Excel files). It also shows a **background task** doing slow work without making you wait.

### Technical deep dive

- **File**: `.csv` or `.xlsx`, at most 1 MB and 1,000 rows. Required columns: `date`, `description`, `amount`. Optional: `category` (matched by name; if missing or unknown, it becomes "Other").
- **Each row** becomes an expense: paid by the uploader, split equally between all current owners and members.
- **Skipped rows**, each with a reason shown at the end: unreadable date, amount not a positive number, empty description, or a **duplicate** (an expense with the same date, amount and description already exists in the wallet). So uploading the same file twice adds nothing the second time.
- **How it runs**: the upload is saved and answered immediately ("import started"), then processed as a **background task** ([doc 08 section 9](../docs/08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#9-background-tasks-work-that-happens-after-the-response-is-already-gone)). Progress messages go over the wallet's WebSocket ("row 40 of 120"). At the end, the uploader gets a notification with the summary, and budgets are rechecked once.
- Every imported expense is a normal expense afterwards: editable, deletable, in the activity history.

### Connecting back

- **The pile of receipts** is the file; **"I'll get back to you"** is the background task answering at once and working afterwards; **"2 were already there"** is the duplicate check.

---

## 14. Activity history

### Simple version

Every change in a wallet is written down and **never erased**: who did it, when, and what changed. Deleting an expense doesn't wipe it; it marks it as deleted and the history shows it. So if someone asks "who changed the electricity bill?", there's always an answer.

### Real-life example

A bank passbook: every entry stays forever. A mistake isn't erased, it's corrected with a new entry, and both are visible.

### Real-world use case

Audit trails are required in finance, healthcare and government software. Your work project NPR uses exactly this "append-only, nothing overwritten" idea.

### Technical deep dive

- Every add, edit, delete and payment, every role change and invite, every budget and recurring-bill change, and every import writes one **activity entry**: when, who, what kind of change, what it was about, and for edits the **old and new values** ("amount: ₹900 → ₹950").
- Activity entries can't be edited or deleted by anyone, not even the owner. This is called **append-only**.
- The Activity screen shows them newest first, 30 per page, filterable by person and by kind of change.

### Connecting back

- **The passbook that never erases** is the append-only activity table; **"corrected with a new entry"** is an edit writing a new entry with old and new values.

---

## 15. Notifications

### Simple version

The bell at the top shows things that need your attention, from all your wallets: an invite, a budget alert, someone adding an expense that includes you, someone recording a payment to or from you, a finished import, or a recurring bill being added. Unread ones are highlighted, with a count on the bell.

### Real-life example

The notification list on your phone: one place for everything, tap to open, and it's marked as read.

### Real-world use case

Every multi-user app has an in-app notification centre. It's also where a real app would later add email or phone notifications.

### Technical deep dive

- A notification has: who it's for, which wallet, the kind, a short message, a link to the related screen, and read or unread.
- Created by the same events as [sections 6](#6-wallets-and-invites), 8, 9, 10, 12 and 13. If you have the app open, the bell updates live.
- "Mark as read" for one, or "mark all as read". Notifications older than 90 days are cleaned up by the scheduled job.

### Connecting back

- **Your phone's notification list** is the bell; **the red count** is the number of unread rows.

---

## 16. Reports and search

### Simple version

For each month, a **report** shows: total spent, spending by category compared with its budget, and for each person, how much they paid versus their share. On the Expenses screen you can **search and filter** to find anything quickly.

### Real-life example

The monthly statement from your bank, plus the search box in its app.

### Real-world use case

Reports and filters are where SQL skills show up in a backend: grouping, totals and filtering all happen in the database, not in Python (doc 04's practice answers show why).

### Technical deep dive

- **Monthly report** (`GET /wallets/{id}/reports/monthly?month=2027-01`): totals by category (with budget and % used), totals by person (paid, share, difference), and the number of expenses. Computed with SQL `GROUP BY` and `SUM`.
- **Filters on the expense list**: date from/to, category, who paid, amount from/to, text in the description; sorted newest first; 20 per page ([doc 03 section 4](../docs/03%20fastapi%20routers%20and%20dependency%20injection.md#4-classes-as-dependencies--pagination)'s `Pagination` idea).
- Deleted expenses are left out unless "show deleted" is ticked.

### Connecting back

- **The monthly statement** is the report; **the search box** is the filters, done by the database.

---

## 17. Rules for tricky situations

### Simple version

Real people do unexpected things. These are the decisions for the tricky cases, so the app always behaves the same way.

### Real-life example

A board game's rulebook has a "special cases" page for when two rules seem to clash.

### Real-world use case

Writing edge cases down before coding is what stops arguments later ("but I thought…"), and interviewers love asking "what happens if…".

### Technical deep dive

| Situation | What happens |
| --- | --- |
| Two people edit the same expense at the same moment | The second save is refused with "this expense was changed by someone else, reload it" (each expense has a version number) |
| A member with a non-zero balance tries to leave, or is removed | Refused: "settle up first" |
| The owner tries to leave | Refused: hand over ownership first |
| Someone not in the wallet asks for it by its number | `404`, as if it doesn't exist |
| A viewer calls the API directly to add an expense | `403`, even though the screen never showed the button |
| An expense is in a hidden category | It stays as it is; the category just can't be picked for new expenses |
| A person in an old expense's split later leaves the wallet | Only possible at a zero balance, so old expenses stay correct; their name stays in the history |
| The same statement is imported twice | The second import adds nothing; every row is reported as a duplicate |
| A recurring bill's payer is no longer a member | The bill is paused automatically and the owner gets a notification |
| An archived wallet gets any change | Refused: "this wallet is archived" |
| A token expires while you're on a screen | The next action gets `401`; the app takes you to log in, then back to where you were |

### Connecting back

- **The rulebook's special-cases page** is this table. Each row becomes one check in the code and at least one test.

---

## 18. What the app will not do

### Simple version

To keep the project focused, these are **left out on purpose**. Each could be added later.

### Real-life example

A restaurant with a short menu does every dish well. Adding everything at once makes nothing good.

### Real-world use case

Every real project spec has an "out of scope" list. It's how teams agree on what "done" means.

### Technical deep dive

- No real money moves: no UPI, cards or bank connections. "Settle up" only *records* a payment made outside the app.
- One currency: Indian rupees (₹) only.
- No email or SMS: notifications are inside the app only.
- No "forgot password" by email; no logging in with Google or Microsoft.
- No photos of receipts.
- No mobile app: a website that also works on a phone browser.
- One server process: the live updates are designed for one backend process (doc 09's note on Redis explains what more would need).

### Connecting back

- **The short menu** is the feature list in [sections 5](#5-signing-up-and-logging-in)–16; **everything else** is on this list, not forgotten.

---

## 19. How we'll know it's done

### Simple version

The project is finished when every item below works and has been shown working for real.

### Real-life example

A house inspection checklist: every tap runs, every switch works, every door locks, and each is ticked by actually trying it.

### Real-world use case

"Acceptance criteria" are how real teams decide a feature is finished. Each one usually becomes an automated test.

### Technical deep dive

**Features**

- Register, log in, token expiry, profile and password change work as in [section 5](#5-signing-up-and-logging-in).
- Wallets, invites, roles, leaving, removing, handing over ownership and archiving follow [sections 3 and 6](#3-roles-owner-member-and-viewer), including every refusal in [section 17](#17-rules-for-tricky-situations).
- All three split types work, including the rounding rule, and wrong splits are refused.
- Balances always add up to zero, and the settle-up suggestions clear every balance.
- Budget alerts fire once at 80% and once at 100% per category per month, live and as notifications.
- Recurring bills are added on time, never twice, and catch up after the server was off.
- CSV and Excel import with live progress, duplicates and bad rows reported, and nothing added twice.
- Every change appears in the activity history; nothing can be edited there.
- The monthly report and all expense filters give the right numbers.

**Engineering**

- Backend: FastAPI, routers → services → repositories → domain (doc 06); async SQLAlchemy with PostgreSQL; every table created by Alembic migrations; settings from the environment (doc 10); JWT auth (doc 07); custom exceptions with handlers; request-id and timing middleware; CORS for the frontend (doc 11); background tasks; a scheduled job; WebSockets.
- Frontend: React + TypeScript, all 14 screens from [section 4](#4-the-screens), buttons hidden by role, live updates, automatic reconnect.
- Tests: a pytest suite covering every rule in [sections 3](#3-roles-owner-member-and-viewer)–17, run against a separate test database, all passing.
- Docs: the five project docs (this one and docs 2–5) and the React reference docs.

### Connecting back

- **The inspection checklist** is this section. When everything here is ticked, the project is done.

---

## 20. Words used in this doc

| Word | Meaning here |
| --- | --- |
| Account | You: your username, name and password |
| Wallet | One group sharing money, with its own people, expenses and budgets |
| Owner / member / viewer | Your role inside one wallet ([section 3](#3-roles-owner-member-and-viewer)) |
| Expense | One thing someone paid for, with how it's split |
| Split / share | How an expense is divided, and each person's part of it |
| Balance | How much you're owed (+) or owe (−) in a wallet |
| Settle up | Recording that someone paid someone back |
| Budget | A monthly limit for one category |
| Recurring bill | An expense the app adds automatically on a schedule |
| Import | Adding many expenses at once from a bank file |
| Activity | The permanent history of every change |
| Notification | A message for you, shown under the bell |
| Paise | ₹1 = 100 paise; money is stored in paise so it always adds up exactly |
