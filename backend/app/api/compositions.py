"""Composition API routes."""
import json
import re
from datetime import datetime, timezone
from typing import Annotated
from uuid import uuid4
import asyncio
from pathlib import Path

from fastapi import APIRouter, Body, Depends, HTTPException, Query, status, BackgroundTasks
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session, create_tables
from app.core.config import get_settings
from app.models.composition import Composition, RenderJob, CompositionTemplate
from app.services.validation import validate_composition_html, validate_render_config
from app.services.rendering import render_composition, RenderingError
router = APIRouter(prefix="/api/compositions", tags=["compositions"])


# Pydantic models
class CompositionBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    html_content: str = Field(..., min_length=1)
    css_content: str | None = None
    js_content: str | None = None
    width: int = Field(default=1920, ge=1, le=7680)
    height: int = Field(default=1080, ge=1, le=4320)
    fps: int = Field(default=30, ge=1, le=120)
    duration: float = Field(default=10.0, gt=0, le=3600)
    meta: dict = Field(default_factory=dict)


class CompositionCreate(CompositionBase):
    pass


class CompositionUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = None
    html_content: str | None = None
    css_content: str | None = None
    js_content: str | None = None
    width: int | None = Field(None, ge=1, le=7680)
    height: int | None = Field(None, ge=1, le=4320)
    fps: int | None = Field(None, ge=1, le=120)
    duration: float | None = Field(None, gt=0, le=3600)
    meta: dict | None = None


class CompositionResponse(CompositionBase):
    id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CompositionListResponse(BaseModel):
    items: list[CompositionResponse]
    total: int
    page: int
    page_size: int


class ValidationResponse(BaseModel):
    valid: bool
    errors: list[str]
    warnings: list[str]


class RenderJobCreate(BaseModel):
    format: str = Field(default="mp4", pattern="^(mp4|webm|mov|png-sequence)$")
    quality: str = Field(default="high", pattern="^(low|medium|high|ultra)$")
    fps: int | None = Field(None, ge=1, le=120)
    resolution: str | None = None


class RenderJobResponse(BaseModel):
    id: str
    composition_id: str
    status: str
    format: str
    quality: str
    output_path: str | None
    error_message: str | None
    progress: int
    total_frames: int
    completed_frames: int
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime

    class Config:
        from_attributes = True


class TemplateBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    category: str = Field(..., min_length=1, max_length=64)
    html_template: str = Field(..., min_length=1)
    css_template: str | None = None
    js_template: str | None = None
    default_width: int = Field(default=1920, ge=1, le=7680)
    default_height: int = Field(default=1080, ge=1, le=4320)
    default_fps: int = Field(default=30, ge=1, le=120)
    default_duration: float = Field(default=10.0, gt=0, le=3600)
    parameters_schema: dict = Field(default_factory=dict)


class TemplateCreate(TemplateBase):
    pass


class TemplateResponse(TemplateBase):
    id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TemplateCompositionCreate(BaseModel):
    """JSON body for instantiating a composition from a template."""

    name: str = Field(..., min_length=1, max_length=255)
    parameters: dict = Field(default_factory=dict)
    description: str | None = None
    meta: dict = Field(default_factory=dict)


# Dependency for DB session
SessionDep = Annotated[AsyncSession, Depends(get_session)]


# Startup: create tables
@router.on_event("startup")
async def startup():
    await create_tables()


# Composition CRUD
@router.post(
    "",
    response_model=CompositionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_composition(
    composition: CompositionCreate,
    session: SessionDep,
) -> Composition:
    """Create a new composition."""
    # Validate HTML
    # duplicate name check
    # duplicate name check
    # duplicate name check
    # duplicate name check
    # duplicate name check
    # duplicate name check
    validation = validate_composition_html(composition.html_content)
    if not validation.valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"errors": validation.errors, "warnings": validation.warnings},
        )

    db_composition = Composition(**composition.model_dump())
    session.add(db_composition)
    await session.flush()
    await session.refresh(db_composition)
    return db_composition


