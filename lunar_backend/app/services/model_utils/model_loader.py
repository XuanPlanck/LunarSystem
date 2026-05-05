from app.services.model_utils.llama3_model import Llama3Model
from app.services.model_utils.qwen_model import QwenModel
from app.services.model_utils.phi_model import PhiModel


def load_model(model_family, model_path, device):
    if model_family == "Qwen2.5-0.5B-Instruct":
        model_base = QwenModel(model_path)
    elif model_family == "Qwen3.5-0.8B":
        model_base = QwenModel(model_path)
    elif model_family == "llama3.2-1b-instruct":
        model_base = Llama3Model(model_path)
    elif model_family == "gemma3-1b-it":
        raise ValueError("当前 LunarSystem 还未提供 GemmaModel 适配实现")
    elif model_family == "phi-1.5":
        model_base = PhiModel(model_path)
    else:
        raise ValueError(f"Unknown model family: {model_family}")
    model_base = model_base._to(device)
    return model_base
