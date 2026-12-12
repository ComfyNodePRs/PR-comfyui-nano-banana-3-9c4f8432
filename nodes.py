"""
comfyui-nano-banana-3 — Zero-VRAM ComfyUI custom nodes for Google Nano Banana 3 (gemini-nano-banana-3).

Nodes included:
  1. NanoBanana3Generate     — 0.5K to 8K text-to-image & up to 14-image reference editing + native RGBA alpha MASK
  2. NanoBanana3LayerSplit   — Native 3–6 RGBA layer decomposition -> ComfyUI IMAGE batch [N,H,W,3] + alpha MASK batch [N,H,W]
  3. NanoBanana3MaskInpaint  — Lossless binary PNG mask_url inpainting wired directly to ComfyUI's Mask Editor
  4. NanoBanana3EditableSVG  — Live editable layered <svg> generation (preserves <g> groups & <text> nodes) saved to output/

Powered by APIMODELS (https://apimodels.app/models/nano-banana-3)
"""

from __future__ import annotations

import base64
import io
import json
import os
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

DEFAULT_ENDPOINT = "https://api.apimodels.app/v1/images/generations"
MODELS = ["nano-banana-3", "gemini-nano-banana-3"]
RESOLUTIONS = ["0.5K", "1K", "2K", "4K", "8K"]
ASPECT_RATIOS = [
    "auto", "1:1", "16:9", "9:16", "4:3", "3:4", "3:2", "2:3",
    "4:5", "5:4", "21:9", "4:1", "1:4", "8:1", "1:8",
]
THINKING_LEVELS = ["minimal", "medium", "high"]
BACKGROUNDS = ["auto", "transparent", "opaque"]
RASTER_FORMATS = ["png", "jpeg", "webp"]


def _resolve_api_key(api_key: str) -> str:
    key = (api_key or "").strip() or os.environ.get("APIMODELS_API_KEY", "").strip()
    if not key:
        cred_path = Path.home() / ".apimodels" / "credentials.json"
        if cred_path.is_file():
            try:
                data = json.loads(cred_path.read_text(encoding="utf-8"))
                key = str(data.get("apiKey") or data.get("api_key") or "").strip()
            except Exception:
                pass
    if not key:
        raise ValueError(
            "Missing APIMODELS API key. Paste your sk_... key into api_key, export APIMODELS_API_KEY, "
            "or get $0.20 in free trial credit (= 10 free 1K renders) at https://apimodels.app/models/nano-banana-3"
        )
    return key


def _output_dir() -> Path:
    try:
        import folder_paths  # type: ignore
        return Path(folder_paths.get_output_directory())
    except Exception:
        out = Path(tempfile.gettempdir()) / "comfyui_nano_banana_3_outputs"
        out.mkdir(parents=True, exist_ok=True)
        return out


def _tensor_batch_to_data_uris(images_tensor: Any, max_count: int = 14) -> List[str]:
    import numpy as np
    from PIL import Image

    if images_tensor is None:
        return []
    arr = images_tensor.detach().cpu().numpy()
    if arr.ndim == 3:
        arr = arr[None, ...]
    if arr.shape[0] > max_count:
        raise ValueError(f"Nano Banana 3 accepts up to {max_count} reference images; got {arr.shape[0]}")
    uris: List[str] = []
    for idx in range(arr.shape[0]):
        frame = np.clip(arr[idx] * 255.0, 0, 255).astype(np.uint8)
        pil = Image.fromarray(frame)
        buf = io.BytesIO()
        pil.save(buf, format="PNG")
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        uris.append(f"data:image/png;base64,{b64}")
    return uris


