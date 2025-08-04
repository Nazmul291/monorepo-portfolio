from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from datetime import datetime, timezone
from enum import Enum

class DataType(Enum):
    NUMERIC = "numeric"
    CATEGORICAL = "categorical"
    DATETIME = "datetime"
    TEXT = "text"
    BOOLEAN = "boolean"

class AnalysisType(Enum):
    DESCRIPTIVE = "descriptive"
    CORRELATION = "correlation"
    REGRESSION = "regression"
    CLUSTERING = "clustering"
    TIME_SERIES = "time_series"
    CLASSIFICATION = "classification"

@dataclass
class DataColumn:
    name: str
    dtype: DataType
    nullable: bool = True
    unique_values: Optional[int] = None
    missing_count: int = 0
    sample_values: List[Any] = field(default_factory=list)

@dataclass
class Dataset:
    id: str
    name: str
    columns: List[DataColumn]
    row_count: int
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    file_path: Optional[str] = None
    file_size: Optional[int] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class AnalysisRequest:
    dataset_id: str
    analysis_type: AnalysisType
    parameters: Dict[str, Any]
    columns: Optional[List[str]] = None
    filters: Optional[Dict[str, Any]] = None

@dataclass
class AnalysisResult:
    request_id: str
    dataset_id: str
    analysis_type: AnalysisType
    results: Dict[str, Any]
    execution_time: float
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)