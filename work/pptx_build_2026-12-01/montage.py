from pathlib import Path
from PIL import Image, ImageDraw

directory = Path(__file__).parent
files = sorted(directory.glob("slide-*.png"))
tiles = []
for file in files:
    image = Image.open(file).convert("RGB")
    image.thumbnail((384, 216))
    tile = Image.new("RGB", (400, 246), "white")
    tile.paste(image, ((400 - image.width) // 2, 8))
    ImageDraw.Draw(tile).text((12, 224), file.stem, fill="#183D2E")
    tiles.append(tile)

montage = Image.new("RGB", (1600, 984), "#e7e9e4")
for index, tile in enumerate(tiles):
    montage.paste(tile, ((index % 4) * 400, (index // 4) * 246))
montage.save(directory / "montage.png")
print(f"{len(files)} slides; montage saved")
