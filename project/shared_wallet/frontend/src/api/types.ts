// the shapes the backend sends and accepts, one type per pydantic schema (react doc 01 section 4)

export type Role = "owner" | "member" | "viewer";
export type SplitType = "equal" | "exact" | "percent";

export interface User {
  id: number;
  username: string;
  display_name: string;
  email: string;
}

export interface Page<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}

export interface Wallet {
  id: number;
  name: string;
  description: string;
  archived: boolean;
  created_at: string;
  my_role: Role;
}

export interface WalletCard extends Wallet {
  my_balance_paise: number;
  member_count: number;
}

export interface Member {
  user_id: number;
  username: string;
  display_name: string;
  role: Role;
  balance_paise: number;
}

export interface Invite {
  id: number;
  wallet_id: number;
  wallet_name: string;
  user_id: number;
  username: string;
  invited_by_name: string;
  role: Role;
  status: string;
  created_at: string;
}

export interface Category {
  id: number;
  name: string;
  hidden: boolean;
}

// value is paise for an exact split, basis points (1% = 100) for percent, 0 for equal
export interface ShareIn {
  user_id: number;
  value: number;
}

export interface ExpenseIn {
  description: string;
  amount_paise: number;
  expense_date: string;
  category_id: number;
  paid_by_id: number;
  split_type: SplitType;
  shares: ShareIn[];
}

export interface Expense extends ExpenseIn {
  id: number;
  wallet_id: number;
  category_name: string;
  paid_by_name: string;
  shares: (ShareIn & { name: string; share_paise: number })[];
  created_by_id: number | null;
  recurring_bill_id: number | null;
  import_id: number | null;
  deleted: boolean;
  version: number;
  created_at: string;
}

export interface Balance {
  user_id: number;
  name: string;
  role: Role | null;
  balance_paise: number;
}

export interface Suggestion {
  from_user_id: number;
  from_name: string;
  to_user_id: number;
  to_name: string;
  amount_paise: number;
}

export interface SettlementIn {
  from_user_id: number;
  to_user_id: number;
  amount_paise: number;
  settled_on: string;
  note: string;
}

export interface Settlement extends SettlementIn {
  id: number;
  from_name: string;
  to_name: string;
  created_by_id: number;
  deleted: boolean;
  created_at: string;
}

export interface BudgetStatus {
  category_id: number;
  category_name: string;
  limit_paise: number;
  spent_paise: number;
  percent: number;
}

export interface Dashboard {
  month: string;
  today: string;
  my_balance_paise: number;
  budgets: BudgetStatus[];
  latest_expenses: Expense[];
}

export interface RecurringIn {
  description: string;
  amount_paise: number;
  category_id: number;
  paid_by_id: number;
  split_type: SplitType;
  shares: ShareIn[];
  frequency: "monthly" | "weekly";
  day: number;
  start_date?: string;
}

export interface RecurringBill extends RecurringIn {
  id: number;
  category_name: string;
  paid_by_name: string;
  next_due_date: string;
  status: "active" | "paused" | "stopped";
}

export interface ImportJob {
  id: number;
  filename: string;
  status: "pending" | "running" | "done" | "failed";
  total_rows: number;
  added: number;
  skipped: number;
  problems: { row: number; reason: string }[];
  uploaded_by_id: number;
  created_at: string;
  finished_at: string | null;
}

export interface Activity {
  id: number;
  actor_id: number | null;
  actor_name: string;
  action: string;
  entity_type: string;
  entity_id: number | null;
  summary: string;
  changes: Record<string, [unknown, unknown]>;
  created_at: string;
}

export interface Notification {
  id: number;
  wallet_id: number | null;
  kind: string;
  message: string;
  link: string;
  read: boolean;
  created_at: string;
}

export interface MonthlyReport {
  month: string;
  total_paise: number;
  expense_count: number;
  by_category: { category_id: number; name: string; spent_paise: number; limit_paise: number | null; percent: number | null }[];
  by_person: { user_id: number; name: string; paid_paise: number; share_paise: number; difference_paise: number }[];
}

// what the backend pushes over a websocket; "type" says which kind it is
export type LiveMessage =
  | { type: "expense_added" | "expense_updated" | "expense_deleted"; expense_id: number }
  | { type: "budget_alert"; category: string; percent: number; level: number }
  | { type: "import_progress"; import_id: number; row: number; total: number }
  | { type: "import_finished"; import_id: number; status: string; added?: number }
  | { type: "settlement_added" | "settlement_deleted"; settlement_id: number }
  | { type: "members_changed" | "categories_changed" | "budgets_changed" | "recurring_changed" | "wallet_updated" | "reconnected" }
  | { type: "notification"; kind: string; message: string };
