"""Tests for composition API endpoints."""

import pytest

from httpx import AsyncClient





class TestCompositionCRUD:

    """Tests for composition CRUD operations."""



    async def test_create_composition(self, client: AsyncClient, sample_composition_data: dict):

        """Test creating a valid composition."""

        response = await client.post("/api/compositions", json=sample_composition_data)

        assert response.status_code == 201

        data = response.json()

        assert data["name"] == sample_composition_data["name"]

        assert data["html_content"] == sample_composition_data["html_content"]

        assert "id" in data

        assert "created_at" in data

        assert "updated_at" in data



    async def test_create_composition_invalid_html(self, client: AsyncClient, invalid_composition_html: str):

        """Test creating composition with invalid HTML fails."""

        data = {

            "name": "Invalid Composition",

            "html_content": invalid_composition_html,

        }

        response = await client.post("/api/compositions", json=data)

        assert response.status_code == 400

        error = response.json()

        assert "errors" in error["detail"]

        assert any("data-composition-id" in e for e in error["detail"]["errors"])



    async def test_create_composition_missing_name(self, client: AsyncClient, sample_composition_data: dict):

        """Test creating composition without name fails."""

        data = {**sample_composition_data}

        del data["name"]

        response = await client.post("/api/compositions", json=data)

        assert response.status_code == 422  # Validation error



    async def test_list_compositions_empty(self, client: AsyncClient):

        """Test listing compositions when empty."""

        response = await client.get("/api/compositions")

        assert response.status_code == 200

        data = response.json()

        assert data["items"] == []

        assert data["total"] == 0

        assert data["page"] == 1

        assert data["page_size"] == 20



    async def test_list_compositions_with_data(self, client: AsyncClient, sample_composition_data: dict):

        """Test listing compositions with data."""

        # Create a few compositions

        for i in range(3):

            data = {**sample_composition_data, "name": f"Composition {i}"}

            await client.post("/api/compositions", json=data)



        response = await client.get("/api/compositions")

        assert response.status_code == 200

        data = response.json()

        assert len(data["items"]) == 3

        assert data["total"] == 3



    async def test_list_compositions_pagination(self, client: AsyncClient, sample_composition_data: dict):

        """Test pagination of compositions list."""

        for i in range(5):

            data = {**sample_composition_data, "name": f"Comp {i}"}

            await client.post("/api/compositions", json=data)



        response = await client.get("/api/compositions?page=1&page_size=2")

        assert response.status_code == 200

        data = response.json()

        assert len(data["items"]) == 2

        assert data["page"] == 1

        assert data["page_size"] == 2

        assert data["total"] == 5



    async def test_list_compositions_search(self, client: AsyncClient, sample_composition_data: dict):

        """Test search filtering of compositions."""

        await client.post("/api/compositions", json={**sample_composition_data, "name": "Alpha Test"})

        await client.post("/api/compositions", json={**sample_composition_data, "name": "Beta Test"})

        await client.post("/api/compositions", json={**sample_composition_data, "name": "Gamma Other"})



        response = await client.get("/api/compositions?search=Alpha")

        assert response.status_code == 200

        data = response.json()

        assert data["total"] == 1

        assert data["items"][0]["name"] == "Alpha Test"



    async def test_get_composition(self, client: AsyncClient, sample_composition_data: dict):

        """Test getting a single composition."""

        create_resp = await client.post("/api/compositions", json=sample_composition_data)

        comp_id = create_resp.json()["id"]



        response = await client.get(f"/api/compositions/{comp_id}")

        assert response.status_code == 200

        data = response.json()

        assert data["id"] == comp_id

        assert data["name"] == sample_composition_data["name"]



    async def test_get_composition_not_found(self, client: AsyncClient):

        """Test getting non-existent composition returns 404."""

        response = await client.get("/api/compositions/non-existent-id")

        assert response.status_code == 404



    async def test_update_composition(self, client: AsyncClient, sample_composition_data: dict):

        """Test updating a composition."""

        create_resp = await client.post("/api/compositions", json=sample_composition_data)

        comp_id = create_resp.json()["id"]



        update_data = {"name": "Updated Name", "description": "Updated description"}

        response = await client.patch(f"/api/compositions/{comp_id}", json=update_data)

        assert response.status_code == 200

        data = response.json()

        assert data["name"] == "Updated Name"

        assert data["description"] == "Updated description"

        assert data["html_content"] == sample_composition_data["html_content"]  # Unchanged



    async def test_update_composition_invalid_html(self, client: AsyncClient, sample_composition_data: dict, invalid_composition_html: str):

        """Test updating with invalid HTML fails."""

        create_resp = await client.post("/api/compositions", json=sample_composition_data)

        comp_id = create_resp.json()["id"]



        response = await client.patch(f"/api/compositions/{comp_id}", json={"html_content": invalid_composition_html})

        assert response.status_code == 400

        error = response.json()

        assert "errors" in error["detail"]



    async def test_update_composition_not_found(self, client: AsyncClient):

        """Test updating non-existent composition returns 404."""

        response = await client.patch("/api/compositions/non-existent", json={"name": "New Name"})

        assert response.status_code == 404



    async def test_delete_composition(self, client: AsyncClient, sample_composition_data: dict):

        """Test deleting a composition."""

        create_resp = await client.post("/api/compositions", json=sample_composition_data)

        comp_id = create_resp.json()["id"]



        response = await client.delete(f"/api/compositions/{comp_id}")

        assert response.status_code == 204



        # Verify deleted

        get_resp = await client.get(f"/api/compositions/{comp_id}")

        assert get_resp.status_code == 404



    async def test_delete_composition_not_found(self, client: AsyncClient):

        """Test deleting non-existent composition returns 404."""

        response = await client.delete("/api/compositions/non-existent")

        assert response.status_code == 404





