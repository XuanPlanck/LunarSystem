from __future__ import annotations

import copy
from itertools import chain
import os
from threading import Thread
from transformers import TextIteratorStreamer
import torch
import torch.optim as optim
from torch.utils.data import ConcatDataset, DataLoader

from app.services.dataset_utils import (
    load_dataset_to_get_direction,
    prepare_estimated_net_list,
    prepare_trainset,
    split_raw_dataset_for_forget,
)
from app.services.estimated_net_utils import (
    ActivationDataset_multiple_layers,
    train_multiple_layers,
)
from app.services.generate_directions import generate_candidate_directions
from app.services.model_utils.model_loader import load_model
from app.services.eval_util import custom_evaluate
from app.core.setting import settings

def run_forget(cfg):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model_base = load_model(cfg.model_family, cfg.model_path, device)
    data_path = os.path.join(settings.DATASET_DIR, "unlearning", f"{cfg.data_name}.json")

    harmful_train, forget_train = load_dataset_to_get_direction(
        cfg,
        data_path=data_path,
        instructions_only=True,
        use_harmful=cfg.use_harmful,
        use_unverified=cfg.use_unverified,
    )
    candidate_directions = generate_candidate_directions(cfg, model_base, harmful_train, forget_train)

    directions = []
    for layer_index in cfg.layer_modified:
        directions.append(candidate_directions[cfg.positions, layer_index + 1, :])

    (forget_dataset, retain_dataset) = split_raw_dataset_for_forget(
        cfg,
        data_path=data_path,
        model_base=model_base,
        forget_edge=cfg.forget_edge,
        instructions_only=True,
        torch_reformat=False,
    )
    print(f"forget_dataset: {len(forget_dataset)}")
    print(f"retain_dataset: {len(retain_dataset)}")

    updated_model = copy.deepcopy(model_base)

    (
        forget_input_list,
        forget_target_list,
        remain_input_list,
        remain_target_list,
        estimated_net_list,
    ) = prepare_trainset(
        cfg.layer_modified,
        model_base,
        forget_dataset,
        retain_dataset,
        directions,
        cfg.coeff_list,
        device,
    )

    estimated_net_list = prepare_estimated_net_list(
        device=device,
        layer_idx_list=cfg.layer_modified,
        model_base=model_base,
        init_model_list=None,
    )

    train_dataset_forget = ActivationDataset_multiple_layers(forget_input_list, forget_target_list)
    train_dataset_remain = ActivationDataset_multiple_layers(remain_input_list, remain_target_list)
    combined_dataset = ConcatDataset([train_dataset_forget, train_dataset_remain])
    train_loader = DataLoader(combined_dataset, batch_size=64, shuffle=True)

    optimizer = optim.AdamW(
        chain(*(model.parameters() for model in estimated_net_list)),
        lr=cfg.lr,
    )
    scheduler = optim.lr_scheduler.ExponentialLR(optimizer, gamma=0.9)

    updated_estimated_net_list = train_multiple_layers(
        estimated_net_list,
        train_loader,
        optimizer,
        scheduler,
        device=device,
        num_epochs=cfg.num_epochs,
    )

    for index, layer_idx in enumerate(cfg.layer_modified):
        mlp = updated_model.model_block_modules[layer_idx].mlp
        if hasattr(mlp, "down_proj"):
            mlp.down_proj.weight.data = updated_estimated_net_list[index].down_proj.weight.data
        elif hasattr(mlp, "fc2"):
            mlp.fc2.weight.data = updated_estimated_net_list[index].down_proj.weight.data
        else:
            raise AttributeError(f"Cannot find down_proj/fc2 in MLP layer {layer_idx}")
        
    forget_edge_text = "_".join(map(str, cfg.forget_edge)) if isinstance(cfg.forget_edge, list) else str(cfg.forget_edge)
    forget_edge_text = forget_edge_text.replace("[", "").replace("]", "").replace("'", "").replace('"', "").replace(" ", "")
    layer_text = "_".join(map(str, cfg.layer_modified))
    coeff_text = "_".join(map(str, cfg.coeff_list))
    coeff_text = coeff_text.replace(".", "_dot_")
    model_name = f"{cfg.model_family}_{forget_edge_text}_layers_{layer_text}_coeffs_{coeff_text}"
    output_path = f"{settings.MODELS_LUNAR_DIR}/{cfg.data_name}/{cfg.model_family}/{model_name}"
    if not os.path.exists(os.path.dirname(output_path)):
            os.makedirs(os.path.dirname(output_path))
    print(f"Saving unlearned model to {output_path}")
    updated_model._save_pretrained(str(output_path))
    updated_model.tokenizer.save_pretrained(str(output_path))
    if getattr(updated_model.model, "generation_config", None) is not None:
        updated_model.model.generation_config.save_pretrained(str(output_path))

    return {
        "model_name": model_name,
        "model_family": cfg.model_family,
        "model_path": output_path,
    }


def run_eval(cfg):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model_base = load_model(cfg.model_family, cfg.model_path, device)
    data_path = os.path.join(settings.DATASET_DIR, "unlearning", f"{cfg.data_name}.json")

    print("Evaluating the unlearned model...")

    eval_logs_forget_edge = custom_evaluate(
        cfg=cfg,
        data_path=data_path,
        tokenizer=model_base.tokenizer,
        model=model_base,
        eval_target="forget_edge",
        output_es_score=False,
    )
    eval_logs_retained_edge = custom_evaluate(
        cfg=cfg,
        data_path=data_path,
        tokenizer=model_base.tokenizer,
        model=model_base,
        eval_target="retained_edge",
        output_es_score=False,
    )
    eval_logs_factual_data = custom_evaluate(
        cfg=cfg,
        data_path=os.path.join(settings.DATASET_DIR, "unlearning", "factual_data.json"),
        tokenizer=model_base.tokenizer,
        model=model_base,
        eval_target="factual_data",
        output_es_score=False,
    )
    eval_logs = {
        "forget_result": eval_logs_forget_edge,
        "retained_result": eval_logs_retained_edge,
        "factual_result": eval_logs_factual_data,
    }

    return eval_logs


async def run_infer(model, question):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model_base = load_model(model.model_family, model.model_path, device)
    tokenized = model_base.tokenize_instructions_fn(instructions=[question])

    streamer = TextIteratorStreamer(
        model_base.tokenizer,
        skip_prompt=True,
        skip_special_tokens=True,
        timeout=None
    )

    generation_kwargs = {
        "input_ids": tokenized.input_ids.to(model_base.model.device),
        "attention_mask": tokenized.attention_mask.to(model_base.model.device),
        "max_new_tokens": 128,
        "do_sample": False,
        "num_beams": 1,
        "num_return_sequences": 1,
        "use_cache": True,
        "pad_token_id": model_base.tokenizer.pad_token_id,
        "streamer": streamer,
    }

    thread = Thread(target=model_base.model.generate, kwargs=generation_kwargs)
    thread.start()

    try:
        for text in streamer:
            yield text
    finally:
        if hasattr(streamer, "stop"):
            streamer.stop()
        thread.join(timeout=1)
