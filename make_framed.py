#!/usr/bin/env python3
import os
import sys
from pathlib import Path
from PIL import Image, ImageFilter

BACKGROUND_FILE = "background.png"

def create_mockup(painting_path, output_path="mockup.png", final_size=1024, painting_scale=0.8):
    # Load background
    bg = Image.open(BACKGROUND_FILE).convert("RGBA")
    bg = bg.resize((final_size, final_size))

    # Load painting
    painting = Image.open(painting_path).convert("RGBA")

    # Scale based on width and height constraints
    max_width = int(final_size * painting_scale)
    max_height = int(final_size * painting_scale)
    aspect_ratio = painting.width / painting.height

    # Choose the limiting dimension
    if (max_width / aspect_ratio) > max_height:
        target_height = max_height
        target_width = int(target_height * aspect_ratio)
    else:
        target_width = max_width
        target_height = int(target_width / aspect_ratio)

    painting = painting.resize((target_width, target_height), Image.LANCZOS)

    # --- Create a SOFT shadow ---
    shadow = Image.new("RGBA", painting.size, (0, 0, 0, 0))
    # Use lower alpha (~80 instead of 180)
    shadow_layer = Image.new("RGBA", painting.size, (0, 0, 0, 20))
    shadow = Image.alpha_composite(shadow, shadow_layer)
    # Increase blur radius (30 instead of 15)
    shadow = shadow.filter(ImageFilter.GaussianBlur(15))

    # Calculate centered position
    x = (bg.width - painting.width) // 2
    y = (bg.height - painting.height) // 2

    # Offset shadow slightly for realism (~10 px down/right)
    shadow_offset = (x + 5, y + 5)
    bg.alpha_composite(shadow, shadow_offset)

    # Paste painting itself
    bg.alpha_composite(painting, (x, y))

    # Save final image
    bg.convert("RGB").save(output_path, "PNG")
    print(f"✅ Mockup saved as: {output_path}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 make_mockup.py <input_dir> <output_dir>")
        sys.exit(1)

    input_dir = Path(sys.argv[1])
    output_dir = Path(sys.argv[2])
    output_dir.mkdir(exist_ok=True)

    supported_ext = {".png", ".jpg", ".jpeg"}
    images = [p for p in input_dir.iterdir() if p.suffix.lower() in supported_ext]

    if not images:
        print("❌ No images found in input directory.")
        sys.exit(1)

    for img_path in images:
        output_path = output_dir / f"framed_{img_path.stem}.png"
        if os.path.exists(output_path):
            continue
        try:
            create_mockup(img_path, output_path)
        except Exception as e:
            print(f"Failed. Skipping {output_path}, {e}")

    print("✅ All images processed.")
