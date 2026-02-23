from PIL import Image
import os

SITE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../site"))
ASSETS_DIR = os.path.join(SITE_ROOT, "assets")
IMG_PATH = os.path.join(ASSETS_DIR, "images", "default-social.jpg")

out_32 = os.path.join(ASSETS_DIR, "favicon-32x32.png")
out_apple = os.path.join(ASSETS_DIR, "apple-touch-icon.png")
out_ico = os.path.join(SITE_ROOT, "favicon.ico")

def make_square(img, size, bg_color=(26, 39, 68)): # Navy background
    # The default_social is 1200x630. We want a central square.
    width, height = img.size
    min_dim = min(width, height)
    # Crop the center square
    left = (width - min_dim) / 2
    top = (height - min_dim) / 2
    right = (width + min_dim) / 2
    bottom = (height + min_dim) / 2
    cropped = img.crop((left, top, right, bottom))
    # Resize to target
    return cropped.resize((size, size), Image.Resampling.LANCZOS)

def main():
    if not os.path.exists(IMG_PATH):
        print(f"Error: Could not find image at {IMG_PATH}")
        return

    print("Generating favicons from M logo...")
    img = Image.open(IMG_PATH).convert("RGBA")
    
    # Generate 32x32
    img_32 = make_square(img, 32)
    img_32.save(out_32, format="PNG")
    print(f"Created: {out_32}")
    
    # Generate 180x180 (Apple Touch Icon)
    img_180 = make_square(img, 180)
    img_180.save(out_apple, format="PNG")
    print(f"Created: {out_apple}")
    
    # Generate favicon.ico (Multiple sizes: 16, 32, 48)
    icon_sizes = [(16, 16), (32, 32), (48, 48)]
    img_square = make_square(img, 256)
    img_square.save(out_ico, format="ICO", sizes=icon_sizes)
    print(f"Created: {out_ico}")

if __name__ == "__main__":
    main()