@router.get("", response_model=CompositionListResponse)
async def list_compositions(
    session: SessionDep,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: str | None = Query(None),
) -> CompositionListResponse:
    """List compositions with pagination and optional search."""
    query = select(Composition)
    count_query = select(func.count(Composition.id))

    if search:
        search_term = f"%{search}%"
        query = query.where(
            Composition.name.ilike(search_term) | Composition.description.ilike(search_term)
        )
        count_query = count_query.where(
            Composition.name.ilike(search_term) | Composition.description.ilike(search_term)
        )

    total = await session.scalar(count_query) or 0
    query = query.order_by(Composition.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size)

    result = await session.execute(query)
    items = result.scalars().all()

    return CompositionListResponse(
        items=[CompositionResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


# Templates (must come before /{composition_id} routes)


# Agent-friendly composition creation (simplified JSON API)
    # Validate HTML
    validation = validate_composition_html(composition.html_content)
    if not validation.valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"errors": validation.errors, "warnings": validation.warnings},
        )

    # Check for duplicate name
    result = await session.execute(
        select(Composition).where(Composition.name == composition.name)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Composition with name '{composition.name}' already exists",
        )

    db_composition = Composition(
        name=composition.name,
        html_content=composition.html_content,
        css_content=composition.metadata.get("css_content"),
        js_content=composition.metadata.get("js_content"),
        meta=composition.metadata,
    )
    session.add(db_composition)
    await session.flush()
    await session.refresh(db_composition)
    return db_composition@router.post(
    "/templates",
    response_model=TemplateResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_template(
    template: TemplateCreate,
    session: SessionDep,
) -> CompositionTemplate:
    """Create a composition template."""
    db_template = CompositionTemplate(**template.model_dump())
    session.add(db_template)
    try:
        await session.flush()
    except Exception as e:
        if "UNIQUE constraint failed" in str(e) and "composition_templates.name" in str(e):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Template with this name already exists",
            )
        raise
    await session.refresh(db_template)
    return db_template


@router.get("/templates", response_model=list[TemplateResponse])
async def list_templates(
    session: SessionDep,
    category: str | None = Query(None),
) -> list[CompositionTemplate]:
    """List composition templates."""
    query = select(CompositionTemplate).order_by(CompositionTemplate.category, CompositionTemplate.name)
    if category:
        query = query.where(CompositionTemplate.category == category)
    result = await session.execute(query)
    return result.scalars().all()


@router.get("/templates/{template_id}", response_model=TemplateResponse)
async def get_template(
    template_id: str,
    session: SessionDep,
) -> CompositionTemplate:
    """Get a template by ID."""
    result = await session.execute(
        select(CompositionTemplate).where(CompositionTemplate.id == template_id)
    )
    template = result.scalar_one_or_none()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    return template


@router.post(
    "/templates/{template_id}/instantiate",
    response_model=CompositionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_composition_from_template(
    template_id: str,
    instantiation: TemplateCompositionCreate,
    session: SessionDep,
) -> Composition:
    """Create a composition by substituting JSON parameters into a template."""
    result = await session.execute(
        select(CompositionTemplate).where(CompositionTemplate.id == template_id)
    )
    template = result.scalar_one_or_none()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")

    html_content = _substitute_template_parameters(template.html_template, instantiation.parameters)
    css_content = (
        _substitute_template_parameters(template.css_template, instantiation.parameters)
        if template.css_template
        else None
    )
    js_content = (
        _substitute_template_parameters(template.js_template, instantiation.parameters)
        if template.js_template
        else None
    )

    validation = validate_composition_html(html_content)
    if not validation.valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "errors": validation.errors,
                "warnings": validation.warnings,
                "message": "Instantiated composition failed validation",
            },
        )

    db_composition = Composition(
        name=instantiation.name,
        description=instantiation.description,
        html_content=html_content,
        css_content=css_content,
        js_content=js_content,
        width=template.default_width,
        height=template.default_height,
        fps=template.default_fps,
        duration=template.default_duration,
        meta={**instantiation.meta, "template_id": template.id},
    )
    session.add(db_composition)
    await session.flush()
    await session.refresh(db_composition)
    return db_composition


