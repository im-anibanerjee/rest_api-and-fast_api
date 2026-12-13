import { Navigate, Outlet, useLocation } from "react-router-dom";

import { useAuth } from "./AuthContext";

// a guard around every logged-in page: no user means go to log in, remembering this page (react doc 04 section 6)
export function RequireAuth() {
  const { user, checking, expired } = useAuth();
  const location = useLocation();
  if (checking) return <p className="page">Loading…</p>;
  // the one place that redirects to log in, so "from" is always the page you were really on
  if (user === null) return <Navigate to="/login" replace state={{ from: location.pathname, expired }} />;
  // Outlet draws whichever child route matched (react doc 04 section 3)
  return <Outlet />;
}
