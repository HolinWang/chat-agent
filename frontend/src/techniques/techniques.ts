export const techniques = [
  {
    key: "prompt",
    name: "Prompt",
    frontend: "展示客服身份和回复风格说明",
    backend: "core/prompt.py",
  },
  {
    key: "context",
    name: "Context",
    frontend: "context/sessionContext.ts 保存 session_id",
    backend: "core/context.py 记住订单号和最近意图",
  },
  {
    key: "harness",
    name: "Harness",
    frontend: "harness/chatHarness.ts 做发送前校验和上下文注入",
    backend: "core/harness.py 做路由包装、缓存和错误兜底",
  },
  {
    key: "rag",
    name: "RAG",
    frontend: "展示 sources 来源",
    backend: "knowledge/rag.py 检索退换货政策和常见问题",
  },
  {
    key: "function_calling",
    name: "Function Calling",
    frontend: "展示后端工具调用结果",
    backend: "tools/order.py 与 tools/logistics.py",
  },
  {
    key: "agent",
    name: "Agent",
    frontend: "展示 intent 意图",
    backend: "agents/customer_service.py 识别意图并选择工具",
  },
  {
    key: "fine_tuning",
    name: "Fine-tuning",
    frontend: "展示后续方案说明",
    backend: "core/fine_tuning.py 说明后续可用历史话术微调",
  },
];
