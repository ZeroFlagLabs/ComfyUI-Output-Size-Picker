"""Run with the installed ComfyUI Python, with its root on sys.path."""
import unittest
import torch
import comfy.sample
import comfy.latent_formats
from nodes import EmptyLatentImage, MAX_RESOLUTION
from size_picker import ZFLOutputSizePicker, PRESETS, LEGACY_PRESETS, MATCH, CUSTOM, resolve_size

class Model:
    def __init__(self, fmt):
        self.fmt = fmt
    def get_model_object(self, name):
        assert name == "latent_format"
        return self.fmt

class PickerTests(unittest.TestCase):
    def test_presets(self):
        for name, dims in PRESETS.items():
            with self.subTest(name=name):
                self.assertEqual(resolve_size(name), tuple(((d + 4) // 8) * 8 for d in dims))

    def test_order_and_symmetry(self):
        options = ZFLOutputSizePicker.INPUT_TYPES()["required"]["output_size"][0]
        self.assertEqual(options[0], MATCH)
        self.assertEqual(options[-1], CUSTOM)
        groups = [name.split(" (")[0] for name in options[1:-1]]
        self.assertEqual(groups, ["Square"] + ["Landscape"] * 5 + ["Portrait"] * 5)
        landscape = {dims for name, dims in PRESETS.items() if name.startswith("Landscape")}
        portrait = {dims for name, dims in PRESETS.items() if name.startswith("Portrait")}
        self.assertEqual({(h,w) for w,h in landscape}, portrait)
        self.assertNotIn((1472,1144), PRESETS.values())
        self.assertNotIn((1472,1140), PRESETS.values())
        self.assertNotIn((1140,1472), PRESETS.values())
        self.assertEqual(len(PRESETS), 11)

    def test_legacy_and_alignment(self):
        self.assertEqual(len(ZFLOutputSizePicker.INPUT_TYPES()["required"]["output_size"][0]), 13)
        for name, dims in LEGACY_PRESETS.items():
            self.assertNotIn(name, PRESETS)
            self.assertEqual(resolve_size(name), dims)
            self.assertIs(ZFLOutputSizePicker.VALIDATE_INPUTS(name), True)
        self.assertIsNot(ZFLOutputSizePicker.VALIDATE_INPUTS("invalid"), True)
        for name, (w, h) in PRESETS.items():
            ratio = name.split("(")[1].split(")")[0]
            a, b = map(int, ratio.split(":"))
            self.assertEqual(w * b, h * a)
            self.assertEqual(resolve_size(name), (w, h))
            self.assertIs(ZFLOutputSizePicker.VALIDATE_INPUTS(name), True)
        self.assertEqual(resolve_size("Landscape (WAN 480) | 832 x 480", alignment="32"), (832,480))
        self.assertEqual(resolve_size("Portrait (WAN 720) | 720 x 1280"), (720,1280))
        self.assertEqual(resolve_size("Landscape (16:9) | 1664 x 928"), (1664,928))
        for name in PRESETS:
            for alignment in ("8","16","32"):
                dims = resolve_size(name, alignment=alignment)
                self.assertTrue(all(x % int(alignment) == 0 for x in dims))

    def test_match(self):
        image = torch.empty((2, 1144, 1472, 3), device="cpu")
        self.assertEqual(resolve_size(MATCH, image), (1472, 1144))
        self.assertEqual(resolve_size(MATCH, image, alignment="16"), (1472, 1152))

    def test_custom(self):
        self.assertEqual(resolve_size(CUSTOM, width_override=1920, height_override=1080), (1920, 1080))
        self.assertEqual(resolve_size(CUSTOM, width_override=1920, height_override=1080, alignment="16"), (1920, 1088))
        self.assertEqual(resolve_size(CUSTOM, width_override=1, height_override=1), (16, 16))
        self.assertEqual(resolve_size(CUSTOM, width_override=MAX_RESOLUTION, height_override=MAX_RESOLUTION), (MAX_RESOLUTION, MAX_RESOLUTION))

    def test_overrides(self):
        self.assertEqual(resolve_size("Landscape (4:3) | 1472 x 1104", height_override=1144), (1472, 1144))
        self.assertEqual(resolve_size("Landscape (4:3) | 1472 x 1104", width_override=1600), (1600, 1104))

    def test_invalid(self):
        for args, kw in [
            ((MATCH,), {}), ((CUSTOM,), {}), (("invalid",), {}),
            ((CUSTOM,), dict(width_override=0, height_override=128)),
            ((CUSTOM,), dict(width_override=MAX_RESOLUTION+1, height_override=128)),
            ((MATCH,), dict(image=torch.empty(1, 3, 8))),
            ((next(iter(PRESETS)),), dict(alignment="7")),
        ]:
            with self.subTest(args=args, kw=list(kw)):
                with self.assertRaises(ValueError):
                    resolve_size(*args, **kw)

    def test_native_equivalence(self):
        p = ZFLOutputSizePicker()
        for name, (w,h) in PRESETS.items():
            with self.subTest(name=name):
                w,h = ((w+4)//8)*8, ((h+4)//8)*8
                native, = EmptyLatentImage().generate(w,h,1)
                output, width, height, batch, info = p.pick(name)
                self.assertEqual((width,height,batch), (w,h,1))
                self.assertEqual(native.keys(), output.keys())
                self.assertEqual(native["samples"].dtype, output["samples"].dtype)
                self.assertEqual(native["samples"].device, output["samples"].device)
                self.assertEqual(native["downscale_ratio_spacial"], output["downscale_ratio_spacial"])
                self.assertTrue(torch.equal(native["samples"], output["samples"]))
                self.assertIn(f"{w} x {h}", info)

    def test_original_seed_and_channels(self):
        p = ZFLOutputSizePicker()
        native, = EmptyLatentImage().generate(1472,1144,1)
        output, *_ = p.pick(CUSTOM,width_override=1472,height_override=1144)
        for fmt in [comfy.latent_formats.SD15(), comfy.latent_formats.Wan21()]:
            with self.subTest(format=type(fmt).__name__):
                def fix(x):
                    return comfy.sample.fix_empty_latent_channels(Model(fmt), x["samples"], x.get("downscale_ratio_spacial"))
                a,b=fix(native),fix(output)
                self.assertTrue(torch.equal(a,b))
                self.assertTrue(torch.equal(comfy.sample.prepare_noise(a,1061103241865023),comfy.sample.prepare_noise(b,1061103241865023)))

    def test_batch(self):
        latent,w,h,batch,_=ZFLOutputSizePicker().pick("Square (1:1) | 1280 x 1280",batch_size=3)
        self.assertEqual(batch,3)
        self.assertEqual(tuple(latent["samples"].shape),(3,4,160,160))
        with self.assertRaises(ValueError):
            ZFLOutputSizePicker().pick("Square (1:1) | 1280 x 1280",batch_size=0)

if __name__ == "__main__":
    unittest.main(argv=["test_size_picker.py"],verbosity=2)
