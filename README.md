# 电商智能客服 Demo

一个最小可运行的智能客服项目骨架。

## 技术栈
- 前端：React + TypeScript + Vite
- 后端：Python + FastAPI
- 向量检索：Chroma

## 功能
- 退换货政策问答
- 订单状态查询
- 物流状态查询
- 简单的客服对话展示

## 目录结构
```text
.
├── backend
│   ├── app
│   │   ├── api/
│   │   ├── agents/
│   │   ├── core/
│   │   │   ├── prompt.py
│   │   │   ├── context.py
│   │   │   ├── harness.py
│   │   │   └── fine_tuning.py
│   │   ├── knowledge/
│   │   ├── schemas/
│   │   ├── tools/
│   │   └── main.py
│   └── requirements.txt
└── frontend
    ├── index.html
    ├── package.json
    ├── vite.config.ts
    └── src
        ├── App.tsx
        ├── components/
        ├── context/
        ├── harness/
        ├── hooks/
        ├── services/
        ├── styles/
        ├── techniques/
        ├── types/
        ├── main.tsx
        └── ...
```

## 七种技术在 Demo 里的最小落地
| 技术 | 后端文件 | 前端文件 | Demo 作用 |
| --- | --- | --- | --- |
| Prompt | `backend/app/core/prompt.py` | `frontend/src/components/TechniquePanel.tsx` | 设定客服身份、语气和回复边界 |
| Context | `backend/app/core/context.py` | `frontend/src/context/sessionContext.ts` | 保留 session、最近订单号和最近问题类型 |
| Harness | `backend/app/core/harness.py` | `frontend/src/harness/chatHarness.ts` | 做请求校验、缓存、错误兜底和上下文注入 |
| RAG | `backend/app/knowledge/rag.py` | `frontend/src/components/MessageList.tsx` | 检索退换货政策和常见问题，并展示来源 |
| Function Calling | `backend/app/tools/order.py`、`backend/app/tools/logistics.py` | `frontend/src/services/api.ts` | 调用假的订单查询和物流查询接口 |
| Agent | `backend/app/agents/customer_service.py` | `frontend/src/components/MessageList.tsx` | 识别意图，并决定走 RAG 还是工具 |
| Fine-tuning | `backend/app/core/fine_tuning.py` | `frontend/src/techniques/techniques.ts` | Demo 不训练，只标注后续可用历史客服话术微调 |

## 启动方式
### 后端
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 前端
```bash
cd frontend
npm install
npm run dev
```

### 一键启动
```bash
make dev
```

## 初始化脚本
- `make setup-backend`
- `make setup-frontend`
- `make dev`

## 设计图
- 项目架构图：`README.md` 中的目录结构
- 需要的话我可以继续补 `backend/DESIGN.md` 和 `frontend/DESIGN.md`

## Demo 说明
- 用户输入问题后，后端先做意图识别。
- 政策类问题走 RAG。
- 订单和物流类问题走工具查询。
- 最终返回自然语言客服回复。
