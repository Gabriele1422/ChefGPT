# ChefGPT

A chatbot that knows what is in your fridge, finds recipes on the web and “cooks” them: it shows a picture of the dish and deducts the ingredients.

## Setup

You need [uv](https://docs.astral.sh/uv/), [Task](https://taskfile.dev) and Node.js 20 or later.

```bash
cd backend
cp .env.example .env
task install

cd ../frontend
task install
```

Fill in `backend/.env`:

| Variable | Value |
| --- | --- |
| `LITELLM_BASE_URL`, `LITELLM_API_KEY` | Your LiteLLM proxy |
| `TAVILY_API_KEY` | Free key from [tavily.com](https://tavily.com) |
| `LLM_MODEL` | Default chat model |
| `OTHER_LLM_MODELS` | Other models in the menu, as a JSON list |
| `IMAGE_MODEL` | A gpt-image model |

Only list chat models that support both tools and images.

## Run

```bash
cd backend && task run
cd frontend && task run
```

Run each command in its own terminal, then open http://localhost:5173. The API documentation is at http://localhost:8000/docs.

## Project steps

| Step | Where |
| --- | --- |
| 04 API | `backend/src/api/` |
| 05 Web UI | `frontend/src/` |
| 06 Image input | `frontend/src/photo.ts`, `backend/src/services/messages.py` |
| 07 Streaming | `POST /chat/stream`, `frontend/src/useChat.ts` |
| 08 Model selector | `GET /models`, `frontend/src/components/Composer.tsx` |
| 09 Image generation | `cook_recipe` in `backend/src/agent/tools.py` |
| 10 Token metrics | `count_tokens` in `backend/src/services/messages.py`, `frontend/src/tokens.ts` |

The token counter covers the chat model. Image generation is billed separately and is not included.

## Tests

```bash
cd backend && task test
```
