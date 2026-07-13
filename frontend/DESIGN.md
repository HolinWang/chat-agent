# 前端设计图

前端负责展示聊天界面、保存会话上下文、封装请求 Harness，并把后端返回的意图、来源和七种技术的调试信息展示出来。

## 目录结构

```text
frontend/src
├── App.tsx
├── components
│   ├── ChatWindow.tsx
│   ├── Composer.tsx
│   ├── MessageList.tsx
│   ├── QuickActions.tsx
│   └── TechniquePanel.tsx
├── context
│   └── sessionContext.ts
├── harness
│   └── chatHarness.ts
├── hooks
│   └── useChat.ts
├── services
│   └── api.ts
├── techniques
│   └── techniques.ts
├── types
│   └── chat.ts
└── styles
    └── app.css
```

## 页面结构

```text
App.tsx
└── ChatWindow
    ├── Header
    └── Main Shell
        ├── Sidebar
        │   ├── QuickActions
        │   └── TechniquePanel
        └── Chat
            ├── MessageList
            └── Composer
```

## 请求流程

```text
用户输入 / 点击示例问题
  │
  ▼
useChat.ts
  │
  │ 追加用户消息，设置 loading
  ▼
harness/chatHarness.ts
  │
  │ 校验空消息
  │ 注入 session_id 和 user_id
  ▼
services/api.ts
  │
  │ POST /api/chat
  ▼
后端
  │
  │ 返回 answer, intent, sources, debug
  ▼
useChat.ts
  │
  │ 追加客服消息
  │ 保存 latestDebug
  ▼
MessageList 展示对话
TechniquePanel 展示七种技术落地信息
```

## 七种技术对应关系

```text
Prompt
  └── TechniquePanel 展示后端 Prompt 配置

Context
  └── sessionContext.ts 保存当前 session_id

Harness
  └── chatHarness.ts 做前端发送前校验和上下文注入

RAG
  └── MessageList 展示 sources 来源

Function Calling
  └── api.ts 调用后端接口，展示工具查询后的答案

Agent
  └── MessageList 展示 intent 意图

Fine-tuning
  └── techniques.ts 标注后续可用历史客服话术微调
```
