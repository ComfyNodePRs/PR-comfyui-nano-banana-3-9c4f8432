# ComfyUI-Nano-Banana-3 (Google `gemini-nano-banana-3` 레이어 분리 · 투명 PNG · 8K · SVG 커스텀 노드)

**[English](./README.md) | [简体中文](./README.zh-CN.md) | [日本語](./README.ja.md) | [한국어](./README.ko.md)**

로컬 GPU(VRAM) 없이 Google DeepMind **Nano Banana 3**(`nano-banana-3` / `gemini-nano-banana-3`)의 모든 고급 기능을 ComfyUI에서 바로 사용할 수 있는 공식 MIT 오픈소스 커스텀 노드입니다.

- **가입 즉시 1K 10장 무료 체험**: **[apimodels.app/ko/models/nano-banana-3](https://apimodels.app/ko/models/nano-banana-3)** 에서 일반 이메일(Gmail, Outlook 등)로 가입하면 **`$0.20` 무료 크레딧**(1K 10장 또는 3레이어 분리 3회)이 지급됩니다.
- **`thinking_level: "high"` 추가 요금 없는 고정 단가**: `0.5K/1K $0.02` · `2K $0.03` · `4K $0.06` · `8K (10880×6120) $0.10` (Google 공식 대비 **40.5%~70.6% 절감**, 실패 작업 **`$0.00`**).

## 포함된 4가지 노드

1. **`NanoBanana3Generate`**: 0.5K~8K, 15가지 화면 비율(`4:1`, `8:1` 포함), 4채널 RGBA 투명 PNG, 최대 14장 참조 이미지 편집.
2. **`NanoBanana3LayerSplit`**: 포스터·유튜브 썸네일을 복원된 깨끗한 배경(Layer 0) + 3~6개 RGBA 전경 레이어 배치 `[N,H,W,3]`로 자동 분리 (1K 3레이어 `$0.06`).
3. **`NanoBanana3MaskInpaint`**: ComfyUI **Mask Editor**로 칠한 마스크를 무손실 흑백 PNG `mask_url`로 자동 변환해 지정 영역만 정밀 인페인팅.
4. **`NanoBanana3EditableSVG`**: `<g>` 그룹과 편집 가능한 `<text>` 노드가 살아 있는 벡터 `.svg` 파일을 `ComfyUI/output/` 폴더에 즉시 저장.

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/apimodels/comfyui-nano-banana-3.git
export APIMODELS_API_KEY="sk_your_key"
```
