import cv2
import numpy as np
import random
from PIL import Image

EFFECTS = ["grayscale", "sepia", "posterize", "vivid", "cartoon", "noise"]
RARITY_WEIGHTS = {
    "common": 0.55,
    "rare": 0.30,
    "epic": 0.10,
    "legendary": 0.05,
}


def pick_rarity():
    r = random.random()
    cum = 0.0
    for n, w in RARITY_WEIGHTS.items():
        cum += w
        if r <= cum:
            return n
    return "common"


def pick_effect(rarity: str = None):
    if rarity == "legendary":
        return random.choice(["cartoon", "vivid", "noise"])
    if rarity == "epic":
        return random.choice(["posterize", "vivid", "sepia"])
    return random.choice(EFFECTS)


def apply_random_effect(img: np.ndarray, effect: str) -> np.ndarray:
    if effect == "grayscale":
        out = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        out = cv2.cvtColor(out, cv2.COLOR_GRAY2BGR)
    elif effect == "sepia":
        kernel = np.array([[0.272, 0.534, 0.131],
                           [0.349, 0.686, 0.168],
                           [0.393, 0.769, 0.189]])
        out = cv2.transform(img, kernel)
        out = np.clip(out, 0, 255).astype(np.uint8)
    elif effect == "posterize":
        levels = 5
        out = np.floor(img / (256/levels)) * (256/levels)
        out = out.astype(np.uint8)
    elif effect == "vivid":
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[...,1] = np.clip(hsv[...,1] * 1.4, 0, 255)
        hsv[...,2] = np.clip(hsv[...,2] * 1.2, 0, 255)
        out = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    elif effect == "cartoon":
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blur = cv2.medianBlur(gray, 7)
        edges = cv2.adaptiveThreshold(blur, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                      cv2.THRESH_BINARY, 9, 2)
        color = cv2.bilateralFilter(img, d=9, sigmaColor=250, sigmaSpace=250)
        out = cv2.bitwise_and(color, color, mask=edges)
    elif effect == "noise":
        noise = np.random.normal(0, 15, img.shape).astype(np.int16)
        out = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    else:
        out = img
    return out


def polaroid_effect(img: np.ndarray, caption: str = "Random Cheki") -> np.ndarray:
    h, w = img.shape[:2]
    border = 24
    caption_h = 60
    canvas_h = h + border * 2 + caption_h
    canvas_w = w + border * 2
    canvas = np.zeros((canvas_h, canvas_w, 3), dtype=np.uint8)
    canvas.fill(0)
    x = border
    y = border
    canvas[y:y+h, x:x+w] = img
    cv2.rectangle(canvas, (0,0), (canvas_w-1, canvas_h-1), (255,255,255), 4)
    cv2.rectangle(canvas, (x, y+h+8), (x+w, y+h+caption_h-8), (20,20,20), -1)
    cv2.putText(canvas, caption, (x+10, y+h+caption_h-20), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (230,230,230), 2, cv2.LINE_AA)
    mask = np.zeros_like(canvas, dtype=np.uint8)
    cv2.rectangle(mask, (x, y), (x+w, y+h), (255,255,255), -1)
    alpha = np.zeros((canvas_h, canvas_w, 1), dtype=np.uint8)
    alpha[mask[...,0] == 255] = 255
    return canvas


def auto_tags_from_image(img: np.ndarray) -> list[str]:
    tags = []
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=6)
    if len(faces) > 0:
        tags.append("face")
        tags.append("portrait")
    h, w = img.shape[:2]
    resized = cv2.resize(img, (64,64))
    avg = resized.mean(axis=(0,1))
    if avg[2] > avg[1] and avg[2] > avg[0]:
        tags.append("warm")
    if avg[0] > avg[1] and avg[0] > avg[2]:
        tags.append("cool")
    if avg.mean() > 150:
        tags.append("bright")
    tags.extend(["cheki", "random", "story"])
    unique = []
    for t in tags:
        if t not in unique:
            unique.append(t)
    return unique


def auto_title_from_image(img: np.ndarray) -> str:
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=6)
    h, w = img.shape[:2]
    resized = cv2.resize(img, (64, 64))
    avg = resized.mean(axis=(0, 1))
    r, g, b = avg[2], avg[1], avg[0]
    if len(faces) > 0:
        return "Portrait Glow"
    if r > g and r > b:
        if r > 170:
            return "Sunset Rose"
        return "Pink Dream"
    if b > r and b > g:
        return "Sky Whisper"
    if g > r and g > b:
        return "Emerald Garden"
    if avg.mean() > 170:
        return "Bright Moment"
    return "Secret Polaroid"
