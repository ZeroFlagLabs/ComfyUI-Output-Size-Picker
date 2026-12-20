# ComfyUI Output Size Picker

**ZeroFlagLabs | v1.1.0**

A small, dependency-free ComfyUI custom node for choosing output dimensions and generating a native empty latent. Use the same dropdown to match a connected image, select a common fixed resolution, or choose Custom. No switches or manual dimension entry for ordinary use.

## Why this node?

Many sizing helpers focus on aspect-ratio calculation, separate width/height widgets, or a switch between input-image and manual dimensions. This node deliberately combines the following in one small standalone utility:

- **One selector:** Match original image, 11 fixed resolutions grouped by orientation, or Custom. No separate match-size switch.
- **Predictable output:** Every preset displays its requested pixel dimensions; alignment and independent overrides are explicit.
- **Image-to-video preparation:** Uses consistent high-resolution image presets, including exact 26:15 and 15:26 ratios for downstream Wan 832x480 and 480x832 resizing.
- **Native latent generation:** Connect directly to KSampler, or use the width, height and batch size outputs with other nodes. No separate empty-latent node is necessary.
- **Minimal installation:** No additional dependencies, JavaScript extensions or unrelated utility nodes.

The aim is convenient, predictable sizing, not to claim that other custom nodes lack these individual features.

## Installation

Clone into your ComfyUI custom nodes directory (or use your custom-node manager's install-by-Git-URL option):

```sh
git clone https://github.com/ZeroFlagLabs/ComfyUI-Output-Size-Picker.git
```

Restart ComfyUI. Search for **Output Size Picker (ZeroFlagLabs)**, in the ZeroFlagLabs category.

There are no additional Python packages to install.

## Usage

Connect an IMAGE to the optional image input if matching its dimensions. Connect the latent output to your usual sampler's latent input. Keep your existing model, text/image conditioning, sampler, seed, steps, CFG and denoise settings unchanged.

| Control | Behaviour |
| --- | --- |
| Output size | Match original image, a fixed resolution with aspect ratio, or Custom |
| Batch size | Number of generated empty latents, independent of reference image batch |
| Alignment | Nearest multiple of 8 (default), 16 or 32; ties round up |
| Width / height override | 0 uses selected dimensions; nonzero independently overrides that dimension. Custom requires both. |

The width, height and batch_size integer outputs can also feed other nodes. The info string reports the actual aligned dimensions and megapixels. Match original preserves the source dimensions when they already meet alignment; otherwise it rounds them. The input image is not resized or encoded by this node.

The dropdown is ordered Match original image, Square, Landscape, Portrait, Custom. Each preset shows orientation, aspect ratio and width x height; every landscape preset has a matching portrait preset. There are 11 fixed resolutions. For an arbitrary resolution, choose Custom and enter both overrides.

## Resolution presets

| Orientation | Aspect ratio | Resolution |
| --- | --- | --- |
| Square | 1:1 | 1280 x 1280 |
| Landscape | 4:3 | 1472 x 1104 |
| Landscape | 3:2 | 1536 x 1024 |
| Landscape | 16:9 | 1664 x 936 |
| Landscape | 26:15 | 1664 x 960 |
| Landscape | 21:9 | 1960 x 840 |
| Portrait | 3:4 | 1104 x 1472 |
| Portrait | 2:3 | 1024 x 1536 |
| Portrait | 9:16 | 936 x 1664 |
| Portrait | 15:26 | 960 x 1664 |
| Portrait | 9:21 | 840 x 1960 |

The default alignment of 8 preserves all listed ratios exactly. Alignment 16 or 32 can round individual dimensions and slightly alter the ratio. The presets target roughly 1.6 megapixels for image generation; resize downstream for video as required.

The 26:15 and 15:26 options are exactly twice the dimensions of Wan 832x480 and 480x832. This node creates standard image latents, not video latents.

**Upgrading from v1.0.1:** Removed dropdown presets remain accepted by the backend at their original dimensions for saved API prompts. If the ComfyUI frontend resets a removed selection when opening a saved workflow, select Custom and enter the original width and height, or choose a new preset. Check existing workflows before queueing.

## Compatibility

The node delegates latent generation to ComfyUI's native EmptyLatentImage.generate, rather than implementing another tensor format. It is useful with models and samplers that support that standard empty latent path, including Qwen Image Edit with the standard KSampler. It is not a replacement for specialised video, inpainting, encoded image or model-specific latent initialization. Choose alignment appropriate to the model; 8 reproduces the original standard-node dimensions.

Resolution changes may change image composition or quality, even with the same seed. At identical dimensions and settings, the native latent and seeded noise are identical. This utility does not improve or alter the model itself.

## Verification

Tested against the installed ComfyUI native latent generator and KSampler latent-format correction. Ten tests cover preset sizes, grouping and symmetry, legacy presets, exact aspect ratios and alignment, matching, custom dimensions, overrides, invalid inputs, batch size, exact native tensor equivalence, and seeded noise equivalence with SD1.5 and Wan21 latent formats. No full image-generation comparison claimed.

To run the tests using your ComfyUI Python environment, place ComfyUI's root and this repository on PYTHONPATH, run from the ComfyUI root, and execute `python <path-to-repository>/test_size_picker.py`.

## Licence

MIT. See LICENSE.
