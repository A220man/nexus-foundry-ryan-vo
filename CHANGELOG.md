# Changelog

## 1.15.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.14.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.13.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.12.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.11.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.10.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.9.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.8.0 — work-in-progress checkpoint

### Added
- Agent-friendly API endpoint for programmatic composition creation
  - `POST /api/compositions/agent` - creates compositions from minimal JSON payload
  - `AgentCompositionCreate` model with `name`, `html_content`, `metadata` fields
  - Suitable for agent-driven workflows and external system integration
- Test coverage for agent API endpoint with 3 passing tests:

Partial code published for continued development. Known issues: STATUS.md.

## 1.7.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.6.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.5.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

### Added
- Cancel render job endpoint (`POST /api/compositions/renders/{render_id}/cancel`)
- Cancellation support in rendering pipeline (checks status before each frame)
- Tests for cancel endpoint (pending, not found, already completed)

### Tests
- All 50 backend tests passing (including 10 render job tests)
- All 25 frontend tests passing
- Frontend builds successfully

## 1.4.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

### Added
- Download endpoint for rendered videos (`GET /api/compositions/renders/{render_id}/download`)
- Tests for download endpoint (not found, completed download)

### Tests
- All 47 backend tests passing (including 7 render job tests)
- All 25 frontend tests passing
- Frontend builds successfully

## 1.3.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

### Added
- Video rendering pipeline with headless Chrome (Playwright) and ffmpeg
- `backend/app/services/rendering.py` — rendering service with frame capture and video encoding
- Support for MP4 (libx264), WebM (VP9), MOV (ProRes), and PNG sequence output formats
- Quality presets (low, medium, high, ultra) mapping to CRF values
- Render job status tracking with progress percentage and frame count
- Background task execution with proper session isolation for async rendering
- Test session factory override for reliable background task testing
- `set_session_factory()` in `backend/app/core/database.py` for test dependency injection

### Fixed
- Template creation API field mapping (html_template, css_template, js_template, default_width, etc.)
- Test fixtures updated with required validation attributes (data-start, data-width, data-height)
- Background render tasks now use test database session in test environment

### Tests
- All 45 backend tests passing including 5 render job tests and 6 template tests
- Render job tests verify: create, list, get, invalid format, composition not found

## 1.2.0 — 2024-10-13

### Added
- Monaco editor with syntax highlighting for HTML, CSS, and JavaScript in composition editor
- Live iframe preview showing real-time rendering of composition with GSAP from CDN
- `frontend/src/utils/compositionPreview.ts` — preview document builder utility
- `pyproject.toml` at project root for Python project metadata
- `compose.yaml` (Docker Compose) replacing `docker-compose.yml`

### Changed
- `frontend/src/components/CompositionForm.tsx` — replaced textarea inputs with Monaco `<Editor>` components in a split-view layout with live preview pane
- Expanded test suite to 45 backend tests and 25 frontend tests

### Tests
- `frontend/src/utils/compositionPreview.test.ts` — 7 tests covering preview document generation

## 1.0.0 — 2024-10-13

### Added
- FastAPI backend with SQLite persistence using SQLAlchemy 2.0
- Composition CRUD API with validation for required data-attributes
- Render job management (create, list, status polling)
- Template system with parameter substitution support
- React + TypeScript + Vite frontend with composition management UI
- Typed API client with error handling
- Composition list with pagination, search, and delete
- Composition form with HTML/CSS/JS tabs and live validation
- Composition detail view with render job management
- Templates page with built-in templates (lower third, center title, slide transition, social story)
- Dockerfiles for backend (Python 3.12 + Chromium + ffmpeg) and frontend (nginx)
- Docker Compose for local development and production
- Comprehensive test suite: 14 backend tests, 3 frontend tests
- Health check endpoint
- CORS configuration
- Input validation and sanitization

### Technical Details
- Backend: FastAPI 0.115, SQLAlchemy 2.0, Pydantic 2, pytest 8
- Frontend: React 18, TypeScript 5, Vite 5, Vitest 2, React Router 6
- Database: SQLite with async support (aiosqlite)
- Validation: Required attributes (data-composition-id, data-start, data-duration, data-width, data-height, data-fps), GSAP timeline checks, video element attributes
- Rendering: Designed for headless Chrome CDP + ffmpeg (implementation in next phase)

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
