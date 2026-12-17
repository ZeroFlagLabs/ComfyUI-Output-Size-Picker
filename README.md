# ComfyUI Output Size Picker

**ZeroFlagLabs | v1.0.0**

A small, dependency-free ComfyUI custom node for choosing output dimensions and generating a native empty latent. Use the same dropdown to match a connected image, select a common fixed resolution, or choose Custom. No switches or manual dimension entry for ordinary use.

## Why this node?

Many sizing helpers focus on aspect-ratio calculation, separate width/height widgets, or a switch between input-image and manual dimensions. This node deliberately combines the following in one small standalone utility:

- **One selector:** Match original image, 22 fixed resolutions grouped by orientation, or Custom. No separate match-size switch.
- **Predictable output:** Every preset displays its requested pixel dimensions; alignment and independent overrides are explicit.
- **Image-to-video preparation:** Includes commonly used Qwen Image sizes and Wan 480p/720p reference-image sizes alongside general-purpose resolutions.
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

The dropdown is ordered Match original image, Square, Landscape, Portrait, Custom. Each preset shows orientation, aspect ratio and width x height; every landscape preset has a matching portrait preset. There are 22 fixed resolutions. For an arbitrary resolution, choose Custom and enter both overrides.

## Resolution presets

| Orientation | General / Qwen-style | Wan reference-image preparation |
| --- | --- | --- |
| Square | 1024x1024, 1328x1328 | 512x512, 768x768 |
| Landscape | 1472x1104, 1472x1140 (legacy), 1584x1056, 1664x928, 1664x936, 1920x1080, 1960x840 | 832x480, 1280x720 |
| Portrait | 1104x1472, 1140x1472 (legacy), 1056x1584, 928x1664, 936x1664, 1080x1920, 840x1960 | 480x832, 720x1280 |

The legacy 1140-pixel dimension is included for historical workflow compatibility, not as an exact 4:3 ratio. With alignment 8 it rounds to 1144; with alignment 16 or 32 it rounds to 1136 or 1152 respectively. The reported dimensions are the actual aligned dimensions. The Qwen 1664x928 pair is an approximate 16:9 resolution; 1664x936 is exactly 16:9.

The Wan labels indicate useful reference-image preparation sizes, not a guarantee of support by every Wan checkpoint. In particular the square sizes are optional image-preparation conveniences rather than official supported video resolutions. This node creates standard image latents, not video latents. See [Qwen Image](https://github.com/QwenLM/Qwen-Image) and [Wan 2.2](https://github.com/Wan-Video/Wan2.2) for model-specific guidance.

## Compatibility

The node delegates latent generation to ComfyUI's native EmptyLatentImage.generate, rather than implementing another tensor format. It is useful with models and samplers that support that standard empty latent path, including Qwen Image Edit with the standard KSampler. It is not a replacement for specialised video, inpainting, encoded image or model-specific latent initialization. Choose alignment appropriate to the model; 8 reproduces the original standard-node dimensions.

Resolution changes may change image composition or quality, even with the same seed. At identical dimensions and settings, the native latent and seeded noise are identical. This utility does not improve or alter the model itself.

## Verification

Tested against the installed ComfyUI native latent generator and KSampler latent-format correction. Ten tests cover preset sizes, grouping and symmetry, legacy/Wan sizes and alignment, matching, custom dimensions, overrides, invalid inputs, batch size, exact native tensor equivalence, and seeded noise equivalence with SD1.5 and Wan21 latent formats. No full image-generation comparison claimed.

To run the tests using your ComfyUI Python environment, place ComfyUI's root and this repository on PYTHONPATH, run from the ComfyUI root, and execute `python <path-to-repository>/test_size_picker.py`.

## Licence

MIT. See LICENSE.
