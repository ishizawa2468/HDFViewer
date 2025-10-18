"""Utility helpers for working with HDF5 files.

The :class:`HDFTreeHandler` class is a backend friendly rewrite of the
original Streamlit specific helper.  It provides a compact API for
building tree structures, describing datasets and exporting slices in a
format that is easy to expose through FastAPI endpoints.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import h5py
import numpy as np


@dataclass
class DatasetMetadata:
    """Description of a dataset returned by :class:`HDFTreeHandler`."""

    path: str
    dtype: str
    shape: list[int]
    ndim: int
    size: int


class HDFTreeHandler:
    """Analyse and extract data from a HDF5 file."""

    def __init__(self, file_path: str | Path) -> None:
        path = Path(file_path).expanduser().resolve()
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        if not h5py.is_hdf5(path):
            raise ValueError(f"File is not a valid HDF5 file: {path}")
        self.file_path = path

    # ------------------------------------------------------------------
    # Tree handling
    # ------------------------------------------------------------------
    def build_tree(self) -> list[dict[str, Any]]:
        """Return a nested dictionary representation of the file.

        The structure is tailored to be consumed by the Ant Design Tree
        component on the frontend.  Each node contains the keys ``key``
        (absolute path inside the file), ``title`` (short name), ``type``
        (``group`` or ``dataset``) and a ``children`` array.
        """

        with h5py.File(self.file_path, "r") as handle:
            return self._walk_group(handle, parent_path="")

    def _walk_group(self, group: h5py.Group, parent_path: str) -> list[dict[str, Any]]:
        nodes: list[dict[str, Any]] = []
        for name, item in group.items():
            path = f"{parent_path}/{name}" if parent_path else f"/{name}"
            node: dict[str, Any] = {
                "key": path,
                "title": name or "/",
                "type": "group" if isinstance(item, h5py.Group) else "dataset",
                "children": [],
            }
            if isinstance(item, h5py.Group):
                node["children"] = self._walk_group(item, path)
            else:
                node["shape"] = list(item.shape)
                node["dtype"] = str(item.dtype)
            nodes.append(node)
        return nodes

    # ------------------------------------------------------------------
    # Dataset helpers
    # ------------------------------------------------------------------
    def describe_dataset(self, dataset_path: str) -> DatasetMetadata:
        """Return metadata for a dataset inside the file."""

        with h5py.File(self.file_path, "r") as handle:
            dataset = self._get_dataset(handle, dataset_path)
            return DatasetMetadata(
                path=dataset.name,
                dtype=str(dataset.dtype),
                shape=list(dataset.shape),
                ndim=dataset.ndim,
                size=int(dataset.size),
            )

    def fetch_dataset_values(
        self, dataset_path: str, *, slice_index: int | None = None, limit: int | None = 10_000
    ) -> dict[str, Any]:
        """Return dataset values in a JSON serialisable format.

        ``limit`` constrains the number of flattened elements returned to
        avoid transferring huge payloads.  Multi-dimensional arrays are
        returned as nested Python lists.
        """

        with h5py.File(self.file_path, "r") as handle:
            dataset = self._get_dataset(handle, dataset_path)
            data: np.ndarray
            used_slice: int | None = None

            if dataset.ndim == 0:
                data = np.asarray(dataset[()])
            elif dataset.ndim == 1:
                data = dataset[()]
            elif dataset.ndim == 2:
                data = dataset[()]
            elif dataset.ndim == 3:
                used_slice = slice_index or 0
                if not 0 <= used_slice < dataset.shape[0]:
                    raise ValueError(
                        f"slice_index must be between 0 and {dataset.shape[0] - 1}, got {slice_index}"
                    )
                data = dataset[used_slice]
            else:
                raise ValueError(
                    f"Datasets with ndim={dataset.ndim} are not supported for direct download."
                )

            if limit is not None and data.size > limit:
                ratio = limit / data.size
                if dataset.ndim == 1:
                    step = max(int(1 / ratio), 1)
                    data = data[::step]
                elif dataset.ndim == 2:
                    row_step = max(int(np.ceil(data.shape[0] / np.sqrt(limit))), 1)
                    col_step = max(int(np.ceil(data.shape[1] / np.sqrt(limit))), 1)
                    data = data[::row_step, ::col_step]
                # ndim == 0 does not need limiting

            return {
                "path": dataset.name,
                "ndim": dataset.ndim if dataset.ndim != 3 else 2,
                "values": _to_native(data),
                "slice_index": used_slice,
                "original_ndim": dataset.ndim,
                "original_shape": list(dataset.shape),
            }

    def export_csv(self, dataset_path: str) -> str:
        """Return the dataset as CSV text (supports 1D and 2D datasets)."""

        with h5py.File(self.file_path, "r") as handle:
            dataset = self._get_dataset(handle, dataset_path)
            if dataset.ndim == 0 or dataset.ndim > 2:
                raise ValueError("CSV export is only available for 1D or 2D datasets.")
            array = np.asarray(dataset[()])
            return _array_to_csv(array)

    # ------------------------------------------------------------------
    def _get_dataset(self, handle: h5py.File, dataset_path: str) -> h5py.Dataset:
        if dataset_path not in handle:
            raise KeyError(f"'{dataset_path}' does not exist inside the file.")
        obj = handle[dataset_path]
        if not isinstance(obj, h5py.Dataset):
            raise TypeError(f"'{dataset_path}' is not a dataset.")
        return obj


def _to_native(array: np.ndarray | np.generic) -> Any:
    """Convert numpy arrays or scalars into native Python lists."""

    if isinstance(array, np.generic):
        return array.item()
    if array.ndim == 0:
        return array.item()
    return array.tolist()


def _array_to_csv(array: np.ndarray) -> str:
    from io import StringIO

    buffer = StringIO()
    np.savetxt(buffer, array, delimiter=",")
    return buffer.getvalue()
