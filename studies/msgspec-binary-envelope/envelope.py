"""Synthetic MessagePack envelope; no file, network, or user-data ingestion."""

import json

import msgspec


class Event(msgspec.Struct, forbid_unknown_fields=True):
    id: str
    count: int


def valid_raw(raw: object) -> bool:
    """Require exactly the authored fields, with no implicit conversions."""
    if type(raw) is not dict or set(raw) != {"id", "count"}:
        return False
    identifier, count = raw["id"], raw["count"]
    if type(identifier) is not str:
        return False
    if not identifier.isascii() or not 1 <= len(identifier) <= 20:
        return False
    if type(count) is not int:
        return False
    return 0 <= count <= 1000


def invalid() -> dict:
    """Return a fresh fixed envelope, never an exception or rejected value."""
    return {"error": "INVALID_PAYLOAD"}


def encode_event(raw: object) -> bytes | dict:
    if not valid_raw(raw):
        return invalid()
    event = Event(id=raw["id"], count=raw["count"])
    return msgspec.msgpack.encode(event)


def decode_event(payload: object) -> dict:
    if type(payload) is not bytes:
        return invalid()
    try:
        event = msgspec.msgpack.decode(payload, type=Event)
    except msgspec.DecodeError:
        return invalid()
    raw = {"id": event.id, "count": event.count}
    return raw if valid_raw(raw) else invalid()


def round_trip(raw: object) -> dict:
    payload = encode_event(raw)
    return decode_event(payload) if type(payload) is bytes else payload


if __name__ == "__main__":
    print(json.dumps(round_trip({"id": "a", "count": 2}), separators=(",", ":")))
