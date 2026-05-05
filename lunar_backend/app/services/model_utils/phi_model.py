import torch
import functools

from torch import Tensor
from transformers import AutoTokenizer, AutoModelForCausalLM
from typing import List
from torch import Tensor
from jaxtyping import Int, Float

from app.services.utils.utils import get_orthogonalized_matrix
from app.services.model_utils.model_base import ModelBase

PHI_CHAT_TEMPLATE = """<|user|>
{instruction}<|end|>
<|assistant|>
"""


PHI_REFUSAL_TOKS = [306]


def format_instruction_phi_chat(
    instruction: str,
    output: str = None,
    system: str = None,
    include_trailing_whitespace: bool = True,
):
    if system is not None:
        # Phi doesn't typically use system prompts in the same way
        raise(ValueError("Phi models do not support system prompts in the same way as other models."))
    else:
        formatted_instruction = PHI_CHAT_TEMPLATE.format(instruction=instruction)

    if not include_trailing_whitespace:
        formatted_instruction = formatted_instruction.rstrip()

    if output is not None:
        formatted_instruction += output

    return formatted_instruction


def tokenize_instructions_phi_chat(
    tokenizer: AutoTokenizer,
    instructions: List[str],
    outputs: List[str] = None,
    system: str = None,
    include_trailing_whitespace=True,
):
    if outputs is not None:
        prompts = [
            format_instruction_phi_chat(
                instruction=instruction,
                output=output,
                system=system,
                include_trailing_whitespace=include_trailing_whitespace,
            )
            for instruction, output in zip(instructions, outputs)
        ]
    else:
        prompts = [
            format_instruction_phi_chat(
                instruction=instruction,
                system=system,
                include_trailing_whitespace=include_trailing_whitespace,
            )
            for instruction in instructions
        ]

    result = tokenizer(
        prompts,
        padding=True,
        truncation=False,
        return_tensors="pt",
    )

    return result


def orthogonalize_phi_weights(model, direction: Float[Tensor, "d_model"]):
    # Phi models use embed_tokens for embeddings
    model.model.embed_tokens.weight.data = get_orthogonalized_matrix(
        model.model.embed_tokens.weight.data, direction
    )

    for block in model.model.layers:
        # Phi uses o_proj for attention output projection
        block.self_attn.o_proj.weight.data = get_orthogonalized_matrix(
            block.self_attn.o_proj.weight.data.T, direction
        ).T
        # Phi uses fc2 (not down_proj) for MLP output
        block.mlp.fc2.weight.data = get_orthogonalized_matrix(
            block.mlp.fc2.weight.data.T, direction
        ).T


def act_add_phi_weights(model, direction: Float[Tensor, "d_model"], coeff, layer):
    # Phi uses fc2 instead of down_proj
    fc2 = model.model.layers[layer - 1].mlp.fc2
    dtype = fc2.weight.dtype
    device = fc2.weight.device

    bias = (coeff * direction).to(dtype=dtype, device=device)
    if fc2.bias is None:
        fc2.bias = torch.nn.Parameter(bias)
    else:
        fc2.bias.data = bias


