import { createContext, useContext, useState, type ReactNode } from "react";

import { api } from "../api/endpoints";
import { useLoad } from "../hooks/useLoad";
import { useSocket } from "../hooks/useSocket";

interface Bell {
  unread: number;
  // goes up by one for every live notification, so pages that show notifications or invites reload
  version: number;
  refresh: () => void;
}

const BellContext = createContext<Bell | null>(null);

// the notification count in the top bar, kept live through /ws/me (doc 1 section 15)
export function BellProvider({ children }: { children: ReactNode }) {
  const [version, setVersion] = useState(0);
  const { data, reload } = useLoad(() => api.notifications(), [version]);
  useSocket("/ws/me", () => setVersion((v) => v + 1));
  return (
    <BellContext.Provider value={{ unread: data?.unread ?? 0, version, refresh: reload }}>{children}</BellContext.Provider>
  );
}

export function useBell(): Bell {
  const bell = useContext(BellContext);
  if (bell === null) throw new Error("useBell must be used inside <BellProvider>");
  return bell;
}
