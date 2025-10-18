"""Pydantic models for API responses."""

from __future__ import annotations

from typing import Any, List, Optional

from pydantic import BaseModel, Field


class TreeNode(BaseModel):
    key: str = Field(..., description="Absolute path of the node inside the HDF5 file")
    title: str = Field(..., description="Short name displayed in the UI")
    type: str = Field(..., description="Either 'group' or 'dataset'")
    children: List["TreeNode"] = Field(default_factory=list)
    shape: Optional[List[int]] = None
    dtype: Optional[str] = None


class TemplateListResponse(BaseModel):
    paths: List[str]


class DatasetMetadataResponse(BaseModel):
    path: str
    dtype: str
    shape: List[int]
    ndim: int
    size: int


class DatasetValuesResponse(BaseModel):
    path: str
    ndim: int
    values: list[Any]
    slice_index: Optional[int] = None
    original_ndim: int
    original_shape: List[int]


TreeNode.model_rebuild()
