---
name: nanobanana-image
description: 'Generate or edit images using Google Gemini API via nanobanana. Triggers: "nanobanana", "generate image", "create image", "edit image", "AI drawing", "图片生成", "AI绘图", "图片编辑", "生成图片".'
allowed-tools: Read, Write, Glob, Grep, Task, Bash(cat:*), Bash(ls:*), Bash(tree:*), Bash(python3:*), Bash(uv:*)
---

# Nanobanana Image Generation Skill

Generate or edit images using Google Gemini API through the nanobanana tool.

## Requirements

1. **GEMINI_API_KEY**: Must be configured in `~/.nanobanana.env` or `export GEMINI_API_KEY=<your-api-key>`
2. **Run through `uv`**: the system Python usually lacks google-genai, Pillow and python-dotenv, so every command below runs the script with `uv run -q --no-project --with-requirements ${CLAUDE_PLUGIN_ROOT}/nanobanana-image/requirements.txt python ...`. uv installs the packages into its cache on first use; nothing is installed globally.
3. **Executable**: `${CLAUDE_PLUGIN_ROOT}/nanobanana-image/nanobanana.py`
4. **Model names**: `gemini-3.1-flash-image` and `gemini-3-pro-image` (the old `-preview` names return 404). To see what the key can use, list models whose name contains `image` with `genai.Client().models.list()`.

## Instructions

### For image generation

1. Ask the user for:
   - What they want to create (the prompt)
   - Desired aspect ratio/size (optional, defaults to 9:16 portrait)
   - Output filename (optional, auto-generates UUID if not specified)
   - Model preference (optional, defaults to gemini-3.1-flash-image)
   - Resolution (optional, defaults to 1K)

2. Run the nanobanana script with appropriate parameters:

   ```bash
   uv run -q --no-project --with-requirements ${CLAUDE_PLUGIN_ROOT}/nanobanana-image/requirements.txt python ${CLAUDE_PLUGIN_ROOT}/nanobanana-image/nanobanana.py --prompt "description of image" --output "filename.png"
   ```

3. Show the user the saved image path when complete

### For image editing

1. Ask the user for:
   - Input image file(s) to edit
   - What changes they want (the prompt)
   - Output filename (optional)

2. Run with input images:

   ```bash
   uv run -q --no-project --with-requirements ${CLAUDE_PLUGIN_ROOT}/nanobanana-image/requirements.txt python ${CLAUDE_PLUGIN_ROOT}/nanobanana-image/nanobanana.py --prompt "editing instructions" --input image1.png image2.png --output "edited.png"
   ```

## Available Options

### Aspect Ratios (--size)

- `1024x1024` (1:1) - Square
- `832x1248` (2:3) - Portrait
- `1248x832` (3:2) - Landscape
- `864x1184` (3:4) - Portrait
- `1184x864` (4:3) - Landscape
- `896x1152` (4:5) - Portrait
- `1152x896` (5:4) - Landscape
- `768x1344` (9:16) - Portrait (default)
- `1344x768` (16:9) - Landscape
- `1536x672` (21:9) - Ultra-wide

### Models (--model)

- `gemini-3.1-flash-image` (default) - Latest, fast generation
- `gemini-3-pro-image` - Higher quality, supports thinking/reasoning

### Resolution (--resolution)

- `1K` (default)
- `2K`
- `4K`

### Other Options

- `--no-search` - Disable Google Search grounding (enabled by default)
- `--no-think` - Disable thinking/reasoning mode

## Examples

### Generate a simple image

```bash
uv run -q --no-project --with-requirements ${CLAUDE_PLUGIN_ROOT}/nanobanana-image/requirements.txt python ${CLAUDE_PLUGIN_ROOT}/nanobanana-image/nanobanana.py --prompt "A serene mountain landscape at sunset with a lake"
```

### Generate with specific size and output

```bash
uv run -q --no-project --with-requirements ${CLAUDE_PLUGIN_ROOT}/nanobanana-image/requirements.txt python ${CLAUDE_PLUGIN_ROOT}/nanobanana-image/nanobanana.py \
  --prompt "Modern minimalist logo for a tech startup" \
  --size 1024x1024 \
  --output "logo.png"
```

### Generate landscape image with high resolution

```bash
uv run -q --no-project --with-requirements ${CLAUDE_PLUGIN_ROOT}/nanobanana-image/requirements.txt python ${CLAUDE_PLUGIN_ROOT}/nanobanana-image/nanobanana.py \
  --prompt "Futuristic cityscape with flying cars" \
  --size 1344x768 \
  --resolution 2K \
  --output "cityscape.png"
```

### Edit existing images

```bash
uv run -q --no-project --with-requirements ${CLAUDE_PLUGIN_ROOT}/nanobanana-image/requirements.txt python ${CLAUDE_PLUGIN_ROOT}/nanobanana-image/nanobanana.py \
  --prompt "Add a rainbow in the sky" \
  --input photo.png \
  --output "photo-with-rainbow.png"
```

### Use pro model for higher quality

```bash
uv run -q --no-project --with-requirements ${CLAUDE_PLUGIN_ROOT}/nanobanana-image/requirements.txt python ${CLAUDE_PLUGIN_ROOT}/nanobanana-image/nanobanana.py \
  --prompt "Detailed portrait of a cat in watercolor style" \
  --model gemini-3-pro-image \
  --output "cat-portrait.png"
```

## Error Handling

If the script fails:

- Check that `GEMINI_API_KEY` is exported or set in ~/.nanobanana.env
- Verify input image files exist and are readable
- Ensure the output directory is writable
- If no image is generated, try making the prompt more specific about wanting an image

## Best Practices

1. Be descriptive in prompts - include style, mood, colors, composition
2. For logos/graphics, use square aspect ratio (1024x1024)
3. For social media posts, use 9:16 for stories or 1:1 for posts
4. For wallpapers, use 16:9 or 21:9
5. Start with 1K resolution for testing, upgrade to 2K/4K for final output
6. Use gemini-3-pro-image for best quality, gemini-3.1-flash-image (default) for speed
