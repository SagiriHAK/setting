import random
import string

def gen_lb():

    n = random.randint(8, 10)

    chars = string.ascii_letters + string.digits

    return "LB" + "".join(
        random.choice(chars)
        for _ in range(n)
    )

def main():
  text = gen_lb()
  print(type(text))
  print(text)

if __name__ =="__main__":
  main()

#############

import os
import cv2
import math
import random
import string
import numpy as np

from PIL import Image
from PIL import ImageDraw
from PIL import ImageFont
from PIL import ImageFilter


# =====================================
# 出力先
# =====================================

OUTPUT_DIR = "output"

os.makedirs(OUTPUT_DIR, exist_ok=True)


# =====================================
# フォント一覧
# =====================================

FONTS = [
    "fonts/handwriting1.ttf",
    "fonts/handwriting2.ttf",
]


# =====================================
# ランダム文字列
# =====================================

CHARS = string.ascii_letters + string.digits


def gen_text():

    n = random.randint(8, 10)

    core = "".join(
        random.choice(CHARS)
        for _ in range(n)
    )

    if random.random() < 0.5:
        return "LB" + core

    return "#" + core + "#"


# =====================================
# 背景生成
# =====================================

def make_background(w, h):

    bg = np.ones((h, w), dtype=np.uint8) * random.randint(220, 255)

    # 明度ムラ
    noise = np.random.normal(
        0,
        random.uniform(3, 10),
        (h, w)
    )

    bg = np.clip(bg + noise, 0, 255)

    return bg.astype(np.uint8)


# =====================================
# PIL描画
# =====================================

def draw_text(text):

    font_path = random.choice(FONTS)

    font_size = random.randint(40, 72)

    font = ImageFont.truetype(
        font_path,
        font_size
    )

    dummy = Image.new("L", (1, 1), 255)
    d = ImageDraw.Draw(dummy)

    bbox = d.textbbox((0, 0), text, font=font)

    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    margin = 40

    w = text_w + margin * 2
    h = text_h + margin * 2

    bg = make_background(w, h)

    img = Image.fromarray(bg)

    draw = ImageDraw.Draw(img)

    x = margin + random.randint(-5, 5)
    y = margin + random.randint(-5, 5)

    # 濃度ゆらぎ
    color = random.randint(0, 60)

    draw.text(
        (x, y),
        text,
        fill=color,
        font=font
    )

    return img


# =====================================
# 回転
# =====================================

def random_rotate(img):

    angle = random.uniform(-7, 7)

    return img.rotate(
        angle,
        expand=True,
        fillcolor=255
    )


# =====================================
# ブレ
# =====================================

def add_blur(img):

    radius = random.uniform(0.3, 1.2)

    return img.filter(
        ImageFilter.GaussianBlur(radius)
    )


# =====================================
# OpenCV変換
# =====================================

def pil_to_cv(img):

    return np.array(img)


# =====================================
# ノイズ
# =====================================

def add_noise(img):

    noise_level = random.uniform(3, 15)

    noise = np.random.normal(
        0,
        noise_level,
        img.shape
    )

    noisy = img.astype(np.float32) + noise

    noisy = np.clip(noisy, 0, 255)

    return noisy.astype(np.uint8)


# =====================================
# かすれ
# =====================================

def add_erosion(img):

    if random.random() < 0.5:

        k = random.choice([1, 2])

        kernel = np.ones((k, k), np.uint8)

        img = cv2.erode(
            img,
            kernel,
            iterations=1
        )

    return img


# =====================================
# 太字化
# =====================================

def add_dilation(img):

    if random.random() < 0.5:

        k = random.choice([1, 2])

        kernel = np.ones((k, k), np.uint8)

        img = cv2.dilate(
            img,
            kernel,
            iterations=1
        )

    return img


# =====================================
# JPEG劣化
# =====================================

def jpeg_artifact(img):

    quality = random.randint(30, 95)

    encode_param = [
        int(cv2.IMWRITE_JPEG_QUALITY),
        quality
    ]

    _, enc = cv2.imencode(
        ".jpg",
        img,
        encode_param
    )

    dec = cv2.imdecode(enc, 0)

    return dec


# =====================================
# affine歪み
# =====================================

def affine_transform(img):

    h, w = img.shape

    src = np.float32([
        [0, 0],
        [w, 0],
        [0, h]
    ])

    shift = 5

    dst = np.float32([
        [
            random.randint(-shift, shift),
            random.randint(-shift, shift)
        ],
        [
            w + random.randint(-shift, shift),
            random.randint(-shift, shift)
        ],
        [
            random.randint(-shift, shift),
            h + random.randint(-shift, shift)
        ]
    ])

    M = cv2.getAffineTransform(src, dst)

    out = cv2.warpAffine(
        img,
        M,
        (w, h),
        borderValue=255
    )

    return out


# =====================================
# 生成
# =====================================

def generate_one(idx):

    text = gen_text()

    img = draw_text(text)

    img = random_rotate(img)

    img = add_blur(img)

    img = pil_to_cv(img)

    img = affine_transform(img)

    img = add_noise(img)

    img = add_erosion(img)

    img = add_dilation(img)

    img = jpeg_artifact(img)

    filename = f"{idx:06d}.jpg"

    path = os.path.join(
        OUTPUT_DIR,
        filename
    )

    cv2.imwrite(path, img)

    return filename, text


# =====================================
# main
# =====================================

def main():

    label_path = os.path.join(
        OUTPUT_DIR,
        "label.txt"
    )

    N = 10000

    with open(label_path, "w") as f:

        for i in range(N):

            filename, text = generate_one(i)

            f.write(
                f"{filename}\t{text}\n"
            )

            if i % 100 == 0:
                print(i, text)


if __name__ == "__main__":
    main()