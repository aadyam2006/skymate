import os
from PIL import Image, ImageDraw, ImageFont

icons_dir = r"C:\Users\Admin\.gemini\antigravity\scratch\skymate\apps\web\icons"
os.makedirs(icons_dir, exist_ok=True)

def create_app_icon(size):
    # Create image with dark navy background
    img = Image.new("RGBA", (size, size), (6, 9, 17, 255))
    draw = ImageDraw.Draw(img)
    
    # Outer glow / gradient circle
    pad = int(size * 0.08)
    radius = int(size * 0.22)
    
    # Gradient badge back
    draw.rounded_rectangle([pad, pad, size - pad, size - pad], radius=radius, fill=(15, 23, 42, 255), outline=(14, 165, 233, 200), width=int(size * 0.02))
    
    # Inner glowing circle
    cx, cy = size // 2, size // 2
    r_glow = int(size * 0.32)
    draw.ellipse([cx - r_glow, cy - r_glow, cx + r_glow, cy + r_glow], fill=(14, 165, 233, 40), outline=(56, 189, 248, 120), width=int(size * 0.015))
    
    # Draw airplane silhouette
    # Normalized coordinates centered at (0.5, 0.5)
    plane_poly = [
        (cx, cy - int(size * 0.26)),           # Nose tip
        (cx + int(size * 0.04), cy - int(size * 0.12)),
        (cx + int(size * 0.28), cy + int(size * 0.04)),  # Right wing tip
        (cx + int(size * 0.26), cy + int(size * 0.09)),  # Right wing base
        (cx + int(size * 0.04), cy + int(size * 0.05)),
        (cx + int(size * 0.04), cy + int(size * 0.18)),  # Tail junction
        (cx + int(size * 0.12), cy + int(size * 0.24)),  # Right tail tip
        (cx + int(size * 0.10), cy + int(size * 0.27)),
        (cx, cy + int(size * 0.22)),                     # Tail base
        (cx - int(size * 0.10), cy + int(size * 0.27)),
        (cx - int(size * 0.12), cy + int(size * 0.24)),  # Left tail tip
        (cx - int(size * 0.04), cy + int(size * 0.18)),  # Tail junction
        (cx - int(size * 0.04), cy + int(size * 0.05)),
        (cx - int(size * 0.26), cy + int(size * 0.09)),  # Left wing base
        (cx - int(size * 0.28), cy + int(size * 0.04)),  # Left wing tip
        (cx - int(size * 0.04), cy - int(size * 0.12)),
    ]
    
    draw.polygon(plane_poly, fill=(255, 255, 255, 255), outline=(56, 189, 248, 255))
    
    # Radar ring accent
    r_outer = int(size * 0.38)
    draw.arc([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer], start=-45, end=45, fill=(34, 197, 94, 220), width=int(size * 0.02))
    
    return img

for sz in [192, 512, 1024]:
    icon = create_app_icon(sz)
    out_path = os.path.join(icons_dir, f"icon-{sz}.png")
    icon.save(out_path, format="PNG")
    print(f"Generated {out_path} ({sz}x{sz})")

# Apple touch icon (180x180)
apple_icon = create_app_icon(180)
apple_path = os.path.join(icons_dir, "apple-touch-icon.png")
apple_icon.save(apple_path, format="PNG")
print(f"Generated {apple_path} (180x180)")

# Favicon (64x64)
fav = create_app_icon(64)
fav_path = r"C:\Users\Admin\.gemini\antigravity\scratch\skymate\apps\web\favicon.png"
fav.save(fav_path, format="PNG")
print(f"Generated {fav_path} (64x64)")
