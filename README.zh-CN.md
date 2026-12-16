# ComfyUI-Nano-Banana-3（Google `gemini-nano-banana-3` 拆图 / 遮罩 / 8K / 分层 SVG 自定义节点）

**[English](./README.md) | [简体中文](./README.zh-CN.md) | [日本語](./README.ja.md) | [한국어](./README.ko.md)**

零本地显存、零额外第三方 pip 依赖的 **Nano Banana 3（`gemini-nano-banana-3`）ComfyUI 自定义节点包**——完整打通 **原生 3–6 层 RGBA 图层拆分**、**真 4 通道透明底 PNG**、**ComfyUI Mask Editor 二值遮罩局部精修（`mask_url`）**、**0.5K 至 8K（`10880×6120`）超清直出** 与 **可编辑分层 `<svg>` 矢量文件落盘**。

- **普通轻薄本 / Mac 即可跑满 8K**：全部渲染与拆图补底在云端执行，零本地显卡要求。
- **注册即送 10 张 1K 免费额度**：使用 Gmail、Outlook、QQ、163 等主流邮箱在 **[apimodels.app/zh/models/nano-banana-3](https://apimodels.app/zh/models/nano-banana-3)** 注册自动到账 **`$0.20` 体验金**（可免费生 10 张 1K 透明底图或跑 3 次三图层海报拆分）。
- **固定一口价 + 开 `high` 推理零加价**：
  - `0.5K` / `1K`：**`$0.02` / 张（层）**（比 Google 官方 `$0.0336–$0.062` 省 40.5%–68%）
  - `2K`：**`$0.03` / 张（层）**
  - `4K`：**`$0.06` / 张（层）**
  - `8K`（16:9 达 `10880×6120`）：**`$0.10` / 张（层）**（比官方 `$0.3402` 直省 **70.6%**，比 fal.ai `~$0.40` 省 **75%**）
  - 1K 拆 3 层仅 **`$0.06`**（比同类渠道 `$0.09` 直降 **33.3%**）；失败或审核拒单实扣 **`$0.00`**。

## 四大核心节点（分类：`APIMODELS/NanoBanana3`）

1. **`NanoBanana3Generate`**：支持 `0.5K–8K`、15 种画幅比例（含 `4:1`、`8:1` 超宽横幅）、`background: "transparent"`、`thinking_level: "high"` 与最多 14 张参考图输入，同时输出 RGB `IMAGE` 与原生 Alpha `MASK`。
2. **`NanoBanana3LayerSplit`**：单次将海报或封面拆解为自动修补后的无遮挡背景层（`background_layer0`）+ 独立 RGBA 前景图层批次 `all_layers`（`[N, H, W, 3]`）。
3. **`NanoBanana3MaskInpaint`**：直接读取 ComfyUI 右键 `Open in MaskEditor` 绘制的选区，自动转换为同尺寸无损二值 PNG `mask_url`（白区重绘换材质、黑区像素 100% 锁定）。
4. **`NanoBanana3EditableSVG`**：调用 `output_format: "svg"` 将带 `<g>` 图层分组与 `<text>` 可编辑文本的 `.svg` 矢量文件直接保存到 `ComfyUI/output/`。

## 15 秒安装

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/apimodels/comfyui-nano-banana-3.git
export APIMODELS_API_KEY="sk_你的密钥"
```

重启 ComfyUI 后将 [`workflows/nano_banana_3_layer_split_workflow.json`](./workflows/nano_banana_3_layer_split_workflow.json) 拖入画布即可运行。

## 相关文档与实测指南

- **在线免代码工作台**：[https://apimodels.app/zh/models/nano-banana-3](https://apimodels.app/zh/models/nano-banana-3)
- **3–6 层 RGBA 拆图与可编辑 `<svg>` DOM 在线交互检验台**：[https://apimodels.app/zh/nano-banana-3-layers-svg](https://apimodels.app/zh/nano-banana-3-layers-svg)
- **Nano Banana 3 vs GPT Image 2.6 同题 2K 盲测与选型矩阵**：[https://apimodels.app/zh/compare/nano-banana-3-vs-gpt-image-2-6](https://apimodels.app/zh/compare/nano-banana-3-vs-gpt-image-2-6)
- **国内直连 API 指南**：[https://apimodels.app/zh/access/nano-banana-3-api-china](https://apimodels.app/zh/access/nano-banana-3-api-china)
- **32 组八大场景提示词库**：[https://apimodels.app/zh/nano-banana-3-prompts](https://apimodels.app/zh/nano-banana-3-prompts)
- **解决人像“AI 塑料感”实测指南**：[https://apimodels.app/zh/blog/fix-nano-banana-3-ai-illustrated-look-photorealism-guide](https://apimodels.app/zh/blog/fix-nano-banana-3-ai-illustrated-look-photorealism-guide)
