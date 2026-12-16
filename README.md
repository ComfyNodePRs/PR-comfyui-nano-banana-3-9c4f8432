# ComfyUI-Nano-Banana-3 (`gemini-nano-banana-3` Custom Nodes)

**[English](./README.md) | [简体中文](./README.zh-CN.md) | [日本語](./README.ja.md) | [한국어](./README.ko.md)**

Zero-VRAM, zero-extra-dependency **ComfyUI custom node pack** for Google DeepMind's **Nano Banana 3** (`nano-banana-3` / `gemini-nano-banana-3`) — exposing native **3–6 RGBA layer decomposition**, **4-channel RGBA transparent PNGs**, **ComfyUI Mask Editor binary `mask_url` inpainting**, **0.5K to 8K (`10880×6120`) generation**, and **editable layered `<svg>` vector export**.

- **Zero Local GPU Needed:** Runs smoothly on MacBooks, laptops, and CPU-only ComfyUI servers.
- **10 Free 1K Renders on Sign-Up:** Register with a standard email (Gmail, Outlook, iCloud, Yahoo, QQ, 163) at **[apimodels.app/models/nano-banana-3](https://apimodels.app/models/nano-banana-3)** for **`$0.20` free trial credit** (`10 × $0.02` 1K images or `3 × $0.06` 3-layer splits).
- **Predictable Flat Unit Rates (`$0` High-Thinking Surcharge):**
  - `0.5K` / `1K`: **`$0.02` / image or layer** (40.5%–68% below Google Official `$0.0336–$0.062`)
  - `2K`: **`$0.03` / image or layer** (40.5%+ below Official `$0.0504+`)
  - `4K`: **`$0.06` / image or layer** (47.1% below Official `$0.1134+`)
  - `8K` (`10880×6120` at `16:9`): **`$0.10` / image or layer** (**70.6% below Google Official `$0.3402`**, **41% below Google's offline Batch API `$0.1701`**, and **~75% below fal.ai `~$0.40`**)
  - Failed or moderated requests charge **`$0.00`**.

---

## 4 Included ComfyUI Nodes (`APIMODELS/NanoBanana3`)

| Node | Inputs | Outputs | Key Production Capability |
| :--- | :--- | :--- | :--- |
| **`NanoBanana3Generate`** | Prompt, `0.5K–8K`, 15 ratios (incl. `4:1`, `8:1`), `transparent`, `thinking_level`, up to 14 `IMAGE` refs | `IMAGE`, `MASK` (true RGBA alpha), `result_urls_json`, `task_id` | Die-cut POD stickers, 3D curved packaging typography, 8K print masters |
| **`NanoBanana3LayerSplit`** | Prompt, `num_layers` (`3–6`) or custom `layer_descriptions`, optional `base_image` | `all_layers` (`[N,H,W,3]`), `layer_alphas` (`[N,H,W]`), `background_layer0`, `layer_urls_json` | Decomposes posters & YouTube thumbnails into a clean inpainted background + isolated RGBA layers (`$0.06` for 3 layers @ 1K) |
| **`NanoBanana3MaskInpaint`** | `base_image`, `mask` (from ComfyUI **Mask Editor**), prompt, `invert_mask` | `IMAGE`, `MASK`, `result_url` | Thresholds ComfyUI masks into lossless binary PNG `mask_url` (`>127` editable, `<=127` pixel-locked) |
| **`NanoBanana3EditableSVG`** | Prompt, aspect ratio, `thinking_level`, `filename_prefix` | `svg_file_path`, `svg_xml`, `svg_url` | Writes live `<svg>` XML with editable `<g>` groups and `<text>` nodes straight to `ComfyUI/output/` |

---

## 15-Second Installation

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/apimodels/comfyui-nano-banana-3.git

# Set your API key once (or paste sk_... directly into the node widget)
export APIMODELS_API_KEY="sk_your_apimodels_key"
```

Restart ComfyUI and drag [`workflows/nano_banana_3_layer_split_workflow.json`](./workflows/nano_banana_3_layer_split_workflow.json) onto the canvas!

---

## Related Benchmarks, Prompts & Documentation

- **Browser Playground (Zero Code):** [https://apimodels.app/models/nano-banana-3](https://apimodels.app/models/nano-banana-3)
- **Interactive 3–6 RGBA Layer & Live Editable `<svg>` DOM Inspector:** [https://apimodels.app/nano-banana-3-layers-svg](https://apimodels.app/nano-banana-3-layers-svg)
- **Nano Banana 3 vs. GPT Image 2.6 (`Flare` & `Sunburst`) 2K Benchmark:** [https://apimodels.app/compare/nano-banana-3-vs-gpt-image-2-6](https://apimodels.app/compare/nano-banana-3-vs-gpt-image-2-6)
- **REST API Reference:** [https://apimodels.app/docs/nano-banana-3](https://apimodels.app/docs/nano-banana-3)
- **32 Tested Prompts (8 Scenarios):** [https://apimodels.app/nano-banana-3-prompts](https://apimodels.app/nano-banana-3-prompts) · [GitHub Dataset](https://github.com/apimodels/nano-banana-3-prompts)
- **5-Provider API Invoice Audit (vs Official / fal.ai / OpenRouter / KIE):** [https://apimodels.app/compare/gemini-nano-banana-3-api-providers](https://apimodels.app/compare/gemini-nano-banana-3-api-providers)
- **Fixing Nano Banana 3's "AI-Illustrated" Portrait Look:** [https://apimodels.app/blog/fix-nano-banana-3-ai-illustrated-look-photorealism-guide](https://apimodels.app/blog/fix-nano-banana-3-ai-illustrated-look-photorealism-guide)

## License

MIT — © 2026 [APIMODELS](https://apimodels.app)
