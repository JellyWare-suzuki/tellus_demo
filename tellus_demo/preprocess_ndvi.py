"""
Minimal NDVI generator using rasterio and numpy.
Reads a GeoTIFF with RED (band 3) and NIR (band 4) and saves a scaled PNG.
"""

from pathlib import Path

import numpy as np
import rasterio
from rasterio.enums import Resampling


def compute_ndvi(red: np.ndarray, nir: np.ndarray) -> np.ndarray:
    """Return NDVI array scaled to 0-255 uint8."""
    red = red.astype(np.float32)
    nir = nir.astype(np.float32)
    denominator = nir + red
    # Avoid division by zero by adding a tiny epsilon where needed.
    denominator = np.where(denominator == 0, 1e-6, denominator)
    ndvi = (nir - red) / denominator
    ndvi_scaled = ((ndvi + 1) / 2) * 255
    ndvi_scaled = np.clip(ndvi_scaled, 0, 255).astype(np.uint8)
    return ndvi_scaled


def main() -> None:
    base_dir = Path(__file__).parent
    input_path = base_dir / "downloaded" / "scene.tif"
    output_path = base_dir / "tellus_sample.png"

    with rasterio.open(input_path) as src:
        red = src.read(3, resampling=Resampling.bilinear)
        nir = src.read(4, resampling=Resampling.bilinear)
        ndvi_img = compute_ndvi(red, nir)

        profile = src.profile
        profile.update(
            driver="PNG",
            dtype=rasterio.uint8,
            count=1,
        )

        with rasterio.open(output_path, "w", **profile) as dst:
            dst.write(ndvi_img, 1)

    print(f"Saved NDVI PNG to {output_path}")


if __name__ == "__main__":
    main()
