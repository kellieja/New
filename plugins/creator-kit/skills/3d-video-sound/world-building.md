# Build a 3D world

Five tools that chain together. Only Blender MCP connects to Claude; MapAnything, Hunyuan3D and UniRig are separate AI models, and Poly Haven is an asset library. Facts come from each project's own pages, read 2026-12-28. Only the Blender MCP server was started here, without Blender attached; the three models were not run.

## Start small

Blender MCP plus Poly Haven is enough for most scenes and needs no special graphics card. Add a model only when the job calls for it, and check the GPU first (`nvidia-smi`). With no suitable card, use the browser demo.

| Step | Tool | GPU | Browser demo |
|---|---|---|---|
| 1. Real place from photos or video | MapAnything | NVIDIA in practice; no minimum stated | [demo](https://huggingface.co/spaces/facebook/map-anything) |
| 2. Object or character from one image | Hunyuan3D-2 | 6 GB shape, 16 GB with texture | [demo](https://huggingface.co/spaces/tencent/Hunyuan3D-2) |
| 3. Skeleton so a character can move | UniRig | NVIDIA, 8 GB or more | None listed |
| 4. Models, textures and lighting | Poly Haven | None | [polyhaven.com](https://polyhaven.com) |
| 5. Put it together | Blender MCP | None stated | None |

## Licences: check before the work starts

- **Hunyuan3D:** ask where the user is. Its licence does not apply in the EU, UK or South Korea, so don't use it there. Above 1 million monthly users it needs a separate licence from Tencent.
- **MapAnything:** the default weights are non-commercial (CC-BY-NC 4.0). Use `facebook/map-anything-apache` for anything that may earn money, YouTube included.
- **UniRig:** the code and the [released weights](https://huggingface.co/VAST-AI/UniRig) are MIT.
- **Poly Haven:** assets are CC0, with no credit needed.
- **Blender MCP:** GPL-3.0 or later. That covers the software, not normally the scenes made with it.

## Blender MCP and Poly Haven

Needs Blender 3.0+, Python 3.10+ and `uv`.

```bash
uvx mcp-for-blender install-addon
claude mcp add blender -e BLENDER_MCP_SAFE_MODE=1 -e DISABLE_TELEMETRY=true -- uvx mcp-for-blender
```

Then restart Blender, enable **MCP for Blender** under Edit > Preferences > Add-ons, and connect from its panel. Tick Poly Haven there to import its assets; it needs no account. Large downloads can freeze Blender for a while.

It runs Python inside Blender on the user's computer:
- Save the `.blend` file before each big change.
- Leave safe mode on. It is off by default, and checks scripts before they run.
- Don't auto-approve `execute_blender_code`.
- Keep its port on localhost. It has no password, so anyone who can reach it can run code.

## MapAnything

```bash
git clone https://github.com/facebookresearch/map-anything.git && cd map-anything
conda create -n mapanything python=3.12 -y && conda activate mapanything
pip install -e .
python scripts/demo_images_only_inference.py --image_folder PHOTOS --apache --save_glb --output_path scene.glb
```

`--apache` picks the weights that allow commercial use. Expect a rough scan: use it as a layout guide in Blender, fix its scale and rotation, and rebuild what the camera sees up close.

## Hunyuan3D-2

```bash
git clone https://github.com/Tencent-Hunyuan/Hunyuan3D-2.git && cd Hunyuan3D-2
pip install -r requirements.txt && pip install -e .
```

```python
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline
pipeline = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained('tencent/Hunyuan3D-2')
mesh = pipeline(image='object.png')[0]
mesh.export('object.glb')
```

This makes the shape only. Texture needs two extra parts compiled; follow the README. Version 2.1 needs 29 GB for shape and texture, so prefer 2 unless the card is large. Set the real-world size in Blender.

## UniRig

The hardest of the five to install: Python 3.11 plus `spconv`, `torch_scatter` and `torch_cluster` builds that match the CUDA version. Follow [its README](https://github.com/VAST-AI-Research/UniRig). Then, from the repo folder:

```bash
bash launch/inference/generate_skeleton.sh --input hero.glb --output hero_skeleton.fbx
bash launch/inference/generate_skin.sh --input hero_skeleton.fbx --output hero_skin.fbx
bash launch/inference/merge.sh --source hero_skin.fbx --target hero.glb --output hero_rigged.glb
```

Check the skeleton in Blender before the skin step. Merge from the skin file; the skeleton file alone gives a character that doesn't deform. This adds bones, not animation.
