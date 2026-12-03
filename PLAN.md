# Product development plan

Each round completes one feature or repair. Future items are planned, not implemented claims.

## Current round

video-rendering

## Roadmap

### core-skeleton — FastAPI + React skeleton with composition CRUD

Status: done

Acceptance:
- FastAPI backend runs with /api/compositions CRUD endpoints
- React frontend loads and can create/list compositions
- SQLite persistence with migrations
- Backend and frontend tests pass
- Dockerfiles build successfully

Implementation: `backend/app/main.py`, `backend/app/api/compositions.py`, `backend/app/models/composition.py`, `backend/app/core/config.py`, `backend/app/core/database.py`, `backend/app/services/validation.py`, `frontend/src/main.tsx`, `frontend/src/App.tsx`, `frontend/src/api/client.ts`, `frontend/src/components/CompositionList.tsx`, `frontend/src/components/CompositionForm.tsx`, `frontend/src/components/CompositionDetail.tsx`, `frontend/src/components/TemplatesPage.tsx`, `backend/Dockerfile`, `frontend/Dockerfile`, `compose.yaml`, `pyproject.toml`

Tests: `backend/tests/test_api_compositions.py`, `backend/tests/test_validation.py`, `frontend/src/api/client.test.ts`, `frontend/src/components/CompositionList.test.tsx`

### html-composition-editor — HTML composition editor with live preview

Status: done

Acceptance:
- Monaco editor for HTML/JS/CSS editing
- Live iframe preview of composition
- Save composition to backend
- Composition validation (required data-attributes)

Implementation: `frontend/src/components/CompositionForm.tsx`, `frontend/src/utils/compositionPreview.ts`

Tests: `frontend/src/utils/compositionPreview.test.ts`

### video-rendering — Video rendering pipeline (headless Chrome + ffmpeg)

Status: done

Acceptance:
- Render endpoint accepts composition ID and render config
- Headless Chrome captures frames via CDP
- ffmpeg encodes frames to MP4/WebM/MOV
- Render job status polling
- Download rendered video
- Cancel render job endpoint

Implementation: `backend/app/services/rendering.py`, `backend/app/api/compositions.py`, `backend/app/models/composition.py`

Tests: `backend/tests/test_api_compositions.py::TestRenderJobs`

### agent-api — Agent-friendly API for programmatic composition

Status: in_progress

Acceptance:
- REST API for creating compositions from JSON ✅ (POST /api/compositions/agent)
- Template system for common video patterns - template instantiation endpoint exists
- Batch render API - implemented POST /api/compositions/batch-render endpoint
- Webhook/callback on render completion - pending

Implementation: `backend/app/api/compositions.py - AgentCompositionCreate model and create_agent_composition endpoint`, `backend/app/api/compositions.py - BatchRenderCreate/BatchRenderResponse model and create_batch_render_jobs endpoint`

Tests: `backend/tests/test_api_compositions.py - TestAgentAPI tests: test_create_composition_via_agent_endpoint, test_create_composition_via_agent_endpoint_duplicate_name, test_create_composition_via_agent_endpoint_invalid_html, test_create_composition_via_agent_endpoint_with_metadata (4 passing)`, `backend/tests/test_api_compositions.py - Batch render tests added but need pytest collection fix`

### deterministic-rendering — Deterministic rendering fixes (startResolver, async timeline)

Status: planned

Acceptance:
- Composition start time resolution works across wrapper elements
- Timeline registration is synchronous
- No runtime network fetches in compositions
- Reproducible renders in Docker

### desktop-packaging — Desktop installer (Tauri/Electron)

Status: planned

Acceptance:
- Tauri app packages backend + frontend
- Click-to-run installer for Windows/macOS/Linux
- Bundled Chrome/ffmpeg or system detection
- Offline-capable for local renders

