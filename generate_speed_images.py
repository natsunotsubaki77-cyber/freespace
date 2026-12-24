"""
はやさくらべ 用のリアルな画像を一括生成するスクリプト（おおきさくらべ と同じ作り方）
Gemini 画像生成 API を使用。背景はマゼンタ単色で作り、process_speed_images.py で透過する。
"""
import os
import sys
import time
from dotenv import load_dotenv
from google import genai
from PIL import Image

load_dotenv()
API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    raise RuntimeError("環境変数 GEMINI_API_KEY を .env ファイルに設定してください")

HERE = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(HERE, "games", "speed-compare", "raw")
os.makedirs(OUTPUT_DIR, exist_ok=True)

client = genai.Client(api_key=API_KEY)
MODEL = "gemini-3.1-flash-image-preview"

STYLE = (
    "Photorealistic, high quality, natural lighting, like a professional photograph. "
    "The ENTIRE subject is fully visible from top to bottom and left to right, nothing cropped, "
    "centered with a small margin around it. "
    "Background: one completely flat solid pure magenta color (#FF00FF) filling everything behind the subject. "
    "No ground, no floor, no road, no water, no shadow, no scenery, no other objects, no text, no watermark."
)
SIDE = " Seen exactly from the side (profile view), moving toward the RIGHT side of the picture (facing right)."
KID = " The child is the same child as in the reference photo (same face, hair, t-shirt, shorts and sneakers)."

images = {
    "walk": "A cheerful Japanese elementary school child walking happily, mid-stride, arms swinging naturally, full body from head to shoes, wearing a t-shirt, shorts and sneakers." + KID + SIDE,
    "run": "A cheerful Japanese elementary school child running fast, dynamic running pose with one foot off the ground and arms pumping, full body from head to shoes, wearing a t-shirt, shorts and sneakers." + KID + SIDE,
    "tricycle": "A small Japanese child (about 3 years old, black ponytail, striped t-shirt, denim overalls, red sneakers) happily riding a classic simple red kids' tricycle. The tricycle has EXACTLY THREE wheels in total: ONE bigger front wheel on the right side of the picture, directly below the handlebar, with the pedals attached to the center of this front wheel; and TWO smaller rear wheels side by side on one axle at the left, behind the child. One single seat only, one handlebar connected straight down through the fork to the front wheel. The child's hands hold the handlebar and the feet are on the front wheel pedals. No extra wheels, no training wheels, no second seat. Full body, whole tricycle visible." + SIDE,
    "bicycle": "A Japanese elementary school child riding a blue kids' bicycle, wearing a helmet, pedaling, full body, the whole bicycle visible including both wheels." + KID + SIDE,
    "bear_run": "A large brown bear (Ussuri brown bear) running fast on all four legs, full body." + SIDE,
    "horse": "A brown thoroughbred racehorse galloping at full speed with all legs stretched, with a jockey in colorful silks riding it, full body including all legs and tail." + SIDE,
    "cheetah": "A cheetah sprinting at full speed with its body stretched out and legs extended, full body from nose to tip of tail." + SIDE,
    "ferry": "A large white Japanese long-distance car ferry ship with a blue stripe on the hull, complete ship from bow to stern including the whole hull down to the bottom of the keel (as if lifted out of the water), no text on the hull." + SIDE,
    "train": "One single car of a modern Japanese commuter train (like JR East E235 series), stainless steel silver body with a green stripe, front cab car with driver's window, including bogies and wheels, no rails, no track, no text." + SIDE,
    "f1": "A modern Formula 1 racing car, red, no sponsor logos, no numbers, no text, complete car including all wheels and the rear wing." + SIDE,
    "falcon": "A peregrine falcon diving at high speed with wings tucked back, streamlined body, head pointing to the right, full bird including tail.",
    "maglev": "The lead car of the JR Central L0 series superconducting maglev train (Chuo Shinkansen), white with a blue stripe, very long pointed nose, one single car only, no guideway, no text." + SIDE,
    "fighter": "A modern gray jet fighter aircraft (like the Japan Air Self-Defense Force F-15J Eagle) flying, landing gear up, no markings, no numbers, no text, complete aircraft." + SIDE,
}
# 同じ子に見えるよう、おおきさくらべ の子どもの写真を見せる
KID_REF = os.path.join(HERE, "games", "size-compare", "raw", "kid.png")
REF_NAMES = {"walk", "run", "bicycle"}


def generate(name, prompt):
    path = os.path.join(OUTPUT_DIR, f"{name}.png")
    if os.path.exists(path):
        print(f"  [SKIP] {name}")
        return True
    contents = [f"{STYLE}\n\nSubject: {prompt}"]
    if name in REF_NAMES:
        contents.insert(0, Image.open(KID_REF))
    try:
        res = client.models.generate_content(
            model=MODEL,
            contents=contents,
            config=genai.types.GenerateContentConfig(response_modalities=["IMAGE", "TEXT"]),
        )
        for part in res.candidates[0].content.parts:
            if part.inline_data is not None:
                with open(path, "wb") as f:
                    f.write(part.inline_data.data)
                print(f"  [OK] {name}")
                return True
        print(f"  [WARN] {name}: no image")
        return False
    except Exception as e:
        print(f"  [ERROR] {name}: {e}")
        return False


def main():
    names = sys.argv[1:] or list(images)
    ok = 0
    for i, name in enumerate(names, 1):
        print(f"[{i}/{len(names)}] {name}")
        ok += generate(name, images[name])
        time.sleep(3)
    print(f"=== 完了 {ok}/{len(names)} ===")


if __name__ == "__main__":
    main()
