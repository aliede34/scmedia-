from __future__ import annotations

from flask import request
from flask_login import current_user

from .. import socketio


@socketio.on("connect")
def handle_connect():
    pass


@socketio.on("webrtc-offer")
def handle_offer(data):
    # data: { room: str, sdp: object }
    room = data.get("room")
    socketio.emit("webrtc-offer", {"from": _safe_name(), "sdp": data.get("sdp")}, to=room, include_self=False)


@socketio.on("webrtc-answer")
def handle_answer(data):
    room = data.get("room")
    socketio.emit("webrtc-answer", {"from": _safe_name(), "sdp": data.get("sdp")}, to=room, include_self=False)


@socketio.on("webrtc-ice-candidate")
def handle_ice(data):
    room = data.get("room")
    socketio.emit("webrtc-ice-candidate", {"from": _safe_name(), "candidate": data.get("candidate")}, to=room, include_self=False)


@socketio.on("request-offer")
def handle_request_offer(data):
    # Viewer odadayken yayıncıya yeni offer üretmesini söyle
    room = data.get("room")
    socketio.emit("need-offer", {"room": room}, to=room)


@socketio.on("join-room")
def join_room(data):
    from flask_socketio import join_room

    room = data.get("room")
    join_room(room)
    socketio.emit(
        "room-joined",
        {"user": _safe_name(), "room": room, "sid": request.sid},
        to=room,
    )


def _safe_name() -> str:
    try:
        if current_user and current_user.is_authenticated:
            return current_user.username
    except Exception:
        pass
    sid = request.sid if request else "anon"
    return f"user-{sid[:6]}"


