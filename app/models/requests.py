"""Pydantic models for API requests."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class TemplatePathPayload(BaseModel):
    path: str = Field(..., description="File system path of the HDF5 file")


class FilePathPayload(BaseModel):
    file_path: str = Field(..., min_length=1, description="Absolute or relative path to an HDF5 file")


class DatasetRequestPayload(FilePathPayload):
    dataset_path: str = Field(..., min_length=1, description="Internal HDF5 path of the dataset")
    slice_index: Optional[int] = Field(
        default=None,
        ge=0,
        description="Optional slice index for three-dimensional datasets",
    )
