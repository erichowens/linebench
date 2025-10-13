#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
from typing import List

import numpy as np
import torch
import torchvision.transforms as T
from PIL import Image
import open_clip

LABELS = [
    "architecture", "interior", "exterior", "stairs", "glass", "brick", "concrete", "steel",
    "bridge", "tower", "hallway", "corridor", "window", "door", "roof", "street",
    "night", "day", "landscape", "city", "skyscraper", "arch", "dome", "columns",
]

def load_dataset(dataset_path: Path):
    return json.loads(dataset_path.read_text())

def save_dataset(dataset_path: Path, data):
    dataset_path.write_text(json.dumps(data, indent=2))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--public", default="apps/viewer/public", help="Path to Next viewer public dir")
    ap.add_argument("--device", default="cpu", help="cpu or cuda")
    ap.add_argument("--model", default="ViT-B-32", help="open-clip model name")
    ap.add_argument("--pretrained", default="laion2b_s34b_b79k", help="open-clip pretrained tag")
    ap.add_argument("--topk", type=int, default=5)
    args = ap.parse_args()

    public = Path(args.public)
    dataset_path = public / "dataset.json"
    if not dataset_path.exists():
        raise FileNotFoundError(dataset_path)
    items = load_dataset(dataset_path)

    device = args.device if (args.device == "cuda" and torch.cuda.is_available()) else "cpu"
    model, _, preprocess = open_clip.create_model_and_transforms(args.model, pretrained=args.pretrained, device=device)
    tokenizer = open_clip.get_tokenizer(args.model)

    # Text embeddings for label vocabulary
    with torch.no_grad():
        text_tokens = tokenizer(LABELS)
        text_features = model.encode_text(text_tokens.to(device))
        text_features /= text_features.norm(dim=-1, keepdim=True)

    updated = []
    for it in items:
        img_url = it.get("image")
        eid = it.get("id")
        if not img_url or not eid:
            updated.append(it)
            continue
        img_path = public / img_url.lstrip("/")
        if not img_path.exists():
            updated.append(it)
            continue
        # Load and embed image
        pil = Image.open(img_path).convert("RGB")
        img_tensor = preprocess(pil).unsqueeze(0).to(device)
        with torch.no_grad():
            image_features = model.encode_image(img_tensor)
            image_features /= image_features.norm(dim=-1, keepdim=True)
            sims = (image_features @ text_features.T).squeeze(0).float().cpu().numpy()
        topk = min(args.topk, len(LABELS))
        idxs = np.argsort(-sims)[:topk]
        top_labels = [LABELS[i] for i in idxs.tolist()]
        it.setdefault("clip", {})["top_labels"] = top_labels
        # Also flatten into tags for search
        tags = sorted(set([*top_labels]))
        it["tags"] = tags
        updated.append(it)

    save_dataset(dataset_path, updated)
    print(f"Updated {dataset_path} with CLIP top_labels/tags for {len(updated)} entries")

if __name__ == "__main__":
    main()