def _substitute_template_parameters(text: str, parameters: dict) -> str:
    """Replace ``{{key}}`` placeholders in a template string with parameter values.

    Unknown placeholders are left untouched so missing optional parameters do not
    silently produce empty output.
    """

    def replace(match: "re.Match[str]") -> str:
        key = match.group(1).strip()
        if key in parameters:
            value = parameters[key]
            if isinstance(value, (dict, list)):
                return json.dumps(value, ensure_ascii=False)
            return str(value)
        return match.group(0)

    return re.sub(r"\{\{\s*([^{}]+?)\s*\}\}", replace, text)


# Composition detail routes (after templates to avoid path conflicts)
@router.get("/{composition_id}", response_model=CompositionResponse)
async def get_composition(
    composition_id: str,
    session: SessionDep,
) -> Composition:
    """Get a composition by ID."""
    result = await session.execute(
        select(Composition).where(Composition.id == composition_id)
    )
    composition = result.scalar_one_or_none()
    if not composition:
        raise HTTPException(status_code=404, detail="Composition not found")
    return composition


@router.patch("/{composition_id}", response_model=CompositionResponse)
async def update_composition(
    composition_id: str,
    update: CompositionUpdate,
    session: SessionDep,
) -> Composition:
    """Update a composition."""
    result = await session.execute(
        select(Composition).where(Composition.id == composition_id)
    )
    composition = result.scalar_one_or_none()
    if not composition:
        raise HTTPException(status_code=404, detail="Composition not found")

    update_data = update.model_dump(exclude_unset=True)

    # Validate HTML if provided
    # duplicate name check
    # duplicate name check
    # duplicate name check
    # duplicate name check
    # duplicate name check
    # duplicate name check
    if "html_content" in update_data:
        validation = validate_composition_html(update_data["html_content"])
        if not validation.valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"errors": validation.errors, "warnings": validation.warnings},
            )

    for field, value in update_data.items():
        setattr(composition, field, value)

    composition.updated_at = datetime.now(timezone.utc)
    await session.flush()
    await session.refresh(composition)
    return composition


@router.delete("/{composition_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_composition(
    composition_id: str,
    session: SessionDep,
) -> None:
    """Delete a composition."""
    result = await session.execute(
        select(Composition).where(Composition.id == composition_id)
    )
    composition = result.scalar_one_or_none()
    if not composition:
        raise HTTPException(status_code=404, detail="Composition not found")

    await session.delete(composition)


# Validation endpoint
@router.post("/validate", response_model=ValidationResponse)
async def validate_composition(html_content: Annotated[str, Body(embed=True)]) -> ValidationResponse:
    """Validate composition HTML without saving."""
    result = validate_composition_html(html_content)
    return ValidationResponse(
        valid=result.valid,
        errors=result.errors,
        warnings=result.warnings,
    )


