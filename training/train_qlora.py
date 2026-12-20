"""Skrip QLoRA fine-tuning untuk Konfigurasi B5 (Qwen/Qwen2.5-1.5B-Instruct).

Dapat dijalankan langsung di Google Colab / Kaggle / GPU lokal:
    python train_qlora.py --train lora_train.jsonl --val lora_val.jsonl --out ./umkm_b5_artifacts

Fitur metodologis (sesuai ProjectPlan v0.3 Bagian 13):
- Base generator identik dengan B0-B4 (`Qwen/Qwen2.5-1.5B-Instruct`).
- Assistant-only loss masking (`labels = -100` pada system & user prompt) agar adaptasi fokus
  pada perilaku verdict, sitasi `[S1]..[Sk]`, kontrak JSON, dan abstain (`NOT_ENOUGH_EVIDENCE`).
- Seleksi checkpoint terbaik menggunakan `eval_loss` pada `lora_val.jsonl` (bukan `test`).
- Menyimpan adapter PEFT, `training_log.json`, `loss_curve.png`, `hardware_and_config.json`,
  serta evaluasi perbandingan Base vs LoRA pada `val`.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import platform
import random
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import torch
from datasets import Dataset
from peft import LoraConfig, PeftModel, get_peft_model, prepare_model_for_kbit_training
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    Trainer,
    TrainingArguments,
    set_seed,
)

BASE_MODEL = 'Qwen/Qwen2.5-1.5B-Instruct'
VERDICTS = ('SUPPORTED', 'REFUTED', 'NOT_ENOUGH_EVIDENCE')


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with Path(path).open(encoding='utf-8') as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    if not rows:
        raise ValueError(f'Dataset kosong: {path}')
    return rows


def tokenize_assistant_only(row: dict, tokenizer: Any, max_length: int) -> dict[str, list[int]]:
    """Tokenisasi chat Qwen2.5 dengan masking `-100` pada prompt (system + user)."""
    messages = row['messages']
    prompt_msgs = messages[:-1]
    full_msgs = messages

    prompt_ids = tokenizer.apply_chat_template(
        prompt_msgs, tokenize=True, add_generation_prompt=True
    )
    full_ids = tokenizer.apply_chat_template(
        full_msgs, tokenize=True, add_generation_prompt=False
    )

    if len(full_ids) > max_length:
        # Potong bagian tengah konteks bila melebihi max_length namun tetap jaga jawaban assistant utuh
        answer_ids = full_ids[len(prompt_ids):]
        keep_prompt = max(256, max_length - len(answer_ids))
        prompt_ids = prompt_ids[:keep_prompt]
        full_ids = prompt_ids + answer_ids[: max_length - len(prompt_ids)]

    labels = [-100] * len(prompt_ids) + full_ids[len(prompt_ids):]
    attention_mask = [1] * len(full_ids)
    return {
        'input_ids': full_ids,
        'attention_mask': attention_mask,
        'labels': labels,
    }


@dataclass
class CausalCollatorWithLabels:
    pad_token_id: int

    def __call__(self, features: list[dict[str, list[int]]]) -> dict[str, torch.Tensor]:
        max_len = max(len(f['input_ids']) for f in features)
        input_ids, attention_mask, labels = [], [], []
        for f in features:
            pad_n = max_len - len(f['input_ids'])
            input_ids.append(f['input_ids'] + [self.pad_token_id] * pad_n)
            attention_mask.append(f['attention_mask'] + [0] * pad_n)
            labels.append(f['labels'] + [-100] * pad_n)
        return {
            'input_ids': torch.tensor(input_ids, dtype=torch.long),
            'attention_mask': torch.tensor(attention_mask, dtype=torch.long),
            'labels': torch.tensor(labels, dtype=torch.long),
        }


def parse_first_json(text: str) -> dict | None:
    if not text:
        return None
    text = text.strip()
    try:
        obj = json.loads(text)
        return obj if isinstance(obj, dict) else None
    except json.JSONDecodeError:
        pass
    start = text.find('{')
    while start != -1:
        depth = 0
        for idx in range(start, len(text)):
            depth += text[idx] == '{'
            depth -= text[idx] == '}'
            if depth == 0:
                try:
                    obj = json.loads(text[start : idx + 1])
                    if isinstance(obj, dict):
                        return obj
                except json.JSONDecodeError:
                    pass
                break
        start = text.find('{', start + 1)
    return None


def macro_f1(pairs: list[tuple[str, str]]) -> float:
    f1s = []
    for label in VERDICTS:
        tp = sum(1 for g, p in pairs if g == label and p == label)
        fp = sum(1 for g, p in pairs if g != label and p == label)
        fn = sum(1 for g, p in pairs if g == label and p != label)
        denom = 2 * tp + fp + fn
        f1s.append((2 * tp / denom) if denom else 0.0)
    return sum(f1s) / len(f1s)


@torch.inference_mode()
def evaluate_generation(model: Any, tokenizer: Any, val_rows: list[dict], max_new_tokens: int = 384) -> dict:
    model.eval()
    pairs = []
    valid_json = 0
    no_ev_total = 0
    false_confident = 0
    samples = []

    for row in val_rows:
        prompt_text = tokenizer.apply_chat_template(
            row['messages'][:-1], tokenize=False, add_generation_prompt=True
        )
        inputs = tokenizer(prompt_text, return_tensors='pt', truncation=True, max_length=2560).to(model.device)
        out_ids = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            pad_token_id=tokenizer.pad_token_id,
            eos_token_id=tokenizer.eos_token_id,
        )
        gen_text = tokenizer.decode(out_ids[0][inputs['input_ids'].shape[1]:], skip_special_tokens=True).strip()
        parsed = parse_first_json(gen_text)
        pred_verdict = 'NOT_ENOUGH_EVIDENCE'
        if parsed and str(parsed.get('final_verdict', '')).upper() in VERDICTS:
            valid_json += 1
            pred_verdict = str(parsed['final_verdict']).upper()
        gold_verdict = row['verdict']
        pairs.append((gold_verdict, pred_verdict))
        if gold_verdict == 'NOT_ENOUGH_EVIDENCE':
            no_ev_total += 1
            if pred_verdict != 'NOT_ENOUGH_EVIDENCE':
                false_confident += 1
        if len(samples) < 5:
            samples.append({
                'id': row['id'],
                'category': row['category'],
                'gold': gold_verdict,
                'predicted': pred_verdict,
                'raw_output': gen_text[:500],
            })

    acc = sum(1 for g, p in pairs if g == p) / len(pairs)
    return {
        'n': len(val_rows),
        'json_contract_valid_rate': round(valid_json / len(val_rows), 4),
        'verdict_accuracy': round(acc, 4),
        'verdict_macro_f1': round(macro_f1(pairs), 4),
        'false_confident_on_no_evidence': round(false_confident / max(1, no_ev_total), 4),
        'samples': samples,
    }


def save_loss_curve(log_history: list[dict], out_png: Path) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return
    train_steps = [(x['step'], x['loss']) for x in log_history if 'loss' in x and 'eval_loss' not in x]
    eval_steps = [(x['step'], x['eval_loss']) for x in log_history if 'eval_loss' in x]
    plt.figure(figsize=(8, 4.8))
    if train_steps:
        plt.plot([s for s, _ in train_steps], [l for _, l in train_steps], label='Train Loss', marker='o', markersize=3)
    if eval_steps:
        plt.plot([s for s, _ in eval_steps], [l for _, l in eval_steps], label='Validation (Dev) Loss', marker='s', linewidth=2)
    plt.xlabel('Step')
    plt.ylabel('Cross-Entropy Loss (Assistant JSON Tokens)')
    plt.title('Kurva Loss QLoRA B5 — Qwen2.5-1.5B-Instruct')
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_png, dpi=160)
    plt.close()


def hardware_info() -> dict:
    gpu = None
    vram_gb = None
    if torch.cuda.is_available():
        gpu = torch.cuda.get_device_name(0)
        vram_gb = round(torch.cuda.get_device_properties(0).total_memory / (1024 ** 3), 2)
    return {
        'platform': platform.platform(),
        'python': platform.python_version(),
        'torch': torch.__version__,
        'cuda_available': torch.cuda.is_available(),
        'gpu_name': gpu,
        'gpu_vram_gb': vram_gb,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-model', default=BASE_MODEL)
    parser.add_argument('--train', type=Path, required=True)
    parser.add_argument('--val', type=Path, required=True)
    parser.add_argument('--out', type=Path, default=Path('./umkm_b5_artifacts'))
    parser.add_argument('--epochs', type=int, default=3)
    parser.add_argument('--lr', type=float, default=2e-4)
    parser.add_argument('--lora-r', type=int, default=16)
    parser.add_argument('--lora-alpha', type=int, default=32)
    parser.add_argument('--lora-dropout', type=float, default=0.05)
    parser.add_argument('--max-length', type=int, default=2560)
    parser.add_argument('--batch-size', type=int, default=1)
    parser.add_argument('--grad-accum', type=int, default=8)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--skip-baseline-eval', action='store_true')
    parser.add_argument('--merge-fp16', action='store_true', help='Simpan juga merged FP16 untuk konversi GGUF/Ollama')
    args = parser.parse_args()

    set_seed(args.seed)
    random.seed(args.seed)
    np.random.seed(args.seed)

    out_dir = Path(args.out)
    adapter_dir = out_dir / 'adapter'
    ckpt_dir = out_dir / 'checkpoints'
    out_dir.mkdir(parents=True, exist_ok=True)

    print('=== [1/6] Memuat dataset & tokenizer ===')
    train_rows = load_jsonl(args.train)
    val_rows = load_jsonl(args.val)
    tokenizer = AutoTokenizer.from_pretrained(args.base_model, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    train_ds = Dataset.from_list([tokenize_assistant_only(r, tokenizer, args.max_length) for r in train_rows])
    val_ds = Dataset.from_list([tokenize_assistant_only(r, tokenizer, args.max_length) for r in val_rows])

    use_bf16 = torch.cuda.is_available() and torch.cuda.is_bf16_supported()
    compute_dtype = torch.bfloat16 if use_bf16 else torch.float16

    print('=== [2/6] Memuat base model QLoRA 4-bit ===')
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type='nf4',
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=compute_dtype,
    )
    model = AutoModelForCausalLM.from_pretrained(
        args.base_model,
        quantization_config=bnb_config,
        device_map='auto',
        trust_remote_code=True,
    )

    baseline_val_metrics = None
    if not args.skip_baseline_eval:
        print('=== [3/6] Evaluasi Base Model Plain pada Val (sebelum LoRA) ===')
        baseline_val_metrics = evaluate_generation(model, tokenizer, val_rows)
        print('Base plain val metrics:', json.dumps({k: v for k, v in baseline_val_metrics.items() if k != 'samples'}))

    model = prepare_model_for_kbit_training(model)
    lora_cfg = LoraConfig(
        r=args.lora_r,
        lora_alpha=args.lora_alpha,
        lora_dropout=args.lora_dropout,
        bias='none',
        task_type='CAUSAL_LM',
        target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj'],
    )
    model = get_peft_model(model, lora_cfg)
    trainable_params, all_params = model.get_nb_trainable_parameters()
    print(f'Trainable params: {trainable_params:,} / {all_params:,} ({100 * trainable_params / all_params:.3f}%)')

    print('=== [4/6] Menjalankan Training QLoRA ===')
    train_args = TrainingArguments(
        output_dir=str(ckpt_dir),
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=1,
        gradient_accumulation_steps=args.grad_accum,
        learning_rate=args.lr,
        lr_scheduler_type='cosine',
        warmup_ratio=0.08,
        weight_decay=0.01,
        logging_steps=5,
        eval_strategy='epoch',
        save_strategy='epoch',
        save_total_limit=2,
        load_best_model_at_end=True,
        metric_for_best_model='eval_loss',
        greater_is_better=False,
        fp16=not use_bf16,
        bf16=use_bf16,
        gradient_checkpointing=True,
        optim='paged_adamw_8bit',
        seed=args.seed,
        report_to='none',
    )

    started = time.time()
    trainer = Trainer(
        model=model,
        args=train_args,
        train_dataset=train_ds,
        eval_dataset=val_ds,
        data_collator=CausalCollatorWithLabels(pad_token_id=tokenizer.pad_token_id),
    )
    train_res = trainer.train()
    eval_res = trainer.evaluate()
    duration_s = round(time.time() - started, 2)
    peak_vram_gb = round(torch.cuda.max_memory_allocated() / (1024 ** 3), 2) if torch.cuda.is_available() else None

    print('=== [5/6] Menyimpan Adapter Terbaik, Kurva Loss, & Evaluasi Pasca-LoRA ===')
    adapter_dir.mkdir(parents=True, exist_ok=True)
    trainer.model.save_pretrained(str(adapter_dir))
    tokenizer.save_pretrained(str(adapter_dir))

    tuned_val_metrics = evaluate_generation(trainer.model, tokenizer, val_rows)
    print('LoRA tuned val metrics:', json.dumps({k: v for k, v in tuned_val_metrics.items() if k != 'samples'}))

    log_history = trainer.state.log_history
    save_loss_curve(log_history, out_dir / 'loss_curve.png')

    hw_cfg = {
        'hardware': {**hardware_info(), 'peak_vram_allocated_gb': peak_vram_gb},
        'hyperparameters': {
            'base_model': args.base_model,
            'quantization': '4-bit NF4 double-quant (QLoRA)',
            'lora_r': args.lora_r,
            'lora_alpha': args.lora_alpha,
            'lora_dropout': args.lora_dropout,
            'target_modules': ['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj'],
            'learning_rate': args.lr,
            'epochs': args.epochs,
            'batch_size': args.batch_size,
            'gradient_accumulation_steps': args.grad_accum,
            'effective_batch_size': args.batch_size * args.grad_accum,
            'max_length': args.max_length,
            'seed': args.seed,
            'trainable_params': trainable_params,
            'all_params': all_params,
            'trainable_pct': round(100 * trainable_params / all_params, 4),
        },
        'dataset': {
            'train_rows': len(train_rows),
            'val_rows': len(val_rows),
            'checkpoint_selection': 'best eval_loss on lora_val.jsonl (never test)',
        },
    }
    (out_dir / 'hardware_and_config.json').write_text(json.dumps(hw_cfg, indent=2) + '\n', encoding='utf-8')

    train_losses = [x['loss'] for x in log_history if 'loss' in x and 'eval_loss' not in x]
    final_train_loss = train_losses[-1] if train_losses else train_res.training_loss
    final_eval_loss = eval_res.get('eval_loss')
    training_log = {
        'duration_seconds': duration_s,
        'best_model_checkpoint': trainer.state.best_model_checkpoint,
        'best_eval_loss': trainer.state.best_metric,
        'final_train_loss': round(float(final_train_loss), 4),
        'final_eval_loss': round(float(final_eval_loss), 4) if final_eval_loss is not None else None,
        'overfit_gap_eval_minus_train_loss': (
            round(float(final_eval_loss - final_train_loss), 4) if final_eval_loss is not None else None
        ),
        'eval_perplexity': round(math.exp(min(20.0, float(final_eval_loss))), 4) if final_eval_loss is not None else None,
        'val_comparison_plain_vs_lora': {
            'plain_base': baseline_val_metrics,
            'lora_tuned': tuned_val_metrics,
        },
        'log_history': log_history,
    }
    (out_dir / 'training_log.json').write_text(json.dumps(training_log, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    if args.merge_fp16:
        print('=== [6/6] Menggabungkan Adapter ke Base FP16 untuk Konversi GGUF / Ollama ===')
        del trainer, model
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        base_fp16 = AutoModelForCausalLM.from_pretrained(
            args.base_model,
            torch_dtype=torch.float16,
            device_map='cpu',
            trust_remote_code=True,
        )
        merged = PeftModel.from_pretrained(base_fp16, str(adapter_dir)).merge_and_unload()
        merged_dir = out_dir / 'merged_fp16'
        merged.save_pretrained(str(merged_dir), safe_serialization=True)
        tokenizer.save_pretrained(str(merged_dir))
        print(f'Merged FP16 disimpan di: {merged_dir}')

    print(f'\nSelesai dalam {duration_s}s! Seluruh artefak B5 tersimpan di: {out_dir}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
