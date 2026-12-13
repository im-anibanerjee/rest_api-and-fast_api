import logging

from fastapi import WebSocket

log = logging.getLogger("shared_wallet")


class ConnectionManager:
    """ remembers who is listening on which channel: "wallet:3" for a wallet screen, "user:7" for one person's bell """

    def __init__(self) -> None:
        self.channels: dict[str, set[WebSocket]] = {}

    async def connect(self, channel: str, websocket: WebSocket) -> None:
        """ accepts the socket and adds it to the channel """
        await websocket.accept()
        self.channels.setdefault(channel, set()).add(websocket)

    def disconnect(self, channel: str, websocket: WebSocket) -> None:
        """ forgets the socket; drops the channel when nobody is left """
        sockets = self.channels.get(channel, set())
        sockets.discard(websocket)
        if not sockets:
            self.channels.pop(channel, None)

    async def send(self, channel: str, message: dict) -> None:
        """ sends one json message to everyone on the channel; a dead socket is dropped, not fatal """
        for websocket in list(self.channels.get(channel, set())):
            try:
                await websocket.send_json(message)
            except Exception:
                log.info("dropping a closed socket on %s", channel)
                self.disconnect(channel, websocket)

    async def to_wallet(self, wallet_id: int, message: dict) -> None:
        """ everyone who has this wallet open """
        await self.send(f"wallet:{wallet_id}", message)

    async def to_user(self, user_id: int, message: dict) -> None:
        """ every open tab of one person """
        await self.send(f"user:{user_id}", message)


# one manager for the whole process (fastapi doc 09 section 5)
manager = ConnectionManager()