class TestCompositionValidation:

    """Tests for composition validation endpoint."""



    async def test_validate_valid_composition(self, client: AsyncClient, sample_composition_data: dict):

        """Test validating valid composition HTML."""

        response = await client.post(

            "/api/compositions/validate",

            json={"html_content": sample_composition_data["html_content"]},

        )

        assert response.status_code == 200

        data = response.json()

        assert data["valid"] is True

        assert data["errors"] == []



    async def test_validate_invalid_composition(self, client: AsyncClient, invalid_composition_html: str):

        """Test validating invalid composition HTML returns errors."""

        response = await client.post(

            "/api/compositions/validate",

            json={"html_content": invalid_composition_html},

        )

        assert response.status_code == 200

        data = response.json()

        assert data["valid"] is False

        assert len(data["errors"]) > 0

        assert any("data-composition-id" in e for e in data["errors"])





class TestRenderJobs:

    """Tests for render job endpoints."""



    async def test_create_render_job(self, client: AsyncClient, sample_composition_data: dict):

        """Test creating a render job."""

        create_resp = await client.post("/api/compositions", json=sample_composition_data)

        comp_id = create_resp.json()["id"]



        render_config = {"format": "mp4", "quality": "high"}

        response = await client.post(f"/api/compositions/{comp_id}/render", json=render_config)

        assert response.status_code == 201

        data = response.json()

        assert data["composition_id"] == comp_id

        assert data["status"] == "pending"

        assert data["format"] == "mp4"

        assert data["quality"] == "high"

        assert "id" in data



    async def test_create_render_job_invalid_format(self, client: AsyncClient, sample_composition_data: dict):

        """Test creating render job with invalid format."""

        create_resp = await client.post("/api/compositions", json=sample_composition_data)

        comp_id = create_resp.json()["id"]



        render_config = {"format": "avi", "quality": "high"}

        response = await client.post(f"/api/compositions/{comp_id}/render", json=render_config)

        assert response.status_code == 422

    async def test_create_render_job_composition_not_found(self, client: AsyncClient):

        """Test creating render job for non-existent composition."""

        render_config = {"format": "mp4", "quality": "high"}

        response = await client.post("/api/compositions/non-existent/render", json=render_config)

        assert response.status_code == 404



    async def test_list_render_jobs(self, client: AsyncClient, sample_composition_data: dict):

        """Test listing render jobs for a composition."""

        create_resp = await client.post("/api/compositions", json=sample_composition_data)

        comp_id = create_resp.json()["id"]



        await client.post(f"/api/compositions/{comp_id}/render", json={"format": "mp4"})

        await client.post(f"/api/compositions/{comp_id}/render", json={"format": "webm"})



        response = await client.get(f"/api/compositions/{comp_id}/renders")

        assert response.status_code == 200

        data = response.json()

        assert len(data) == 2



    async def test_get_render_job(self, client: AsyncClient, sample_composition_data: dict):

        """Test getting a specific render job."""

        create_resp = await client.post("/api/compositions", json=sample_composition_data)

        comp_id = create_resp.json()["id"]



        render_resp = await client.post(f"/api/compositions/{comp_id}/render", json={"format": "mp4"})

        render_id = render_resp.json()["id"]



        response = await client.get(f"/api/compositions/renders/{render_id}")

        assert response.status_code == 200

        data = response.json()

        assert data["id"] == render_id



    async def test_download_render_not_found(self, client: AsyncClient):

        """Test downloading non-existent render job returns 404."""

        response = await client.get("/api/compositions/renders/non-existent/download")

        assert response.status_code == 404



    async def test_download_render_completed(self, client: AsyncClient, sample_composition_data: dict):

        """Test downloading completed render job returns file."""

        create_resp = await client.post("/api/compositions", json=sample_composition_data)

        comp_id = create_resp.json()["id"]



        render_resp = await client.post(f"/api/compositions/{comp_id}/render", json={"format": "mp4"})

        render_id = render_resp.json()["id"]



        # Wait for background task to complete (it runs fast with placeholder frames)

        import asyncio

        await asyncio.sleep(0.5)



        # Check status - should be completed

        status_resp = await client.get(f"/api/compositions/renders/{render_id}")

        assert status_resp.json()["status"] == "completed"



        # Download should work for completed job

        response = await client.get(f"/api/compositions/renders/{render_id}/download")

        assert response.status_code == 200

        assert response.headers["content-type"] == "video/mp4"



    async def test_cancel_render_job_pending(self, client: AsyncClient, sample_composition_data: dict):

        """Test cancelling a pending render job."""

        create_resp = await client.post("/api/compositions", json=sample_composition_data)

        comp_id = create_resp.json()["id"]



        render_resp = await client.post(f"/api/compositions/{comp_id}/render", json={"format": "mp4"})

        render_id = render_resp.json()["id"]



        # Cancel the render job (may be pending or running by now)

        response = await client.post(f"/api/compositions/renders/{render_id}/cancel")

        # Accept 200 (cancelled) or 400 (already completed/failed)

        if response.status_code == 200:

            data = response.json()

            assert data["status"] == "cancelled"

            assert data["error_message"] == "Cancelled by user"

        else:

            # Job completed too fast to cancel - verify it's completed

            assert response.status_code == 400

            status_resp = await client.get(f"/api/compositions/renders/{render_id}")

            assert status_resp.json()["status"] in ("completed", "failed")



    async def test_cancel_render_job_not_found(self, client: AsyncClient):

        """Test cancelling non-existent render job returns 404."""

        response = await client.post("/api/compositions/renders/non-existent/cancel")

        assert response.status_code == 404



    async def test_cancel_render_job_already_completed(self, client: AsyncClient, sample_composition_data: dict):

        """Test cancelling a completed render job returns 400."""

        create_resp = await client.post("/api/compositions", json=sample_composition_data)

        comp_id = create_resp.json()["id"]



        render_resp = await client.post(f"/api/compositions/{comp_id}/render", json={"format": "mp4"})

        render_id = render_resp.json()["id"]



        # Wait for background task to complete

        import asyncio

        await asyncio.sleep(1.0)



        # Try to cancel - should fail

        response = await client.post(f"/api/compositions/renders/{render_id}/cancel")

        assert response.status_code == 400

        assert "Cannot cancel render job with status: completed" in response.json()["detail"]









