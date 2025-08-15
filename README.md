# LangGraph PostgreSQL Runtime Bug Reproduction

This repository reproduces **GitHub issue #5880**: `KeyError: 'event'` in `langgraph_runtime_postgres/ops.py:2876`

## 🐛 Bug Description

When calling `/threads/{thread_id}/runs/wait` with `stream_mode: "values"` on LangGraph Platform with PostgreSQL runtime:

- ✅ Returns **200 status code**
- ❌ Returns **empty response body** 
- ❌ Logs **`KeyError: 'event'`** in server logs at `langgraph_runtime_postgres/ops.py:2876`
- ✅ Graph execution **completes successfully** (visible in LangSmith UI)

## 📋 System Requirements

- **OS**: Linux (PostgreSQL runtime)  
- **Python**: 3.11+
- **Runtime**: `langgraph_runtime_postgres` (not in-memory)
- **LangGraph API**: 0.2.129+

## 🚀 Deploy to LangGraph Platform

### 1. Fork this repository
Click the **Fork** button to fork this repo to your GitHub account.

### 2. Deploy to LangGraph Platform
1. Log in to [LangSmith](https://smith.langchain.com)
2. Go to **Deployments** → **+ New Deployment**  
3. Connect your GitHub account if needed
4. Select this forked repository
5. Click **Submit** (takes ~15 minutes)

### 3. Test the Bug

After deployment, get your deployment URL and run:

```bash
pip install langgraph-sdk
python test_bug.py --url https://your-deployment.api.langchain.com --api-key lsv2_pt_your_key
```

## 🔬 Reproducing the Bug

The bug is triggered by this exact API call:

```bash
curl --location 'https://your-deployment.api.langchain.com/threads/{thread_id}/runs/wait' \
--header 'Content-Type: application/json' \
--data '{
  "assistant_id": "data_agent",
  "stream_mode": "values",
  "input": {
    "domain": "nike.com"
  }
}'
```

## 📁 Repository Structure

```
├── src/data_agent/
│   ├── configuration.py    # Configuration class from original issue
│   ├── state.py           # State definitions (InputState, State, OutputState)
│   └── graph.py           # Main graph with exact reproduction code
├── langgraph.json         # LangGraph Platform configuration
├── pyproject.toml         # Python dependencies
├── test_bug.py           # Bug reproduction test script
└── README.md             # This file
```

## 🔍 Key Files

- **`src/data_agent/graph.py:16`** - Contains the exact code from the GitHub issue
- **`test_bug.py:24`** - Test script that makes the problematic API call
- **`langgraph.json:4`** - Points to `data_agent` graph for deployment

## 💡 Expected vs Actual

| **Expected** | **Actual (with PostgreSQL)** |
|-------------|------------------------------|
| Returns graph results | Returns 200 + empty body |  
| No errors | `KeyError: 'event'` in logs |
| Response streams properly | Stream breaks at `join` operation |

## 🛠️ Recent Updates Mentioned in Issue

The LangGraph team mentioned these potential fixes:
1. **New revision** - Deploy latest API version 
2. **Debug logging** - Enable debug logs to inspect Redis messages

## 🎯 Root Cause

The error occurs in `langgraph_runtime_postgres/ops.py:2876` in the `join` method when:
- Using PostgreSQL runtime (not in-memory)
- Calling `/runs/wait` endpoint  
- With `stream_mode: ["values"]`
- The runtime tries to access an `'event'` key that doesn't exist

---

**GitHub Issue**: [#5880](https://github.com/langchain-ai/langgraph/issues/5880)  
**Status**: Open, under investigation by LangGraph team