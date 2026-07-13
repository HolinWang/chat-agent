from .order import MOCK_ORDERS


def get_logistics_info(order_id: str) -> dict:
    order = MOCK_ORDERS.get(order_id)
    if not order:
        return {"found": False, "order_id": order_id}
    return {
        "found": True,
        "order_id": order_id,
        "shipment": order["shipment"],
        "tracking": order["tracking"],
        "current_status": "运输中",
        "eta": order["eta"],
    }