class TestTemplates:

    """Tests for composition template endpoints."""



    async def test_create_template(self, client: AsyncClient, sample_template_data: dict):

        """Test creating a template."""

        response = await client.post("/api/compositions/templates", json=sample_template_data)

        assert response.status_code == 201

        data = response.json()

        assert data["name"] == sample_template_data["name"]

        assert data["category"] == sample_template_data["category"]

        assert "id" in data



    async def test_create_template_duplicate_name(self, client: AsyncClient, sample_template_data: dict):

        """Test creating template with duplicate name fails."""

        await client.post("/api/compositions/templates", json=sample_template_data)

        response = await client.post("/api/compositions/templates", json=sample_template_data)

        assert response.status_code == 400  # Unique constraint violation



    async def test_list_templates(self, client: AsyncClient, sample_template_data: dict):

        """Test listing templates."""

        await client.post("/api/compositions/templates", json={**sample_template_data, "name": "Template 1"})

        await client.post("/api/compositions/templates", json={**sample_template_data, "name": "Template 2", "category": "transitions"})



        response = await client.get("/api/compositions/templates")

        assert response.status_code == 200

        data = response.json()

        assert len(data) == 2



    async def test_list_templates_by_category(self, client: AsyncClient, sample_template_data: dict):

        """Test listing templates filtered by category."""

        await client.post("/api/compositions/templates", json={**sample_template_data, "name": "Template 1", "category": "titles"})

        await client.post("/api/compositions/templates", json={**sample_template_data, "name": "Template 2", "category": "transitions"})



        response = await client.get("/api/compositions/templates?category=titles")

        assert response.status_code == 200

        data = response.json()

        assert len(data) == 1

        assert data[0]["category"] == "titles"



    async def test_get_template(self, client: AsyncClient, sample_template_data: dict):

        """Test getting a template by ID."""

        create_resp = await client.post("/api/compositions/templates", json=sample_template_data)

        template_id = create_resp.json()["id"]



        response = await client.get(f"/api/compositions/templates/{template_id}")

        assert response.status_code == 200

        data = response.json()

        assert data["id"] == template_id



    async def test_get_template_not_found(self, client: AsyncClient):

        """Test getting non-existent template returns 404."""

        response = await client.get("/api/compositions/templates/non-existent")

        assert response.status_code == 404