def _mask_tensor_to_binary_png_data_uri(mask_tensor: Any, target_wh: Tuple[int, int], invert: bool = False) -> str:
    import numpy as np
    from PIL import Image

    arr = mask_tensor.detach().cpu().numpy()
    while arr.ndim > 2:
        arr = arr[0]
    if invert:
        arr = 1.0 - arr
    binary = np.where(arr > 0.5, 255, 0).astype(np.uint8)
    pil = Image.fromarray(binary, mode="L")
    if pil.size != target_wh:
        pil = pil.resize(target_wh, resample=Image.NEAREST)
    buf = io.BytesIO()
    pil.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def _download_bytes(url: str, timeout: int = 120) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "ComfyUI-NanoBanana3/1.0.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _urls_to_comfy_tensors(urls: List[str]) -> Tuple[Any, Any]:
    import numpy as np
    import torch
    from PIL import Image

    rgb_frames: List[np.ndarray] = []
    alpha_frames: List[np.ndarray] = []
    target_size: Optional[Tuple[int, int]] = None

    for u in urls:
        raw = _download_bytes(u)
        pil = Image.open(io.BytesIO(raw)).convert("RGBA")
        if target_size is None:
            target_size = pil.size
        elif pil.size != target_size:
            pil = pil.resize(target_size, resample=Image.LANCZOS)
        rgba = np.asarray(pil).astype(np.float32) / 255.0
        rgb_frames.append(rgba[:, :, :3])
        alpha_frames.append(rgba[:, :, 3])

    images = torch.from_numpy(np.stack(rgb_frames, axis=0))
    masks = torch.from_numpy(np.stack(alpha_frames, axis=0))
    return images, masks


def _submit_and_poll_images(
    body: Dict[str, Any],
    api_key: str,
    endpoint: str = DEFAULT_ENDPOINT,
    poll_interval_sec: float = 2.5,
    timeout_sec: int = 600,
) -> Tuple[str, List[str]]:
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "ComfyUI-NanoBanana3/1.0.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            created = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Nano Banana 3 submit failed (HTTP {exc.code}): {detail}") from exc

    data = created.get("data") or created
    task_id = str(data.get("taskId") or data.get("id") or "").strip()
    if not task_id:
        raise RuntimeError(f"Nano Banana 3 response missing taskId: {created}")

    deadline = time.time() + timeout_sec
    poll_url = f"{endpoint}?{urllib.parse.urlencode({'task_id': task_id})}"
    while time.time() < deadline:
        time.sleep(poll_interval_sec)
        poll_req = urllib.request.Request(
            poll_url,
            headers={"Authorization": f"Bearer {api_key}", "User-Agent": "ComfyUI-NanoBanana3/1.0.0"},
        )
        with urllib.request.urlopen(poll_req, timeout=30) as resp:
            polled = json.loads(resp.read().decode("utf-8"))
        pdata = polled.get("data") or polled
        state = str(pdata.get("state") or pdata.get("status") or "").lower()
        if state in ("completed", "succeed", "succeeded", "success"):
            urls = pdata.get("resultUrls") or pdata.get("results") or []
            if not urls:
                raise RuntimeError(f"Task {task_id} completed without resultUrls: {polled}")
            return task_id, [str(u) for u in urls]
        if state in ("failed", "fail", "error", "cancelled", "canceled"):
            msg = pdata.get("failMsg") or pdata.get("error") or "Upstream generation failed (billed $0.00)"
            raise RuntimeError(f"Nano Banana 3 task {task_id} failed: {msg}")
    raise TimeoutError(f"Nano Banana 3 task {task_id} timed out after {timeout_sec}s")


class NanoBanana3Generate:
    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True, "default": "Die-cut vinyl sticker of a Shiba astronaut eating ramen, crisp white sticker border, studio lighting"}),
                "resolution": (RESOLUTIONS, {"default": "1K"}),
                "aspect_ratio": (ASPECT_RATIOS, {"default": "1:1"}),
                "background": (BACKGROUNDS, {"default": "transparent"}),
                "output_format": (RASTER_FORMATS, {"default": "png"}),
                "thinking_level": (THINKING_LEVELS, {"default": "high"}),
                "num_images": ("INT", {"default": 1, "min": 1, "max": 4}),
            },
            "optional": {
                "reference_images": ("IMAGE",),
                "image_urls_text": ("STRING", {"multiline": False, "default": ""}),
                "system_prompt": ("STRING", {"multiline": True, "default": ""}),
                "seed": ("INT", {"default": 0, "min": 0, "max": 2147483647}),
                "enable_web_search": ("BOOLEAN", {"default": False}),
                "api_key": ("STRING", {"multiline": False, "default": ""}),
            },
        }

    RETURN_TYPES = ("IMAGE", "MASK", "STRING", "STRING")
    RETURN_NAMES = ("images", "alpha_mask", "result_urls_json", "task_id")
    FUNCTION = "run"
    CATEGORY = "APIMODELS/NanoBanana3"

    def run(
        self,
        prompt: str,
        resolution: str,
        aspect_ratio: str,
        background: str,
        output_format: str,
        thinking_level: str,
        num_images: int,
        reference_images: Any = None,
        image_urls_text: str = "",
        system_prompt: str = "",
        seed: int = 0,
        enable_web_search: bool = False,
        api_key: str = "",
    ) -> Tuple[Any, Any, str, str]:
        key = _resolve_api_key(api_key)
        fmt = "png" if background == "transparent" else output_format
        refs = _tensor_batch_to_data_uris(reference_images)
        extra_urls = [u.strip() for u in (image_urls_text or "").replace(",", "\n").splitlines() if u.strip()]
        all_refs = refs + extra_urls
        if len(all_refs) > 14:
            raise ValueError(f"Nano Banana 3 supports at most 14 reference images (got {len(all_refs)})")

        body: Dict[str, Any] = {
            "model": "nano-banana-3",
            "prompt": prompt.strip(),
            "resolution": resolution,
            "aspect_ratio": aspect_ratio,
            "background": background,
            "output_format": fmt,
            "thinking_level": thinking_level,
            "num_images": num_images,
        }
        if all_refs:
            body["image_urls"] = all_refs
        if system_prompt and system_prompt.strip():
            body["system_prompt"] = system_prompt.strip()
        if seed > 0:
            body["seed"] = int(seed)
        if enable_web_search:
            body["enable_web_search"] = True

        task_id, urls = _submit_and_poll_images(body, key)
        images, masks = _urls_to_comfy_tensors(urls)
        return images, masks, json.dumps(urls), task_id


