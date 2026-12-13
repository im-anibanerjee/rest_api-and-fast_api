// small date helpers; dates travel as "YYYY-MM-DD" text, like the backend's date fields

// today as "2027-01-15" in the browser's own time zone
export function todayText(): string {
  const now = new Date();
  return new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
}

// "2027-01" for the month of a "YYYY-MM-DD" text
export const monthOf = (day: string) => day.slice(0, 7);

// "2027-01-15T10:30:00Z" -> "15 Jan 2027, 4:00 pm" in the browser's time zone
export function formatDateTime(iso: string): string {
  return new Date(iso).toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "short" });
}

// "2027-01-15" -> "15 Jan 2027"
export function formatDate(day: string): string {
  return new Date(day + "T00:00:00").toLocaleDateString("en-IN", { dateStyle: "medium" });
}

export const WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