class TestAgentAPI:

    """Tests for agent-friendly composition creation API."""



    async def test_create_composition_via_agent_endpoint(self, client: AsyncClient, sample_composition_data: dict):

        """Test creating a composition via the agent-friendly JSON endpoint."""

        agent_data = {

            "name": "Agent Test Composition",

            "html_content": "<div data-composition-id='agent-test' data-start='0' data-duration='10' data-width='1920' data-height='1080' data-fps='30'></div>",

        }

        response = await client.post("/api/compositions/agent", json=agent_data)

        assert response.status_code == 201

        data = response.json()

        assert data["name"] == "Agent Test Composition"

        assert data["html_content"] == "<div data-composition-id='agent-test' data-start='0' data-duration='10' data-width='1920' data-height='1080' data-fps='30'></div>"

        assert "id" in data

        assert "created_at" in data



    async def test_create_composition_via_agent_endpoint_duplicate_name(self, client: AsyncClient, sample_composition_data: dict):

        """Test creating a composition with duplicate name via agent endpoint fails."""

        # First creation

        agent_data = {

            "name": "Duplicate Name",

            "html_content": "<div data-composition-id='first' data-start='0' data-duration='10' data-width='1920' data-height='1080' data-fps='30'></div>",

        }

        response = await client.post("/api/compositions/agent", json=agent_data)

        assert response.status_code == 201

        # Second creation with same name should fail

        response = await client.post("/api/compositions/agent", json=agent_data)

        assert response.status_code == 409  # Conflict

        error = response.json()

        assert "already exists" in error["detail"]



    async def test_create_composition_via_agent_endpoint_invalid_html(self, client: AsyncClient):

        """Test creating composition with invalid HTML via agent endpoint fails."""

        agent_data = {

            "name": "Invalid HTML",

            "html_content": "<div>No required attributes</div>",

        }

        response = await client.post("/api/compositions/agent", json=agent_data)

        assert response.status_code == 400

        error = response.json()

        assert "errors" in error["detail"]

        assert any("data-composition-id" in e for e in error["detail"]["errors"])



    async def test_create_composition_via_agent_endpoint_with_metadata(self, client: AsyncClient):

        """Test creating composition via agent endpoint with metadata (css_content, js_content)."""

        agent_data = {

            "name": "Agent Composition with Metadata",

            "html_content": "<div data-composition-id='agent-meta' data-start='0' data-duration='5' data-width='1920' data-height='1080' data-fps='30'></div>",

            "metadata": {

                "css_content": ".box { width: 100px; height: 100px; background: blue; }",

                "js_content": "function init() { console.log('init'); }",

            },

        }

        response = await client.post("/api/compositions/agent", json=agent_data)

        assert response.status_code == 201

        data = response.json()

        assert data["name"] == "Agent Composition with Metadata"

        assert data["html_content"] == "<div data-composition-id='agent-meta' data-start='0' data-duration='5' data-width='1920' data-height='1080' data-fps='30'></div>"

        assert "id" in data

        assert "created_at" in data

        # Verify css_content and js_content are stored via metadata

        assert data.get("css_content") == ".box { width: 100px; height: 100px; background: blue; }"

        assert data.get("js_content") == "function init() { console.log('init'); }"





