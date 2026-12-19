"""Safe image validation and optional PyTorch model inference."""

from __future__ import annotations

from io import BytesIO

from PIL import Image, UnidentifiedImageError

MAX_IMAGE_BYTES = 12 * 1024 * 1024
MAX_IMAGE_PIXELS = 20_000_000
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}


def validate_image(data: bytes) -> Image.Image:
    if not data:
        raise ValueError("The image is empty.")
    if len(data) > MAX_IMAGE_BYTES:
        raise ValueError("Image must be 12 MB or smaller.")
    try:
        with Image.open(BytesIO(data)) as image:
            if image.format not in ALLOWED_FORMATS:
                raise ValueError("Use a JPEG, PNG, or WebP image.")
            width, height = image.size
            if width < 32 or height < 32:
                raise ValueError("Image must be at least 32 × 32 pixels.")
            if width * height > MAX_IMAGE_PIXELS:
                raise ValueError("Image dimensions are too large (maximum 20 megapixels).")
            image.verify()
        with Image.open(BytesIO(data)) as image:
            return image.convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("The uploaded file is not a valid supported image.") from exc


def predict_image(data: bytes, checkpoint_path: str) -> list[tuple[str, float]]:
    """Load a locally trained ResNet18 checkpoint and return class probabilities."""
    from pathlib import Path
    import torch
    from torchvision import models, transforms

    path = Path(checkpoint_path)
    if not path.is_file():
        raise FileNotFoundError(f"No trained checkpoint found at {path}.")
    checkpoint = torch.load(path, map_location="cpu", weights_only=True)
    classes = checkpoint.get("classes")
    if not isinstance(classes, list) or not classes:
        raise ValueError("Checkpoint does not contain a valid class list.")
    model = models.resnet18(weights=None)
    model.fc = torch.nn.Linear(model.fc.in_features, len(classes))
    model.load_state_dict(checkpoint["model_state"])
    model.eval()
    image = validate_image(data)
    size = int(checkpoint.get("image_size", 224))
    transform = transforms.Compose([
        transforms.Resize((size, size)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])
    with torch.inference_mode():
        scores = torch.softmax(model(transform(image).unsqueeze(0)), dim=1)[0]
    return sorted([(classes[i], float(scores[i])) for i in range(len(classes))], key=lambda item: item[1], reverse=True)
