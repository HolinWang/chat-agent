MOCK_ORDERS = {
    "1001": {"status": "已支付", "shipment": "顺丰速运", "tracking": "SF123456789", "eta": "2026-07-14"},
    "1002": {"status": "已发货", "shipment": "中通快递", "tracking": "ZT987654321", "eta": "2026-07-15"},
}


def get_order_info(order_id: str) -> dict:
    order = MOCK_ORDERS.get(order_id)
    if not order:
        return {"found": False, "order_id": order_id}
    return {"found": True, "order_id": order_id, **order}