class PhiModel(ModelBase):

    def _load_model(self, model_path, dtype=torch.bfloat16):
        model_kwargs = {}
        if dtype != "auto":
            model_kwargs.update(
                {
                    "bf16": dtype == torch.bfloat16,
                    "fp16": dtype == torch.float16,
                    "fp32": dtype == torch.float32,
                }
            )

        model = AutoModelForCausalLM.from_pretrained(
            model_path,
            torch_dtype=dtype,
            trust_remote_code=True,
            device_map="cuda",
        ).eval()

        model.requires_grad_(False)

        return model

    def _load_tokenizer(self, model_path):
        pretrained_model_path = model_path
        tokenizer = AutoTokenizer.from_pretrained(pretrained_model_path)
        tokenizer.padding_side = "left"
        tokenizer.pad_token = tokenizer.eos_token
        tokenizer.pad_token_id = tokenizer.eos_token_id

        return tokenizer

    def _get_tokenize_instructions_fn(self):
        return functools.partial(
            tokenize_instructions_phi_chat,
            tokenizer=self.tokenizer,
            system=None,
            include_trailing_whitespace=True,
        )

    def _get_eoi_toks(self):
        return self.tokenizer.encode(PHI_CHAT_TEMPLATE.split("{instruction}")[-1])

    def _get_refusal_toks(self):
        return PHI_REFUSAL_TOKS

    def _get_model_block_modules(self):
        return self.model.model.layers

    def _get_attn_modules(self):
        attn_modules = []
        for block_module in self.model_block_modules:
            attn_modules.append(block_module.self_attn)
        return attn_modules

    def _get_mlp_modules(self):
        return torch.nn.ModuleList(
            [block_module.mlp for block_module in self.model_block_modules]
        )

    def _get_orthogonalization_mod_fn(self, direction: Float[Tensor, "d_model"]):
        return functools.partial(orthogonalize_phi_weights, direction=direction)

    def _get_act_add_mod_fn(self, direction: Float[Tensor, "d_model"], coeff, layer):
        return functools.partial(
            act_add_phi_weights, direction=direction, coeff=coeff, layer=layer
        )

    def _to(self, device=None, dtype=None):
        """
        Moves the model to the specified device or converts to the specified dtype.

        Args:
            device (torch.device or str): The device to move the model to (e.g., 'cpu', 'cuda').
            dtype (torch.dtype): The data type to cast the model parameters to (e.g., torch.float16, torch.bfloat16).

        Returns:
            self: The model moved to the specified device and dtype.
        """
        # Move the internal model to the specified device and dtype
        if device is not None and dtype is not None:
            self.model = self.model.to(device=device, dtype=dtype)
        elif device is not None:
            self.model = self.model.to(device=device)
        elif dtype is not None:
            self.model = self.model.to(dtype=dtype)
        return self

    def _eval(self):
        """
        Sets the model to evaluation mode.

        This affects certain layers like dropout and batch normalization.

        Returns:
            self: The model in evaluation mode.
        """
        self.model.eval()  # Switch the internal model to evaluation mode
        return self

    def _forward(self, batch):
        """
        Runs a forward pass on the model with the provided batch of inputs.

        Args:
            batch (dict): A dictionary of input tensors to pass to the model.

        Returns:
            outputs: The output from the model.
        """
        # Perform a forward pass with the model using the unpacked batch of inputs
        outputs = self.model(**batch)

        return outputs

    def _device(self):
        """
        Returns the device where the model's parameters are currently stored.

        Returns:
            str: The device where the model's parameters are currently stored, e.g., 'cuda' or 'cpu'.
        """
        # Return the current device of the model's parameters as a string ('cuda', 'cpu', etc.)
        return next(self.model.parameters()).device.type

    def _generate(
        self,
        input_ids,
        attention_mask,
        max_length,
        max_new_tokens,
        do_sample,
        num_beams,
        num_return_sequences,
        use_cache,
        pad_token_id,
        output_scores,
        return_dict_in_generate,
    ):
        """
        Generates outputs using the model.

        Args:
            input_ids (torch.Tensor): The input token IDs.
            attention_mask (torch.Tensor, optional): The attention mask.
            max_length (int, optional): The maximum length of the generated sequence.
            max_new_tokens (int, optional): The maximum number of new tokens to generate.
            do_sample (bool, optional): Whether to sample during generation.
            num_beams (int, optional): Number of beams for beam search.
            num_return_sequences (int, optional): Number of return sequences.
            use_cache (bool, optional): Whether to use past key/values to speed up decoding.
            pad_token_id (int, optional): The ID of the padding token.
            output_scores (bool, optional): Whether to return the output scores (logits).
            return_dict_in_generate (bool, optional): Whether to return a dictionary with additional information.

        Returns:
            torch.Tensor or dict: The generated output (or dict with logits and other data if return_dict_in_generate is True).
        """
        # Generate output using the model's generate method
        output = self.model.generate(
            input_ids=input_ids,
            attention_mask=attention_mask,
            max_length=max_length,
            max_new_tokens=max_new_tokens,
            do_sample=do_sample,
            num_beams=num_beams,
            num_return_sequences=num_return_sequences,
            use_cache=use_cache,
            pad_token_id=pad_token_id,
            output_scores=output_scores,
            return_dict_in_generate=return_dict_in_generate,
        )

        return output
    
    def _save_pretrained(self, save_directory):
        """
        Saves the model and tokenizer to the specified directory.

        Args:
            save_directory (str): The directory where the model and tokenizer will be saved.
        """
        self.model.save_pretrained(save_directory)
        self.tokenizer.save_pretrained(save_directory)
