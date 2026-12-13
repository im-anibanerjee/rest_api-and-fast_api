import type { Role } from "../api/types";

// the frontend hides buttons by role; the backend still checks every request (doc 1 section 3)

export const isOwner = (role: Role) => role === "owner";

// owners and members can pay, owe and add expenses; viewers only look
export const canHandleMoney = (role: Role) => role === "owner" || role === "member";