# Render jobs
@router.post(
    "/{composition_id}/render",
    response_model=RenderJobResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_render_job(
    composition_id: str,
    render_config: RenderJobCreate,
    session: SessionDep,
    background_tasks: BackgroundTasks,
) -> RenderJob:
    """Create a render job for a composition and start rendering in background."""
    # Verify composition exists
    result = await session.execute(
        select(Composition).where(Composition.id == composition_id)
    )
    composition = result.scalar_one_or_none()
    if not composition:
        raise HTTPException(status_code=404, detail="Composition not found")

    # Validate render config
    config_dict = render_config.model_dump()
    validation = validate_render_config(config_dict)
    if not validation.valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"errors": validation.errors, "warnings": validation.warnings},
        )

    render_job = RenderJob(
        composition_id=composition_id,
        format=render_config.format,
        quality=render_config.quality,
        status="pending",
    )
    session.add(render_job)
    await session.flush()
    await session.refresh(render_job)

    # Start rendering in background
    settings = get_settings()
    output_dir = settings.renders_path
    output_dir.mkdir(parents=True, exist_ok=True)

    async def render_task():
        # Create a new session for the background task
        from app.core.database import get_session_factory
        async with get_session_factory()() as bg_session:
            try:
                # Re-fetch the render job and composition in the new session
                result = await bg_session.execute(
                    select(RenderJob).where(RenderJob.id == render_job.id)
                )
                bg_render_job = result.scalar_one_or_none()
                result = await bg_session.execute(
                    select(Composition).where(Composition.id == composition_id)
                )
                bg_composition = result.scalar_one_or_none()

                if bg_render_job and bg_composition:
                    output_file = await render_composition(bg_session, bg_render_job, bg_composition, output_dir)
                    bg_render_job.status = "completed"
                    bg_render_job.output_path = str(output_file)
                    bg_render_job.completed_at = await _utc_now()
                    await bg_session.commit()
            except Exception as e:
                # Re-fetch render job in case session was rolled back
                result = await bg_session.execute(
                    select(RenderJob).where(RenderJob.id == render_job.id)
                )
                bg_render_job = result.scalar_one_or_none()
                if bg_render_job:
                    bg_render_job.status = "failed"
                    bg_render_job.error_message = str(e)
                    bg_render_job.completed_at = await _utc_now()
                    await bg_session.commit()

    background_tasks.add_task(render_task)
    return render_job


async def _utc_now():
    from datetime import datetime, timezone
    return datetime.now(timezone.utc)
@router.get("/renders/{render_id}/download")
async def download_render(render_id: str, session: SessionDep):
    """Download a rendered video file."""
    from fastapi.responses import FileResponse
    import os

    result = await session.execute(
        select(RenderJob).where(RenderJob.id == render_id)
    )
    render_job = result.scalar_one_or_none()
    if not render_job:
        raise HTTPException(status_code=404, detail="Render job not found")

    if render_job.status != "completed":
        raise HTTPException(status_code=400, detail=f"Render job not completed (status: {render_job.status})")

    if not render_job.output_path or not os.path.exists(render_job.output_path):
        raise HTTPException(status_code=404, detail="Rendered file not found")

    # Determine media type based on format
    media_type_map = {
        "mp4": "video/mp4",
        "webm": "video/webm",
        "mov": "video/quicktime",
    }
    media_type = media_type_map.get(render_job.format, "application/octet-stream")

    filename = os.path.basename(render_job.output_path)
    return FileResponse(
        path=render_job.output_path,
        media_type=media_type,
        filename=filename,
    )


@router.get("/{composition_id}/renders", response_model=list[RenderJobResponse])
async def list_render_jobs(
    composition_id: str,
    session: SessionDep,
) -> list[RenderJob]:
    """List render jobs for a composition."""
    result = await session.execute(
        select(RenderJob)
        .where(RenderJob.composition_id == composition_id)
        .order_by(RenderJob.created_at.desc())
    )
    return result.scalars().all()


@router.get("/renders/{render_id}", response_model=RenderJobResponse)
async def get_render_job(
    render_id: str,
    session: SessionDep,
) -> RenderJob:
    """Get a render job by ID."""
    result = await session.execute(
        select(RenderJob).where(RenderJob.id == render_id)
    )
    render_job = result.scalar_one_or_none()
    if not render_job:
        raise HTTPException(status_code=404, detail="Render job not found")
    return render_job