async def test_create_composition_via_agent_endpoint_with_metadata(self, client: AsyncClient):

    """Test creating composition via agent endpoint with metadata (css_content, js_content)."""

    agent_data = {

        "name": "Agent Composition with Metadata",

        "html_content": "<div data-composition-id='agent-meta' data-start='0' data-duration='5' data-width='1920' data-height='1080' data-fps='30'></div>",

        "metadata": {

            "css_content": ".box { width: 100px; height: 100px; background: blue; }",

            "js_content": "function init() { console.log('init'); }",

        },

    }

    response = await client.post("/api/compositions/agent", json=agent_data)

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Agent Composition with Metadata"

    assert data["html_content"] == "<div data-composition-id='agent-meta' data-start='0' data-duration='5' data-width='1920' data-height='1080' data-fps='30'></div>"

    assert "id" in data

    assert "created_at" in data

    # Verify css_content and js_content are stored via metadata

    assert data.get("css_content") == ".box { width: 100px; height: 100px; background: blue; }"

    assert data.get("js_content") == "function init() { console.log('init'); }"



    async def test_create_batch_render_jobs(self, client: AsyncClient, sample_composition_data: dict):
        """Test creating multiple render jobs via batch endpoint."""
        # First create a composition to render
        composition_data = {
            "name": "Batch Test Composition",
            "html_content": "<div data-composition-id='batch-test' data-start='0' data-duration='5' data-width='1920' data-height='1080' data-fps='30'></div>",
        }
        compose_response = await client.post("/api/compositions", json=composition_data)
        assert compose_response.status_code == 201
        composition = compose_response.json()
        composition_id = composition["id"]

        # Create batch render request
        batch_data = {
            "render_jobs": [
                {
                    "composition_id": composition_id,
                    "format": "mp4",
                    "quality": "high",
                },
                {
                    "composition_id": composition_id,
                    "format": "webm",
                },
            ]
        }

        response = await client.post("/api/compositions/batch-render", json=batch_data)
        assert response.status_code == 201
        data = response.json()
        assert data["created"] == 2
        assert len(data["render_job_ids"]) == 2
        assert all(job_id for job_id in data["render_job_ids"])

    async def test_create_batch_render_jobs_with_invalid_composition(self, client: AsyncClient, sample_composition_data: dict):
        """Test creating batch render with non-existent composition ID."""
        batch_data = {
            "render_jobs": [
                {
                    "composition_id": "non-existent-id",
                    "format": "mp4",
                },
                {
                    "composition_id": "another-non-existent-id",
                    "format": "webm",
                },
            ]
        }

        response = await client.post("/api/compositions/batch-render", json=batch_data)
        assert response.status_code == 201
        data = response.json()
        assert data["created"] == 0
        assert data["failed"] == 2
        assert len(data["render_job_ids"]) == 0
