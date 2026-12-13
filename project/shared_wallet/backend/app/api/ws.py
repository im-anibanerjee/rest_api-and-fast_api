from fastapi import APIRouter, WebSocket, WebSocketDisconnect, status

from app.core.deps import load_wallet_access
from app.core.errors import AppError
from app.core.realtime import manager
from app.core.security import read_access_token
from app.database import SessionLocal
from app.models import User

router = APIRouter(tags=["live"])


async def _check(token: str, wallet_id: int | None) -> int | None:
    """ the user id if the token is good (and they're in the wallet), else None """
    # a short session just for the check; holding one open for the whole connection would tie up the pool
    async with SessionLocal() as db:
        try:
            user = await db.get(User, read_access_token(token))
            if user is None:
                return None
            if wallet_id is not None:
                await load_wallet_access(db, wallet_id, user)
            return user.id
        except AppError:
            return None


async def _listen(websocket: WebSocket, channel: str) -> None:
    """ keeps the socket open; the browser sends nothing we need, we only push to it """
    await manager.connect(channel, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(channel, websocket)


@router.websocket("/ws/wallets/{wallet_id}")
async def wallet_updates(websocket: WebSocket, wallet_id: int, token: str = ""):
    """ live changes for one wallet; the token travels in ?token= because browsers can't set headers on websockets """
    if await _check(token, wallet_id) is None:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    await _listen(websocket, f"wallet:{wallet_id}")


@router.websocket("/ws/me")
async def my_updates(websocket: WebSocket, token: str = ""):
    """ live notifications for the logged-in person, on any screen """
    user_id = await _check(token, None)
    if user_id is None:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    await _listen(websocket, f"user:{user_id}")
