# n8n Multi-Agent Pipeline

A local AI pipeline powered by n8n, llama.cpp, and PyTorch. A client sends text and/or images to an n8n webhook; an Orchestrator decides which tools to call (Vision, Text, Report Writer) and returns a final JSON report with a tool-call trace.

## Architecture

```
Client
  │  POST /analyze  {text, images[]}
  ▼
┌──────────────────────────────────────┐
│ Workflow A: ORCHESTRATOR             │
│ - decides which tools to call        │
│ - routes to vision/text/report tools │
└──────────┬───────────────────────────┘
           │
   ┌───────┼───────┐
   ▼       ▼       ▼
 Vision   Text   Report
 Tool B   Tool C  Tool D
   │       │       │
   ▼       ▼       ▼
 Torch   Torch   llama.cpp
 API     API     LLM
```

**Services:**
- **n8n** (port 5678) -- workflow orchestration
- **llama.cpp** (port 8080) -- local LLM (OpenAI-compatible API)
- **torch-infer** (port 8000) -- PyTorch inference (vision + text)

## Prerequisites

- **Docker** and **Docker Compose** installed
- ~6 GB free disk space (for model files and Docker images)
- Internet connection (for initial image downloads and model download)

## Setup

### Step 1: Download the LLM Model

Create the `models/` directory (already exists) and download the Phi-3.5-mini-instruct GGUF model (~2.4 GB):

```bash
# Using curl
curl -L -o models/Phi-3.5-mini-instruct-Q4_K_M.gguf \
  "https://huggingface.co/bartowski/Phi-3.5-mini-instruct-GGUF/resolve/main/Phi-3.5-mini-instruct-Q4_K_M.gguf"
```

Or using PowerShell:

```powershell
Invoke-WebRequest -Uri "https://huggingface.co/bartowski/Phi-3.5-mini-instruct-GGUF/resolve/main/Phi-3.5-mini-instruct-Q4_K_M.gguf" -OutFile "models\Phi-3.5-mini-instruct-Q4_K_M.gguf"
```

### Step 2: Start All Services

```bash
docker compose up -d --build
```

Wait for all services to be healthy. The torch-infer service will download PyTorch models on first run (may take a few minutes).

Check logs:

```bash
docker compose logs -f
```

### Step 3: Import n8n Workflows

1. Open n8n at **http://localhost:5678**
2. Complete the initial setup (create an account)
3. For each workflow file in `n8n/workflows/`:
   - Click the **three-dot menu** (top-right) > **Import from File**
   - Select the JSON file
   - **Activate** the workflow (toggle in the top-right)
4. Import in this order:
   1. `B_VisionTool.json`
   2. `C_TextTool.json`
   3. `D_ReportTool.json`
   4. `A_Orchestrator.json` (last, since it calls the others)

**Important:** All 4 workflows must be **active** for the pipeline to work.

### Step 4: Verify Services

```bash
# Check llama.cpp is running
curl http://localhost:8080/v1/models

# Check torch-infer is running
curl http://localhost:8000/health
```

## Testing

### Test 1: Text Only

```bash
curl -s -X POST http://localhost:5678/webhook/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "request_id": "t1",
    "text": "There is smoke near the machine.",
    "images": [],
    "task_type": "text"
  }'
```

Expected: Orchestrator calls TextTool then ReportTool. Trace contains `text_tool` and `report_tool`.

### Test 2: Image Only

```bash
curl -s -X POST http://localhost:5678/webhook/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "request_id": "v1",
    "text": "",
    "images": [{"url": "https://ultralytics.com/images/bus.jpg"}],
    "task_type": "vision"
  }'
```

Expected: Orchestrator calls VisionTool then ReportTool. `findings.vision.top_objects` has detected objects.

### Test 3: Mixed (Text + Image)

```bash
curl -s -X POST http://localhost:5678/webhook/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "request_id": "m1",
    "text": "Check if there are people near the gate.",
    "images": [{"url": "https://ultralytics.com/images/zidane.jpg"}],
    "task_type": "mixed"
  }'
```

Expected: Orchestrator calls VisionTool, TextTool, then ReportTool. Trace shows all three tool calls.

### Automated Tests

```powershell
cd test
.\run_tests.ps1
```

Results are saved to `test/results/`.

## Project Structure

```
├── docker-compose.yml          # All 3 services
├── torch-infer/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py             # FastAPI entry point
│       ├── models.py           # Pydantic schemas
│       ├── vision.py           # /vision/detect (Faster R-CNN)
│       └── text.py             # /text/classify + /text/extract
├── n8n/
│   └── workflows/
│       ├── A_Orchestrator.json # Main pipeline entry point
│       ├── B_VisionTool.json   # Vision detection tool
│       ├── C_TextTool.json     # Text classification tool
│       └── D_ReportTool.json   # Report generation tool
├── models/                     # GGUF model files (gitignored)
├── test/
│   ├── test_text_only.json
│   ├── test_image_only.json
│   ├── test_mixed.json
│   ├── run_tests.ps1
│   ├── run_tests.sh
│   └── results/                # Saved test outputs
└── README.md
```

## Torch-Infer API Endpoints

| Endpoint | Method | Model | Description |
|---|---|---|---|
| `/vision/detect` | POST | Faster R-CNN MobileNet V3 (COCO) | Object detection on images |
| `/text/classify` | POST | DistilBERT (SST-2) | Text sentiment classification |
| `/text/extract` | POST | BERT NER | Named entity extraction |
| `/health` | GET | - | Health check |

## Troubleshooting

### llama.cpp fails to start
- Ensure the model file exists at `models/Phi-3.5-mini-instruct-Q4_K_M.gguf`
- Check logs: `docker compose logs llama-cpp`
- The model file must not be corrupted (check file size is ~2.4 GB)

### torch-infer is slow on first request
- The first request downloads and loads PyTorch models into memory
- Subsequent requests are much faster (models stay in memory)
- Vision inference on CPU takes 2-10 seconds per image

### n8n webhook returns 404
- Make sure all 4 workflows are **activated** in the n8n UI
- Workflow webhooks only work when the workflow is active

### Timeout errors
- Increase timeout values in the HTTP Request nodes if needed
- CPU inference can be slow; the default timeouts are set to 120-180 seconds

### Docker networking issues
- Services communicate via Docker's internal network using service names: `n8n`, `llama-cpp`, `torch-infer`
- If you change service names in `docker-compose.yml`, update the URLs in all workflow JSONs
