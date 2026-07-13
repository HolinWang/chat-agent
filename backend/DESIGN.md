# 后端设计图

后端负责接收聊天请求、维护会话上下文、执行 Harness 包装、由 Agent 识别意图，再调用 RAG 或假的业务工具。

## 目录结构

```text
backend/app
├── main.py
├── api
│   └── chat.py
├── agents
│   └── customer_service.py
├── core
│   ├── prompt.py
│   ├── context.py
│   ├── harness.py
│   └── fine_tuning.py
├── knowledge
│   └── rag.py
├── schemas
│   └── chat.py
└── tools
    ├── order.py
    └── logistics.py
```

## 模块结构

```text
前端 React
  │
  │ POST /api/chat
  ▼
api/chat.py
  │
  │ ChatRequest
  ▼
core/harness.py
  │
  │ 安全检查、缓存、错误兜底
  ▼
agents/customer_service.py
  │
  ├── core/prompt.py       设定客服身份和回复风格
  ├── core/context.py      保留订单号和最近意图
  ├── knowledge/rag.py     检索政策与常见问题
  ├── tools/order.py       假订单查询接口
  ├── tools/logistics.py   假物流查询接口
  └── core/fine_tuning.py  后续微调说明
```

## Agent 决策流程

```text
用户消息
  │
  ▼
detect_intent(message)
  │
  ├── policy
  │     └── search_policy(message)
  │           └── 返回政策/FAQ 文档来源
  │
  ├── order
  │     └── extract_order_id(message, remembered_order_id)
  │           ├── 无订单号：提示用户补充
  │           └── 有订单号：get_order_info(order_id)
  │
  ├── logistics
  │     └── extract_order_id(message, remembered_order_id)
  │           ├── 无订单号：提示用户补充
  │           └── 有订单号：get_logistics_info(order_id)
  │
  └── chat
        └── 返回默认客服欢迎语

最终返回：
answer, intent, sources, debug
```

## 七种技术最小落地

```text
Prompt
  └── core/prompt.py

Context
  └── core/context.py

Harness
  └── core/harness.py

RAG
  └── knowledge/rag.py

Function Calling
  ├── tools/order.py
  └── tools/logistics.py

Agent
  └── agents/customer_service.py

Fine-tuning
  └── core/fine_tuning.py
```
