from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from threading import Lock
from uuid import uuid4

import pandas as pd

from .models import DatasetInfo


@dataclass
class StoredDataset:
    frame: pd.DataFrame
    info: DatasetInfo
    created_at: datetime


class DatasetStore:
    """Small, process-local store. Uploaded workbooks never touch disk."""

    def __init__(self, maximum: int = 12, ttl_minutes: int = 60) -> None:
        self.maximum = maximum
        self.ttl = timedelta(minutes=ttl_minutes)
        self._items: OrderedDict[str, StoredDataset] = OrderedDict()
        self._lock = Lock()

    def put(self, frame: pd.DataFrame, info: DatasetInfo) -> StoredDataset:
        with self._lock:
            self._prune()
            dataset_id = uuid4().hex
            info.id = dataset_id
            item = StoredDataset(frame=frame, info=info, created_at=datetime.now(timezone.utc))
            self._items[dataset_id] = item
            while len(self._items) > self.maximum:
                self._items.popitem(last=False)
            return item

    def get(self, dataset_id: str) -> StoredDataset | None:
        with self._lock:
            self._prune()
            item = self._items.get(dataset_id)
            if item:
                self._items.move_to_end(dataset_id)
            return item

    def _prune(self) -> None:
        cutoff = datetime.now(timezone.utc) - self.ttl
        expired = [key for key, item in self._items.items() if item.created_at < cutoff]
        for key in expired:
            self._items.pop(key, None)