class NanoBanana3LayerSplit:
    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True, "default": "Cyberpunk ramen shop poster with glowing neon sign MIDNIGHT NOODLES and steaming bowl in foreground"}),
                "num_layers": ("INT", {"default": 3, "min": 3, "max": 6}),
                "resolution": (RESOLUTIONS, {"default": "1K"}),
                "aspect_ratio": (ASPECT_RATIOS, {"default": "16:9"}),
                "thinking_level": (THINKING_LEVELS, {"default": "high"}),
            },
            "optional": {
                "base_image": ("IMAGE",),
                "layer_descriptions": ("STRING", {"multiline": True, "default": ""}),
                "api_key": ("STRING", {"multiline": False, "default": ""}),
            },
        }

    RETURN_TYPES = ("IMAGE", "MASK", "IMAGE", "STRING")
    RETURN_NAMES = ("all_layers", "layer_alphas", "background_layer0", "layer_urls_json")
    FUNCTION = "run"
    CATEGORY = "APIMODELS/NanoBanana3"

    def run(
        self,
        prompt: str,
        num_layers: int,
        resolution: str,
        aspect_ratio: str,
        thinking_level: str,
        base_image: Any = None,
        layer_descriptions: str = "",
        api_key: str = "",
    ) -> Tuple[Any, Any, Any, str]:
        key = _resolve_api_key(api_key)
        custom_layers = [line.strip() for line in (layer_descriptions or "").splitlines() if line.strip()]
        body: Dict[str, Any] = {
            "model": "nano-banana-3",
            "prompt": prompt.strip(),
            "resolution": resolution,
            "aspect_ratio": aspect_ratio,
            "output_format": "png",
            "thinking_level": thinking_level,
        }
        if custom_layers:
            if not (3 <= len(custom_layers) <= 6):
                raise ValueError(f"layer_descriptions must contain 3 to 6 non-empty lines (got {len(custom_layers)})")
            body["layers"] = custom_layers
        else:
            body["num_layers"] = int(num_layers)

        if base_image is not None:
            body["image_urls"] = _tensor_batch_to_data_uris(base_image, max_count=1)

        _, urls = _submit_and_poll_images(body, key)
        images, masks = _urls_to_comfy_tensors(urls)
        bg_layer0 = images[0:1]
        return images, masks, bg_layer0, json.dumps(urls)


