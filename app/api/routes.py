"""FastAPI routes for the HDF Viewer backend."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.core.security import verify_api_key
from app.models.requests import DatasetRequestPayload, FilePathPayload, TemplatePathPayload
from app.models.responses import (
    DatasetMetadataResponse,
    DatasetValuesResponse,
    TemplateListResponse,
    TreeNode,
)
from app.services.hdf_tree_handler import HDFTreeHandler
from app.services.templates import add_template, delete_template, load_templates

router = APIRouter(prefix="/api", tags=["HDF Viewer"], dependencies=[Depends(verify_api_key)])


@router.get("/health", summary="Service health check")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/templates", response_model=TemplateListResponse, summary="List registered templates")
def list_templates() -> TemplateListResponse:
    return TemplateListResponse(paths=load_templates())


@router.post(
    "/templates",
    response_model=TemplateListResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new template path",
)
def create_template(payload: TemplatePathPayload) -> TemplateListResponse:
    paths = add_template(payload.path)
    return TemplateListResponse(paths=paths)


@router.delete("/templates", response_model=TemplateListResponse, summary="Remove a template path")
def remove_template(payload: TemplatePathPayload) -> TemplateListResponse:
    paths = delete_template(payload.path)
    return TemplateListResponse(paths=paths)


@router.post(
    "/hdf/tree",
    response_model=list[TreeNode],
    summary="Generate a tree representation for the provided HDF5 file",
)
def get_hdf_tree(payload: FilePathPayload) -> list[TreeNode]:
    try:
        handler = HDFTreeHandler(payload.file_path)
        tree = handler.build_tree()
        return [TreeNode(**node) for node in tree]
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.post(
    "/hdf/dataset/metadata",
    response_model=DatasetMetadataResponse,
    summary="Read dataset metadata",
)
def get_dataset_metadata(payload: DatasetRequestPayload) -> DatasetMetadataResponse:
    try:
        handler = HDFTreeHandler(payload.file_path)
        meta = handler.describe_dataset(payload.dataset_path)
        return DatasetMetadataResponse(**meta.__dict__)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except TypeError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.post(
    "/hdf/dataset/data",
    response_model=DatasetValuesResponse,
    summary="Fetch dataset values for visualisation",
)
def get_dataset_values(payload: DatasetRequestPayload) -> DatasetValuesResponse:
    try:
        handler = HDFTreeHandler(payload.file_path)
        values = handler.fetch_dataset_values(payload.dataset_path, slice_index=payload.slice_index)
        return DatasetValuesResponse(**values)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except (KeyError, TypeError) as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.post(
    "/hdf/dataset/csv",
    summary="Download dataset values as CSV",
    response_class=Response,
)
def download_dataset_csv(payload: DatasetRequestPayload) -> Response:
    try:
        handler = HDFTreeHandler(payload.file_path)
        csv_data = handler.export_csv(payload.dataset_path)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except (KeyError, TypeError) as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    headers = {"Content-Disposition": f"attachment; filename={payload.dataset_path.strip('/').replace('/', '_') or 'dataset'}.csv"}
    return Response(content=csv_data, media_type="text/csv", headers=headers)
