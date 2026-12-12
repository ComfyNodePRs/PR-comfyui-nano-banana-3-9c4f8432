# ComfyUI-Nano-Banana-3（Google `gemini-nano-banana-3` レイヤー分割・透過PNG・8K・SVG カスタムノード）

**[English](./README.md) | [简体中文](./README.zh-CN.md) | [日本語](./README.ja.md) | [한국어](./README.ko.md)**

ローカルGPU（VRAM）不要・追加pip依存ゼロで Google DeepMind **Nano Banana 3**（`nano-banana-3` / `gemini-nano-banana-3`）を ComfyUI からフル活用できる公式 MIT オープンソース・カスタムノードパックです。

- **新規登録で1K画像10枚無料**：**[apimodels.app/ja/models/nano-banana-3](https://apimodels.app/ja/models/nano-banana-3)** に主要メール（Gmail / Outlook / iCloud / Yahoo 等）で登録すると **`$0.20` 無料クレジット**（1K 10枚分または3レイヤー分割3回分）が付与されます。
- **`thinking_level: "high"` 追加料金なしの完全定額**：`0.5K/1K $0.02`・`2K $0.03`・`4K $0.06`・`8K (10880×6120) $0.10`（Google公式比 **40.5%〜70.6%オフ**、エラー時は **`$0.00`**）。

## 収録ノード（4種）

1. **`NanoBanana3Generate`**：0.5K〜8K、15アスペクト比（`4:1` / `8:1` 対応）、4ch RGBA透過PNG、最大14枚参照編集。
2. **`NanoBanana3LayerSplit`**：ポスターやYouTubeサムネイルを補完済み背景（Layer 0）＋3〜6枚のRGBA前景レイヤーバッチ `[N,H,W,3]` に自動分割（1K 3レイヤー＝`$0.06`）。
3. **`NanoBanana3MaskInpaint`**：ComfyUI の **Mask Editor** で塗ったマスクを2値PNG `mask_url` に自動変換して部分再生成。
4. **`NanoBanana3EditableSVG`**：`<g>`グループと編集可能な`<text>`要素を保持したベクター `.svg` を `ComfyUI/output/` に直接保存。

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/apimodels/comfyui-nano-banana-3.git
export APIMODELS_API_KEY="sk_your_key"
```