class NanoBanana3MaskInpaint:
    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        return {
            "required": {
                "base_image": ("IMAGE",),
                "mask": ("MASK",),
                "prompt": ("STRING", {"multiline": True, "default": "Replace the tabletop with warm honed travertine marble matching the ambient window reflections"}),
                "resolution": (RESOLUTIONS, {"default": "1K"}),
                "thinking_level": (THINKING_LEVELS, {"default": "high"}),
                "invert_mask": ("BOOLEAN", {"default": False}),
            },
            "optional": {
                "extra_reference_images": ("IMAGE",),
                "api_key": ("STRING", {"multiline": False, "default": ""}),
            },
        }

    RETURN_TYPES = ("IMAGE", "MASK", "STRING")
    RETURN_NAMES = ("image", "alpha_mask", "result_url")
    FUNCTION = "run"
    CATEGORY = "APIMODELS/NanoBanana3"

    def run(
        self,
        base_image: Any,
        mask: Any,
        prompt: str,
        resolution: str,
        thinking_level: str,
        invert_mask: bool = False,
        extra_reference_images: Any = None,
        api_key: str = "",
    ) -> Tuple[Any, Any, str]:
        key = _resolve_api_key(api_key)
        base_arr = base_image.detach().cpu().numpy()
        if base_arr.ndim == 4:
            h, w = int(base_arr.shape[1]), int(base_arr.shape[2])
        else:
            h, w = int(base_arr.shape[0]), int(base_arr.shape[1])

        image_uris = _tensor_batch_to_data_uris(base_image, max_count=1)
        if extra_reference_images is not None:
            image_uris.extend(_tensor_batch_to_data_uris(extra_reference_images, max_count=13))

        mask_uri = _mask_tensor_to_binary_png_data_uri(mask, (w, h), invert=invert_mask)
        body: Dict[str, Any] = {
            "model": "nano-banana-3",
            "prompt": prompt.strip(),
            "image_urls": image_uris,
            "mask_url": mask_uri,
            "resolution": resolution,
            "output_format": "png",
            "thinking_level": thinking_level,
        }
        _, urls = _submit_and_poll_images(body, key)
        images, masks = _urls_to_comfy_tensors(urls[:1])
        return images, masks, urls[0]


class NanoBanana3EditableSVG:
    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True, "default": "Minimalist SaaS cloud security emblem with editable title ZERO TRUST, clean layered vector geometry"}),
                "aspect_ratio": (ASPECT_RATIOS, {"default": "1:1"}),
                "thinking_level": (THINKING_LEVELS, {"default": "high"}),
                "filename_prefix": ("STRING", {"multiline": False, "default": "nb3_vector"}),
            },
            "optional": {
                "api_key": ("STRING", {"multiline": False, "default": ""}),
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("svg_file_path", "svg_xml", "svg_url")
    OUTPUT_NODE = True
    FUNCTION = "run"
    CATEGORY = "APIMODELS/NanoBanana3"

    def run(
        self,
        prompt: str,
        aspect_ratio: str,
        thinking_level: str,
        filename_prefix: str = "nb3_vector",
        api_key: str = "",
    ) -> Tuple[str, str, str]:
        key = _resolve_api_key(api_key)
        body: Dict[str, Any] = {
            "model": "nano-banana-3",
            "prompt": prompt.strip(),
            "aspect_ratio": aspect_ratio,
            "output_format": "svg",
            "thinking_level": thinking_level,
        }
        task_id, urls = _submit_and_poll_images(body, key)
        svg_url = next((u for u in urls if ".svg" in u.lower()), urls[0])
        svg_bytes = _download_bytes(svg_url)
        svg_xml = svg_bytes.decode("utf-8", errors="replace")

        out_dir = _output_dir()
        out_dir.mkdir(parents=True, exist_ok=True)
        safe_prefix = "".join(c for c in (filename_prefix or "nb3_vector") if c.isalnum() or c in ("-", "_")) or "nb3_vector"
        out_path = out_dir / f"{safe_prefix}_{task_id[-8:]}.svg"
        out_path.write_bytes(svg_bytes)
        return str(out_path), svg_xml, svg_url


NODE_CLASS_MAPPINGS = {
    "NanoBanana3Generate": NanoBanana3Generate,
    "NanoBanana3LayerSplit": NanoBanana3LayerSplit,
    "NanoBanana3MaskInpaint": NanoBanana3MaskInpaint,
    "NanoBanana3EditableSVG": NanoBanana3EditableSVG,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "NanoBanana3Generate": "Nano Banana 3 Generate / Edit (0.5K-8K & RGBA)",
    "NanoBanana3LayerSplit": "Nano Banana 3 Layer Split (3-6 RGBA Layers)",
    "NanoBanana3MaskInpaint": "Nano Banana 3 Binary Mask Inpaint (mask_url)",
    "NanoBanana3EditableSVG": "Nano Banana 3 Editable Layered SVG",
}
