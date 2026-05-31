from pydantic import BaseModel, Field


class DatasetCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = None


class TrainingTaskCreateRequest(BaseModel):
    epochs: int = Field(3, ge=1, le=200)
    batch_size: int = Field(2, ge=1, le=64)
    learning_rate: float = Field(2e-5, gt=0)
    image_size: int = Field(256, ge=64, le=512)
    test_mode: bool = True
    name: str | None = None


class ModelRegisterRequest(BaseModel):
    run_id: str = Field(..., description="finetuned 子目录名，如 segformer_ucmerced_20260522_142858")


class ModelActivateRequest(BaseModel):
    run_id: str
    alias: str = "current-production"
