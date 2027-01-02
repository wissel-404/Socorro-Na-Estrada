from app.contracts.platform import publish, subscribe


def test_event_bus_delivers_payload() -> None:
    received: list[object] = []
    subscribe("Test", received.append)

    publish("Test", {"id": 1})

    assert received == [{"id": 1}]
