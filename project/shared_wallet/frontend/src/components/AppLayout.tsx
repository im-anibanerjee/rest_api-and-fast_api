import { Link, NavLink, Outlet } from "react-router-dom";

import { BellProvider, useBell } from "../auth/BellContext";
import { useAuth } from "../auth/AuthContext";

// the top bar on every logged-in screen: home, the bell, profile and log out (doc 1 section 4)
function TopBar() {
  const { user, logout } = useAuth();
  const { unread } = useBell();
  return (
    <header className="topbar">
      {/* Link changes the page without reloading the browser (react doc 04 section 5) */}
      <Link to="/" className="brand">Shared Wallet</Link>
      <nav>
        <NavLink to="/notifications" className="bell">
          Notifications{unread > 0 && <span className="badge">{unread}</span>}
        </NavLink>
        <NavLink to="/profile">{user?.display_name}</NavLink>
        <button className="link" onClick={logout}>Log out</button>
      </nav>
    </header>
  );
}

// the frame around every logged-in page; the page itself appears where <Outlet /> is (react doc 04 section 3)
export function AppLayout() {
  return (
    <BellProvider>
      <TopBar />
      <main className="page">
        <Outlet />
      </main>
    </BellProvider>
  );
}