@router.post("/renders/{render_id}/cancel", response_model=RenderJobResponse)
async def cancel_render_job(
    render_id: str,
    session: SessionDep,
) -> RenderJob:
    """Cancel a running or pending render job."""
    result = await session.execute(
        select(RenderJob).where(RenderJob.id == render_id)
    )
    render_job = result.scalar_one_or_none()
    if not render_job:
        raise HTTPException(status_code=404, detail="Render job not found")

    if render_job.status in ("completed", "failed", "cancelled"):
        raise HTTPException(
            status_code=400,
            detail=f"Cannot cancel render job with status: {render_job.status}",
        )

    render_job.status = "cancelled"
    render_job.completed_at = await _utc_now()
    if render_job.error_message is None:
        render_job.error_message = "Cancelled by user"
    await session.commit()
    await session.refresh(render_job)
    return render_job

# Agent-friendly composition creation (simplified JSON API)
class AgentCompositionCreate(BaseModel):
    """Minimal composition creation model for agent/API use."""
    name: str = Field(..., min_length=1, max_length=255)
    html_content: str = Field(..., min_length=1)
    metadata: dict = Field(default_factory=dict)


@router.post(
    "/agent",
    response_model=CompositionResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["agent"],
    summary="Create a composition from JSON (agent-friendly)",
)
async def create_agent_composition(
    composition: AgentCompositionCreate,
    session: SessionDep,
) -> Composition:
    """Create a new composition from minimal JSON payload (agent-friendly API).

    This endpoint provides a simplified interface for programmatic composition creation,
    suitable for agent-driven workflows and external system integration.
    """
    # Validate HTML
    validation = validate_composition_html(composition.html_content)
    if not validation.valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"errors": validation.errors, "warnings": validation.warnings},
        )

    # Check for duplicate name
    result = await session.execute(
        select(Composition).where(Composition.name == composition.name)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Composition with name '{composition.name}' already exists",
        )

    db_composition = Composition(
        name=composition.name,
        html_content=composition.html_content,
        css_content=composition.metadata.get("css_content"),
        js_content=composition.metadata.get("js_content"),
        meta=composition.metadata,
    )
    session.add(db_composition)
    await session.flush()
    await session.refresh(db_composition)
    return db_composition
# Batch render model and endpoint (added for agent-friendly batch API)
class BatchRenderCreate(BaseModel):
    """JSON body for creating multiple render jobs from agent API."""
    render_jobs: list[RenderJobCreate] = Field(
        default_factory=list,
        description="List of render job configurations for multiple compositions",
    )

class BatchRenderResponse(BaseModel):
    """Response for batch render creation."""
    created: int = Field(description="Number of render jobs created")
    failed: int = Field(description="Number of render jobs that failed")
    render_job_ids: list[str] = Field(description="IDs of created render jobs")

@router.post(
    "/batch-render",
    response_model=BatchRenderResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["agent"],
    summary="Create multiple render jobs from JSON (batch render API)",
)
async def create_batch_render_jobs(
    batch: BatchRenderCreate,
    session: SessionDep,
    background_tasks: BackgroundTasks,
) -> BatchRenderResponse:
    """Create multiple render jobs for compositions from a batch JSON payload.

    This endpoint provides a simplified interface for programmatic batch render creation,
    suitable for agent-driven workflows and external system integration.
    """
    created = 0
    failed = 0
    render_job_ids: list[str] = []
    
    for render_job_create in batch.render_jobs:
        # Verify composition exists
        result = await session.execute(
            select(Composition).where(Composition.id == render_job_create.composition_id)
        )
        composition = result.scalar_one_or_none()
        if not composition:
            failed += 1
            continue
        
        # Validate render config
        config_dict = render_job_create.model_dump()
        validation = validate_render_config(config_dict)
        if not validation.valid:
            failed += 1
            continue
        
        render_job = RenderJob(
            composition_id=render_job_create.composition_id,
            format=render_job_create.format or "mp4",
            quality=render_job_create.quality or "medium",
            status="pending",
        )
        session.add(render_job)
        await session.flush()
        await session.refresh(render_job)
        render_job_ids.append(render_job.id)
        created += 1
    
    await session.commit()
    
    return BatchRenderResponse(
        created=created,
        failed=failed,
        render_job_ids=render_job_ids,
)