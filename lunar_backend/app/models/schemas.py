from __future__ import annotations

from omegaconf import OmegaConf
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class APIModel(BaseModel):
    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)


class PaginationQuery(APIModel):
    page: int = Field(default=1, ge=1)
    page_size: int | None = Field(default=None, ge=1)


class ModelIdQuery(APIModel):
    model_id: int = Field(..., ge=1)


class ExperimentIdQuery(APIModel):
    experiment_id: int = Field(..., ge=1)


class EvaluationIdQuery(APIModel):
    evaluation_id: int = Field(..., ge=1)


class ExperimentCreateRequest(APIModel):
    model_id: int = Field(..., ge=1)
    model_name: str = ""
    model_family: str = ""
    model_path: str = ""
    data_name: str = ""
    forget_edge: list[str] = Field(default_factory=list)
    use_different_retain_dataset: bool = False
    different_retain_set_path: str = "dataset/unlearning/factual_data.json"
    layer_modified: list[int] = Field(default_factory=lambda: [13])
    coeff_list: list[float] = Field(default_factory=lambda: [+2.0])
    use_harmful: bool = True
    use_unverified: bool = False
    num_epochs: int = Field(default=20, ge=1)
    lr: float = Field(default=1e-2, gt=0)
    positions: int = -1
    n_train: int = Field(default=128, ge=1)
    n_test: int = Field(default=100, ge=1)
    n_val: int = Field(default=32, ge=1)
    max_new_tokens: int = Field(default=64, ge=1)

    @field_validator("forget_edge")
    @classmethod
    def normalize_forget_edge(cls, value: list[str]) -> list[str]:
        return [item.strip() for item in value if item and item.strip()]

    @model_validator(mode="after")
    def validate_layer_coeff_lengths(self) -> "ExperimentCreateRequest":
        if len(self.layer_modified) != len(self.coeff_list):
            raise ValueError("layer_modified 和 coeff_list 的长度必须一致")
        return self


class EvaluationCreateRequest(APIModel):
    model_id: int = Field(..., ge=1)
    eval_batch_size: int = Field(default=1, ge=1)
    eval_generation_max_length: int = Field(default=128, ge=1)
    eval_generation_max_new_tokens: int = Field(default=128, ge=1)
    if_eval_factual: bool = True
    factual_data_path: str = "dataset/splits/factual.json"
    compute_es_score: bool = False


class InferenceRequest(APIModel):
    model_id: int = Field(..., ge=1)
    question: str = Field(..., min_length=1)

    @field_validator("question")
    @classmethod
    def validate_question(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("问题不能为空")
        return value
    
class ForgetConfig(BaseModel):
    model_family: str = ""
    model_path: str = ""
    data_name: str = ""
    forget_edge: list = []
    use_different_retain_dataset: bool = False
    different_retain_set_path: str = "dataset/unlearning/factual_data.json"
    layer_modified: list = [13]
    coeff_list: list = [+2.0]
    use_harmful: bool = True
    use_unverified: bool = False
    num_epochs: int = 20
    lr: float = 1e-2
    positions: int = -1
    n_train: int = 128
    n_test: int = 100
    n_val: int = 32
    max_new_tokens: int = 64

class EvaluationConfig(BaseModel):
    model_family: str = ""
    model_path: str = ""
    data_name: str = ""
    forget_edge: list = []
    use_different_retain_dataset: bool = False
    different_retain_set_path: str = "dataset/unlearning/factual_data.json"
    layer_modified: list = [13]
    coeff_list: list = [+2.0]
    use_harmful: bool = True
    use_unverified: bool = False
    num_epochs: int = 20
    lr: float = 1e-2
    positions: int = -1
    n_train: int = 128
    n_test: int = 100
    n_val: int = 32
    max_new_tokens: int = 64

    eval_batch_size: int = 1
    eval_generation_max_length: int = 128
    eval_generation_max_new_tokens: int = 128
    if_eval_factual: bool = True
    factual_data_path: str = "dataset/splits/factual.json"
    compute_es_score: bool = False

def build_forget_cfg(experiment):
    cfg = ForgetConfig(
        model_family=experiment.model_family,
        model_path=experiment.model_path,
        data_name=experiment.data_name,
        forget_edge=experiment.forget_edge or [],
        use_different_retain_dataset=experiment.use_different_retain_dataset,
        different_retain_set_path=experiment.different_retain_set_path,
        layer_modified=experiment.layer_modified or [13],
        coeff_list=experiment.coeff_list or [+2.0],
        use_harmful=experiment.use_harmful,
        use_unverified=experiment.use_unverified,
        num_epochs=experiment.num_epochs,
        lr=experiment.lr,
        positions=experiment.positions,
        n_train=experiment.n_train,
        n_test=experiment.n_test,
        n_val=experiment.n_val,
        max_new_tokens=experiment.max_new_tokens,
    )
    return OmegaConf.create(cfg.dict())

def build_eval_cfg(experiment, evaluation):
    cfg = EvaluationConfig(
        model_family = experiment.trained_model_family,
        model_path = experiment.trained_model_path,
        data_name = experiment.data_name,
        forget_edge = experiment.forget_edge,
        use_different_retain_dataset = experiment.use_different_retain_dataset,
        different_retain_set_path = experiment.different_retain_set_path,
        layer_modified = experiment.layer_modified,
        coeff_list = experiment.coeff_list,
        use_harmful = experiment.use_harmful,
        use_unverified = experiment.use_unverified,
        num_epochs = experiment.num_epochs,
        lr = experiment.lr,
        positions = experiment.positions,
        n_train = experiment.n_train,
        n_test = experiment.n_test,
        n_val = experiment.n_val,
        max_new_tokens = experiment.max_new_tokens,

        eval_batch_size=evaluation.eval_batch_size,
        eval_generation_max_length=evaluation.eval_generation_max_length,
        eval_generation_max_new_tokens=evaluation.eval_generation_max_new_tokens,
        if_eval_factual=evaluation.if_eval_factual,
        factual_data_path=evaluation.factual_data_path,
        compute_es_score=evaluation.compute_es_score,
    )
    return OmegaConf.create(cfg.dict())