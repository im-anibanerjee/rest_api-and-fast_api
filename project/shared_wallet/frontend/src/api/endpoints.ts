import { query, request } from "./client";
import type {
  Activity, Balance, BudgetStatus, Category, Dashboard, Expense, ExpenseIn, ImportJob, Invite, Member, MonthlyReport,
  Notification, Page, RecurringBill, RecurringIn, Role, Settlement, SettlementIn, Suggestion, User, Wallet, WalletCard,
} from "./types";

// one function per backend endpoint, so pages never build urls themselves

export interface ExpenseFilters {
  date_from?: string;
  date_to?: string;
  category_id?: number;
  paid_by_id?: number;
  amount_min?: number;
  amount_max?: number;
  q?: string;
  include_deleted?: boolean;
}

const w = (walletId: number) => `/wallets/${walletId}`;

export const api = {
  // auth
  register: (data: { username: string; display_name: string; email: string; password: string }) =>
    request<User>("POST", "/auth/register", data),
  // the oauth2 password flow wants form fields, not json (fastapi doc 07)
  login: (username: string, password: string) =>
    request<{ access_token: string }>("POST", "/auth/token", new URLSearchParams({ username, password }), false),
  me: () => request<User>("GET", "/auth/me"),
  updateMe: (display_name: string) => request<User>("PATCH", "/auth/me", { display_name }),
  changePassword: (old_password: string, new_password: string) =>
    request<void>("POST", "/auth/me/password", { old_password, new_password }),

  // wallets
  myWallets: () => request<WalletCard[]>("GET", "/wallets"),
  createWallet: (name: string, description: string) => request<Wallet>("POST", "/wallets", { name, description }),
  wallet: (id: number) => request<Wallet>("GET", w(id)),
  updateWallet: (id: number, data: { name?: string; description?: string }) => request<Wallet>("PATCH", w(id), data),
  archiveWallet: (id: number, archived: boolean) => request<Wallet>("PUT", `${w(id)}/archive`, { archived }),
  dashboard: (id: number) => request<Dashboard>("GET", `${w(id)}/dashboard`),

  // members and invites
  members: (id: number) => request<Member[]>("GET", `${w(id)}/members`),
  changeRole: (id: number, userId: number, role: Role) => request<Member>("PATCH", `${w(id)}/members/${userId}`, { role }),
  removeMember: (id: number, userId: number) => request<void>("DELETE", `${w(id)}/members/${userId}`),
  leave: (id: number) => request<void>("POST", `${w(id)}/leave`),
  transferOwnership: (id: number, user_id: number) => request<void>("POST", `${w(id)}/transfer-ownership`, { user_id }),
  invite: (id: number, username: string, role: Role) => request<Invite>("POST", `${w(id)}/invites`, { username, role }),
  walletInvites: (id: number) => request<Invite[]>("GET", `${w(id)}/invites`),
  cancelInvite: (id: number, inviteId: number) => request<void>("DELETE", `${w(id)}/invites/${inviteId}`),
  myInvites: () => request<Invite[]>("GET", "/invites"),
  acceptInvite: (inviteId: number) => request<void>("POST", `/invites/${inviteId}/accept`),
  declineInvite: (inviteId: number) => request<void>("POST", `/invites/${inviteId}/decline`),

  // categories
  categories: (id: number) => request<Category[]>("GET", `${w(id)}/categories`),
  addCategory: (id: number, name: string) => request<Category>("POST", `${w(id)}/categories`, { name }),
  updateCategory: (id: number, categoryId: number, data: { name?: string; hidden?: boolean }) =>
    request<Category>("PATCH", `${w(id)}/categories/${categoryId}`, data),

  // expenses
  expenses: (id: number, filters: ExpenseFilters, page: number) =>
    request<Page<Expense>>("GET", `${w(id)}/expenses${query({ ...filters, page })}`),
  expense: (id: number, expenseId: number) => request<Expense>("GET", `${w(id)}/expenses/${expenseId}`),
  addExpense: (id: number, data: ExpenseIn) => request<Expense>("POST", `${w(id)}/expenses`, data),
  editExpense: (id: number, expenseId: number, data: ExpenseIn & { version: number }) =>
    request<Expense>("PUT", `${w(id)}/expenses/${expenseId}`, data),
  deleteExpense: (id: number, expenseId: number) => request<void>("DELETE", `${w(id)}/expenses/${expenseId}`),

  // balances and settle-ups
  balances: (id: number) => request<{ balances: Balance[]; suggestions: Suggestion[] }>("GET", `${w(id)}/balances`),
  settlements: (id: number) => request<Settlement[]>("GET", `${w(id)}/settlements`),
  recordPayment: (id: number, data: SettlementIn) => request<Settlement>("POST", `${w(id)}/settlements`, data),
  deletePayment: (id: number, settlementId: number) => request<void>("DELETE", `${w(id)}/settlements/${settlementId}`),

  // budgets and the monthly report
  budgets: (id: number, month?: string) => request<{ month: string; items: BudgetStatus[] }>("GET", `${w(id)}/budgets${query({ month })}`),
  setBudget: (id: number, categoryId: number, limit_paise: number) =>
    request<{ month: string; items: BudgetStatus[] }>("PUT", `${w(id)}/budgets/${categoryId}`, { limit_paise }),
  removeBudget: (id: number, categoryId: number) => request<void>("DELETE", `${w(id)}/budgets/${categoryId}`),
  monthlyReport: (id: number, month: string) => request<MonthlyReport>("GET", `${w(id)}/reports/monthly${query({ month })}`),

  // recurring bills
  recurring: (id: number) => request<RecurringBill[]>("GET", `${w(id)}/recurring`),
  addRecurring: (id: number, data: RecurringIn) => request<RecurringBill>("POST", `${w(id)}/recurring`, data),
  editRecurring: (id: number, billId: number, data: RecurringIn) => request<RecurringBill>("PUT", `${w(id)}/recurring/${billId}`, data),
  setRecurringStatus: (id: number, billId: number, status: RecurringBill["status"]) =>
    request<RecurringBill>("PATCH", `${w(id)}/recurring/${billId}/status`, { status }),

  // imports: the file travels as multipart form data (react doc 06 section 6)
  imports: (id: number) => request<ImportJob[]>("GET", `${w(id)}/imports`),
  uploadStatement: (id: number, file: File) => {
    const form = new FormData();
    form.append("file", file);
    return request<ImportJob>("POST", `${w(id)}/imports`, form);
  },

  // history and the bell
  activity: (id: number, filters: { actor_id?: number; action?: string }, page: number) =>
    request<Page<Activity>>("GET", `${w(id)}/activity${query({ ...filters, page })}`),
  notifications: () => request<{ items: Notification[]; unread: number }>("GET", "/notifications"),
  markRead: (notificationId: number) => request<void>("POST", `/notifications/${notificationId}/read`),
  markAllRead: () => request<void>("POST", "/notifications/read-all"),
};
