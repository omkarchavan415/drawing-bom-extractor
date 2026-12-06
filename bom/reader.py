"""Return positioned words in PDF points for both digital and scanned sheets."""
import os
import shutil
from pathlib import Path

import cv2
import numpy as np
import pytesseract


def words(page):
    native = page.get_text("words")
    if native:
        return [(x, y, right, bottom, text) for x, y, right, bottom, text, *_ in native]
    if not shutil.which("tesseract"):
        exe = Path(os.environ.get("ProgramFiles", "")) / "Tesseract-OCR/tesseract.exe"
        if exe.exists():
            pytesseract.pytesseract.tesseract_cmd = str(exe)
    os.environ.setdefault("OMP_THREAD_LIMIT", "1")
    cv2.setNumThreads(1)
    scale = 3
    import pymupdf
    pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), colorspace=pymupdf.csGRAY)
    gray = np.asarray(pix.pil_image())
    ink = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
    small = cv2.resize(ink, None, fx=0.5, fy=0.5)
    lines = cv2.HoughLinesP(small, 1, np.pi / 1800, 100, minLineLength=160, maxLineGap=5)
    if lines is not None:
        angles = [np.degrees(np.arctan2(y2-y1, x2-x1)) for x1,y1,x2,y2 in lines.reshape(-1,4)]
        near_horizontal = [angle for angle in angles if abs(angle) < 5]
        if near_horizontal:
            height, width = ink.shape
            matrix = cv2.getRotationMatrix2D((width/2,height/2), np.median(near_horizontal), 1)
            ink = cv2.warpAffine(ink, matrix, (width,height))
    for size in [(95,1),(1,95)]:
        rules = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones(size, np.uint8))
        mask = cv2.dilate(rules, np.ones((3,3), np.uint8))
        ink[mask > 0] = 0
    from .ocr import read_fragments
    return read_fragments(ink, scale)
