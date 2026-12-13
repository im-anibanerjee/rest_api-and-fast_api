import { useEffect, useRef } from "react";

import { WS_URL, getToken } from "../api/client";
import type { LiveMessage } from "../api/types";

// opens a websocket to path, calls onMessage for every message, and reconnects after a drop (react doc 06 section 5)
export function useSocket(path: string | null, onMessage: (message: LiveMessage) => void) {
  // a ref keeps the newest onMessage without reopening the socket on every render (react doc 05 section 5)
  const handler = useRef(onMessage);
  handler.current = onMessage;

  useEffect(() => {
    if (path === null) return;
    let socket: WebSocket | null = null;
    let retry: number | undefined;
    let closedByUs = false;
    let firstConnect = true;

    const connect = () => {
      // browsers can't add an Authorization header to a websocket, so the token goes in the url (doc 1 section 11)
      socket = new WebSocket(`${WS_URL}${path}?token=${getToken() ?? ""}`);
      socket.onopen = () => {
        // after a reconnect, things may have changed while we were away, so pages reload
        if (!firstConnect) handler.current({ type: "reconnected" });
        firstConnect = false;
      };
      socket.onmessage = (event) => handler.current(JSON.parse(event.data) as LiveMessage);
      socket.onclose = () => {
        if (!closedByUs) retry = window.setTimeout(connect, 2000);
      };
    };
    connect();

    // cleanup when the page closes or path changes: stop retrying and close (react doc 03 section 3)
    return () => {
      closedByUs = true;
      window.clearTimeout(retry);
      // in development react runs every effect twice on purpose; a socket still connecting is closed once it opens
      if (socket?.readyState === WebSocket.CONNECTING) socket.onopen = () => socket?.close();
      else socket?.close();
    };
  }, [path]);
}
