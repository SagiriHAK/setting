# =========================
# 正規表現
# =========================

PATTERNS = [
    re.compile(r"^LB[A-Za-z0-9]{8,10}$"),
    re.compile(r"^\#[A-Za-z0-9]{8,10}\#$"),
]

# =========================
# OCR 初期化
# =========================

ocr = PaddleOCR(
    use_angle_cls=False,
    lang="en",
    det=False,
    rec=True,
    rec_char_dict_path="custom_dict.txt",
    use_gpu=True,   # GPUないならFalse
)


# =========================
# 前処理
# =========================

def preprocess(img):

    # grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # enlarge
    gray = cv2.resize(
        gray,
        None,
        fx=2.5,
        fy=2.5,
        interpolation=cv2.INTER_CUBIC
    )

    # denoise
    gray = cv2.GaussianBlur(gray, (3, 3), 0)

    # adaptive threshold
    binary = cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        15
    )

    # ensure black text on white background
    black_ratio = np.mean(binary < 128)

    if black_ratio > 0.5:
        binary = 255 - binary

    # add padding
    binary = cv2.copyMakeBorder(
        binary,
        20,
        20,
        20,
        20,
        cv2.BORDER_CONSTANT,
        value=255
    )

    return binary
