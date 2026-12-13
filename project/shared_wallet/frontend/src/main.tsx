import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";

import { App } from "./App";
import { AuthProvider } from "./auth/AuthContext";
import "./styles.css";

// the frontend starts here: find <div id="root"> in index.html and draw the app inside it (react doc 07 section 4)
createRoot(document.getElementById("root")!).render(
  <StrictMode>
    {/* the router reads the browser's address bar (react doc 04 section 1) */}
    <BrowserRouter>
      <AuthProvider>
        <App />
      </AuthProvider>
    </BrowserRouter>
  </StrictMode>,
);
