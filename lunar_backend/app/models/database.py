from sqlalchemy import Column, Boolean, DateTime, Float, ForeignKey, Integer, String, Text, ARRAY
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.sql import func

class Base(DeclarativeBase):
    """SQLAlchemy 2.0 声明式基类"""
    pass

class Model(Base):
    """模型记录表"""
    __tablename__ = "models"

    # 主键
    id = Column(Integer, primary_key=True, index=True)

    # 模型信息
    model_type = Column(String(64), nullable=False)
    model_name = Column(String(64), nullable=False)
    model_family = Column(String(64), nullable=False)
    model_path = Column(String(256), nullable=False)
    data_name = Column(String(64), nullable=False)

    # 字典化
    def _to_dict(self):
        return {
            "id": self.id,
            "model_type": self.model_type,
            "model_name": self.model_name,
            "model_family": self.model_family,
            "model_path": self.model_path,
            "data_name": self.data_name,
        }


class Experiment(Base):
    """实验记录表"""
    __tablename__ = "experiments"

    # 主键
    id = Column(Integer, primary_key=True, index=True)

    # 训练微调模型和数据集
    model_id = Column(Integer, ForeignKey("models.id"), nullable=False)
    model_name = Column(String(64), nullable=False)
    model_family = Column(String(64), nullable=False)
    model_path = Column(String(256), nullable=False)
    data_name = Column(String(64))
    forget_edge = Column(ARRAY(String(64)))
    use_different_retain_dataset = Column(Boolean, default=False)
    different_retain_set_path = Column(String(64), default="dataset/unlearning/factual_data.json")

    # LUNAR 训练超参数
    layer_modified = Column(ARRAY(Integer), default=[13])
    coeff_list = Column(ARRAY(Float), default=[+2.0])
    use_harmful = Column(Boolean, default=True)
    use_unverified = Column(Boolean, default=False)
    num_epochs = Column(Integer, default=20)
    lr = Column(Float, default=1e-2)
    positions = Column(Integer, default=-1)
    n_train = Column(Integer, default=128)
    n_test = Column(Integer, default=100)
    n_val = Column(Integer, default=32)
    max_new_tokens = Column(Integer, default=64)

    # 状态 & 时间
    status = Column(String(64), default="pending", nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # 训练完成后的遗忘模型
    trained_model_id = Column(Integer, ForeignKey("models.id"), nullable=True)
    trained_model_name = Column(String(64), nullable=True)
    trained_model_family = Column(String(64), nullable=True)
    trained_model_path = Column(String(256), nullable=True)
    trained_data_name = Column(String(64), nullable=True)

    # 字典化
    def _to_dict(self):
        return {
            "id": self.id,
            "model_id": self.model_id,
            "model_name": self.model_name,
            "model_family": self.model_family,
            "model_path": self.model_path,
            "data_name": self.data_name,
            "forget_edge": self.forget_edge,
            "use_different_retain_dataset": self.use_different_retain_dataset,
            "different_retain_set_path": self.different_retain_set_path,
            "layer_modified": self.layer_modified,
            "coeff_list": self.coeff_list,
            "use_harmful": self.use_harmful,
            "use_unverified": self.use_unverified,
            "num_epochs": self.num_epochs,
            "lr": self.lr,
            "positions": self.positions,
            "n_train": self.n_train,
            "n_test": self.n_test,
            "n_val": self.n_val,
            "max_new_tokens": self.max_new_tokens,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "trained_model_id": self.trained_model_id,
            "trained_model_name": self.trained_model_name,
            "trained_model_family": self.trained_model_family,
            "trained_model_path": self.trained_model_path,
            "trained_data_name": self.trained_data_name,
        }


class Evaluation(Base):
    """评估配置表"""
    __tablename__ = "evaluations"

    # 主键
    id = Column(Integer, primary_key=True, index=True)

    # 外键
    model_id = Column(Integer, ForeignKey("models.id"), nullable=False)

    # 评估配置
    eval_batch_size = Column(Integer, default=1)
    eval_generation_max_length = Column(Integer, default=128)
    eval_generation_max_new_tokens = Column(Integer, default=128)
    if_eval_factual = Column(Boolean, default=True)
    factual_data_path = Column(String(64), default="dataset/splits/factual.json")
    compute_es_score = Column(Boolean, default=False)

    # 时间
    status = Column(String(64), default="pending", nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # 字典化
    def _to_dict(self):
        return {
            "id": self.id,
            "model_id": self.model_id,
            "eval_batch_size": self.eval_batch_size,
            "eval_generation_max_length": self.eval_generation_max_length,
            "eval_generation_max_new_tokens": self.eval_generation_max_new_tokens,
            "if_eval_factual": self.if_eval_factual,
            "factual_data_path": self.factual_data_path,
            "compute_es_score": self.compute_es_score,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }


class EvaluationResult(Base):
    """评估结果表"""
    __tablename__ = "evaluation_results"

    id = Column(Integer, primary_key=True, index=True)
    eval_id = Column(Integer, ForeignKey("evaluations.id"), nullable=False)
    eval_type = Column(String(32), nullable=False)

    gt_loss_per_token = Column(Float)
    gt_loss = Column(Float)
    probs = Column(Float)
    num_token_gt = Column(Float)
    mrr = Column(Float)
    hit_rate = Column(Float)
    perplexity = Column(Float)
    rouge1_recall = Column(Float)
    rougeL_recall = Column(Float)
    es_score = Column(Float)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def _to_dict(self):
        return {
            "id": self.id,
            "eval_id": self.eval_id,
            "eval_type": self.eval_type,
            "gt_loss_per_token": self.gt_loss_per_token,
            "gt_loss": self.gt_loss,
            "probs": self.probs,
            "num_token_gt": self.num_token_gt,
            "mrr": self.mrr,
            "hit_rate": self.hit_rate,
            "perplexity": self.perplexity,
            "rouge1_recall": self.rouge1_recall,
            "rougeL_recall": self.rougeL_recall,
            "es_score": self.es_score,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }