
import re
import unicodedata
import numpy as np
from PIL import Image, ImageOps

SIZE = 224
SEED = 42
MEAN = np.array([0.485, 0.456, 0.406])   # ImageNet
STD = np.array([0.229, 0.224, 0.225])


def load_rgb(p):
    """Open an image; transparency is composited onto a white background."""
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    return Image.alpha_composite(bg, im).convert("RGB")


def preprocess(p, size=SIZE):
    """RGB, aspect ratio kept, white padding to size x size (PIL image)."""
    return ImageOps.pad(load_rgb(p), (size, size), color=(255, 255, 255))


def to_tensor_norm(im):
    """PIL image -> normalised CHW float32 array (ImageNet mean/std), for CNNs."""
    a = (np.asarray(im, dtype=np.float32) / 255 - MEAN) / STD
    return a.transpose(2, 0, 1).astype(np.float32)


def clean_title(s):
    """NFKC, unify dashes, double space -> comma (lost separator), lowercase."""
    s = unicodedata.normalize("NFKC", s).strip()
    s = s.replace("–", "-")
    s = re.sub(r"\s{2,}", ", ", s)
    return s.lower()
