"""
Underwater image enhancement pipeline.
Each function operates on a BGR numpy frame (as read by OpenCV) and returns
an enhanced BGR frame of the same shape. Designed to be toggled on/off and
composed together via `enhance_frame()`.
"""
import cv2
import numpy as np


def apply_clahe(frame: np.ndarray, clip_limit: float = 2.5, tile_grid_size: int = 8) -> np.ndarray:
    """Contrast Limited Adaptive Histogram Equalization on the L channel of LAB space."""
    lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(tile_grid_size, tile_grid_size))
    l_enhanced = clahe.apply(l)
    merged = cv2.merge((l_enhanced, a, b))
    return cv2.cvtColor(merged, cv2.COLOR_LAB2BGR)


def apply_gamma_correction(frame: np.ndarray, gamma: float = 1.4) -> np.ndarray:
    """Brightens (gamma>1) or darkens (gamma<1) the image via a lookup table."""
    inv_gamma = 1.0 / gamma
    table = np.array([((i / 255.0) ** inv_gamma) * 255 for i in range(256)]).astype("uint8")
    return cv2.LUT(frame, table)


def apply_white_balance(frame: np.ndarray) -> np.ndarray:
    """
    Simple Gray-World white balance to counter underwater blue/green color cast.
    """
    result = frame.astype(np.float32)
    avg_b, avg_g, avg_r = [np.mean(result[:, :, i]) for i in range(3)]
    avg_gray = (avg_b + avg_g + avg_r) / 3.0
    result[:, :, 0] *= (avg_gray / (avg_b + 1e-6))
    result[:, :, 1] *= (avg_gray / (avg_g + 1e-6))
    result[:, :, 2] *= (avg_gray / (avg_r + 1e-6))
    return np.clip(result, 0, 255).astype(np.uint8)


def apply_contrast_enhancement(frame: np.ndarray, alpha: float = 1.3, beta: int = 10) -> np.ndarray:
    """Linear contrast/brightness adjustment: new_pixel = alpha*pixel + beta."""
    return cv2.convertScaleAbs(frame, alpha=alpha, beta=beta)


def enhance_frame(
    frame: np.ndarray,
    use_clahe: bool = True,
    use_gamma: bool = True,
    use_white_balance: bool = True,
    use_contrast: bool = True,
) -> np.ndarray:
    """Apply the full enhancement pipeline in a sensible order. Each stage is optional."""
    out = frame
    if use_white_balance:
        out = apply_white_balance(out)
    if use_gamma:
        out = apply_gamma_correction(out)
    if use_clahe:
        out = apply_clahe(out)
    if use_contrast:
        out = apply_contrast_enhancement(out)
    return out
