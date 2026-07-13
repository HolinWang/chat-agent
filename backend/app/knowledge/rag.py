from dataclasses import dataclass


@dataclass
class PolicyDoc:
    title: str
    content: str


POLICY_DOCS = [
    PolicyDoc(
        title="退换货政策",
        content="签收后7天内可申请退货，商品需保持完好且不影响二次销售；定制商品和生鲜商品不支持无理由退货。",
    ),
    PolicyDoc(
        title="退款时效",
        content="审核通过后，退款一般会在3到5个工作日内原路返回。",
    ),
    PolicyDoc(
        title="运费规则",
        content="非质量问题退货由用户承担寄回运费；质量问题退货由平台承担运费。",
    ),
    PolicyDoc(
        title="常见问题：订单修改",
        content="订单支付后如需修改地址，请在发货前联系客服处理；已发货订单无法直接修改地址。",
    ),
    PolicyDoc(
        title="常见问题：发票",
        content="用户可在订单完成后申请电子发票，发票信息提交后通常会在24小时内开具。",
    ),
]

KEYWORDS = ["退货", "退款", "换货", "运费", "保修", "时效", "政策", "地址", "发票", "订单"]


def _score(query: str, doc: PolicyDoc) -> int:
    score = 0
    text = f"{doc.title} {doc.content}"
    for keyword in KEYWORDS:
        if keyword in query and keyword in text:
            score += 2
    for part in doc.title.split("：") + doc.content.replace("；", "，").split("，"):
        if part.strip() and part.strip() in query:
            score += 3
    return score


def search_policy(query: str) -> list[PolicyDoc]:
    ranked = sorted(POLICY_DOCS, key=lambda doc: _score(query, doc), reverse=True)
    if _score(query, ranked[0]) == 0:
        return POLICY_DOCS[:1]
    return ranked[:2]
