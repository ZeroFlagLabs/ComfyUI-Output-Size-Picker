"""One dropdown, optional reference image and native ComfyUI latent generation."""

from nodes import EmptyLatentImage, MAX_RESOLUTION

MATCH = "Match original image"
CUSTOM = "Custom"
PRESETS = {
    "Square (1:1) | 1280 x 1280": (1280, 1280),
    "Landscape (4:3) | 1472 x 1104": (1472, 1104),
    "Landscape (3:2) | 1536 x 1024": (1536, 1024),
    "Landscape (16:9) | 1664 x 936": (1664, 936),
    "Landscape (26:15) | 1664 x 960": (1664, 960),
    "Landscape (21:9) | 1960 x 840": (1960, 840),
    "Portrait (3:4) | 1104 x 1472": (1104, 1472),
    "Portrait (2:3) | 1024 x 1536": (1024, 1536),
    "Portrait (9:16) | 936 x 1664": (936, 1664),
    "Portrait (15:26) | 960 x 1664": (960, 1664),
    "Portrait (9:21) | 840 x 1960": (840, 1960),
}
# Preserve the exact dimensions of removed presets for saved API prompts.
LEGACY_PRESETS = {
    "Square (1:1) | 1024 x 1024": (1024, 1024),
    "Square (1:1) | 1328 x 1328": (1328, 1328),
    "Square (WAN 480) | 512 x 512": (512, 512),
    "Square (WAN 720) | 768 x 768": (768, 768),
    "Landscape (3:2) | 1584 x 1056": (1584, 1056),
    "Landscape (16:9) | 1664 x 928": (1664, 928),
    "Landscape (16:9) | 1920 x 1080": (1920, 1080),
    "Landscape (WAN 480) | 832 x 480": (832, 480),
    "Landscape (WAN 720) | 1280 x 720": (1280, 720),
    "Portrait (2:3) | 1056 x 1584": (1056, 1584),
    "Portrait (9:16) | 928 x 1664": (928, 1664),
    "Portrait (9:16) | 1080 x 1920": (1080, 1920),
    "Portrait (WAN 480) | 480 x 832": (480, 832),
    "Portrait (WAN 720) | 720 x 1280": (720, 1280),
}
SIZES = [MATCH, *PRESETS, CUSTOM]


def align_dimension(value, multiple):
    """Nearest valid multiple, with ties rounded upwards."""
    value, multiple = int(value), int(multiple)
    if multiple not in (8, 16, 32):
        raise ValueError("Alignment must be 8, 16 or 32.")
    if not 1 <= value <= MAX_RESOLUTION:
        raise ValueError(f"Image dimension must be between 1 and {MAX_RESOLUTION}.")
    result = max(16, multiple, ((value + multiple // 2) // multiple) * multiple)
    return min(result, MAX_RESOLUTION // multiple * multiple)


def resolve_size(output_size, image=None, width_override=0, height_override=0, alignment="8"):
    if output_size == MATCH:
        if image is None:
            raise ValueError("Connect an image to use Match original image.")
        if image.ndim != 4 or image.shape[-1] not in (1, 3, 4):
            raise ValueError("Expected a ComfyUI IMAGE tensor (batch, height, width, channels).")
        height, width = image.shape[1:3]
    elif output_size == CUSTOM:
        if not width_override or not height_override:
            raise ValueError("Custom requires both width_override and height_override.")
        width, height = width_override, height_override
    elif output_size in PRESETS:
        width, height = PRESETS[output_size]
    elif output_size in LEGACY_PRESETS:
        width, height = LEGACY_PRESETS[output_size]
    else:
        raise ValueError(f"Unknown output size: {output_size}")
    if width_override:
        width = width_override
    if height_override:
        height = height_override
    return align_dimension(width, alignment), align_dimension(height, alignment)


class ZFLOutputSizePicker:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "output_size": (SIZES, {"default": MATCH, "tooltip": "Match a reference image, choose a fixed resolution, or enter custom dimensions."}),
                "batch_size": ("INT", {"default": 1, "min": 1, "max": 64, "tooltip": "Number of output latents, independent of the input image batch."}),
                "alignment": (["8", "16", "32"], {"default": "8", "tooltip": "Round each dimension to the nearest multiple. 8 matches the standard Empty Latent Image node."}),
                "width_override": ("INT", {"default": 0, "min": 0, "max": MAX_RESOLUTION, "step": 8, "tooltip": "0 uses the selected size. Nonzero overrides width."}),
                "height_override": ("INT", {"default": 0, "min": 0, "max": MAX_RESOLUTION, "step": 8, "tooltip": "0 uses the selected size. Nonzero overrides height."}),
            },
            "optional": {"image": ("IMAGE", {"tooltip": "Reference image for Match original image. Not used for preset or custom sizes."})},
        }

    @classmethod
    def VALIDATE_INPUTS(cls, output_size):
        if output_size in SIZES or output_size in LEGACY_PRESETS:
            return True
        return f"Unknown output size: {output_size}"

    RETURN_TYPES = ("LATENT", "INT", "INT", "INT", "STRING")
    RETURN_NAMES = ("latent", "width", "height", "batch_size", "info")
    FUNCTION = "pick"
    CATEGORY = "ZeroFlagLabs"
    DESCRIPTION = "Choose an output resolution and create a standard native ComfyUI empty latent. Does not change model, reference conditioning, sampling or denoise settings."

    def pick(self, output_size, batch_size=1, alignment="8", width_override=0, height_override=0, image=None):
        if not 1 <= batch_size <= 64:
            raise ValueError("Batch size must be between 1 and 64.")
        width, height = resolve_size(output_size, image, width_override, height_override, alignment)
        latent, = EmptyLatentImage().generate(width, height, batch_size)
        info = f"{width} x {height} | {width * height / 1_000_000:.2f} MP | batch {batch_size}"
        return latent, width, height, batch_size, info


NODE_CLASS_MAPPINGS = {"ZFLOutputSizePicker": ZFLOutputSizePicker}
NODE_DISPLAY_NAME_MAPPINGS = {"ZFLOutputSizePicker": "Output Size Picker (ZeroFlagLabs)"}
