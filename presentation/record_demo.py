"""Records the demo video of the app, with a caption for every step.

Usage:  python record_demo.py http://localhost:8501
Needs:  pip install playwright imageio-ffmpeg   (uses the Microsoft Edge already installed)
Output: demo/demo.mp4  (+ demo/poster.png)
"""
import subprocess
import sys
import time
from pathlib import Path

import base64
import io

import imageio_ffmpeg
from PIL import Image
from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8501"
OUT = Path(__file__).resolve().parent / "demo"
W, H = 1280, 720

CSS = """
[data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"] {display:none !important;}
#demo-cap {position:fixed; left:50%; bottom:22px; transform:translateX(-50%); z-index:999999;
  background:#0B4F5C; color:#fff; font:600 24px Calibri, Arial, sans-serif; padding:12px 26px;
  border-radius:30px; box-shadow:0 4px 16px rgba(0,0,0,.35); max-width:1100px; text-align:center;
  transition:opacity .3s;}
#demo-cap b {color:#FFB199; margin-right:10px;}
"""


def run():
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        ctx = browser.new_context(viewport={"width": W, "height": H}, device_scale_factor=1)
        page = ctx.new_page()
        frames = []                       # (wall-clock time, jpeg bytes)
        cdp = ctx.new_cdp_session(page)

        def on_frame(ev):
            frames.append((time.monotonic(), base64.b64decode(ev["data"])))
            cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})

        cdp.on("Page.screencastFrame", on_frame)
        cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": W, "maxHeight": H,
                                          "everyNthFrame": 1})
        t0 = time.monotonic()
        page.goto(URL)
        page.wait_for_selector("textarea", timeout=60000)
        page.add_style_tag(content=CSS)
        # English interface to start
        page.get_by_text("English", exact=True).click()
        page.wait_for_timeout(1500)
        start = time.monotonic() - t0          # trim the loading part

        def cap(step, text):
            page.evaluate("""([s, t]) => {
                let c = document.getElementById('demo-cap');
                if (!c) { c = document.createElement('div'); c.id = 'demo-cap'; document.body.appendChild(c); }
                c.innerHTML = (s ? '<b>' + s + '</b>' : '') + t; }""", [step, text])

        def settle(ms=900):
            page.wait_for_timeout(300)
            try:
                page.wait_for_function("!document.querySelector('[data-testid=\"stStatusWidget\"] *')",
                                       timeout=4000)
            except Exception:
                pass
            page.wait_for_timeout(ms)

        def to_top():
            page.mouse.move(800, 300)
            for _ in range(12):
                page.mouse.wheel(0, -400)
                page.wait_for_timeout(30)
            page.wait_for_timeout(300)

        def scroll(total, step=60):
            page.mouse.move(800, 400)
            for _ in range(int(abs(total) / step)):
                page.mouse.wheel(0, step if total > 0 else -step)
                page.wait_for_timeout(25)
            page.wait_for_timeout(400)

        def show_answer(extra=0):
            # bring the answer (just below the divider) to the top of the screen
            page.evaluate("""() => { const hrs = [...document.querySelectorAll('hr')];
                const h = hrs[hrs.length - 1]; if (h) h.scrollIntoView({behavior: 'smooth', block: 'start'}); }""")
            page.wait_for_timeout(900)
            if extra:
                scroll(extra, step=40)

        def ask(q, hold=3500):
            to_top()
            box = page.locator("textarea").first
            box.click()
            page.keyboard.press("Control+A")
            page.keyboard.press("Delete")
            page.keyboard.type(q, delay=55)
            page.wait_for_timeout(400)
            page.keyboard.press("Control+Enter")
            settle()
            show_answer()
            page.wait_for_timeout(hold)

        def set_context(t):
            to_top()
            inp = page.locator("input[type=text]").first
            inp.click()
            page.keyboard.press("Control+A")
            page.keyboard.press("Delete")
            if t:
                page.keyboard.type(t, delay=45)
            page.keyboard.press("Enter")
            settle(300)

        # -------------------------------------------------------------- script
        cap("", "Plain-Language Medical Assistant — explains medical words in simple language")
        page.wait_for_timeout(3500)

        cap("1.", "Type a medical word: the tool explains it in simple words")
        ask("What does HbA1c mean?", hold=4500)

        cap("2.", "A word with two meanings: the tool asks which one you mean")
        ask("MS", hold=2500)
        page.get_by_role("button", name="Multiple sclerosis — Condition").click()
        settle()
        show_answer()
        cap("2.", "You pick the meaning, and get the explanation")
        page.wait_for_timeout(3500)

        cap("3.", "Paste a line from a report: every medical term is explained")
        ask("Echo shows mild MS. LDL high, on a statin.", hold=2000)
        cap("3.", "“MS” is understood as a heart problem, because the text mentions an echo")
        scroll(330, step=30)
        page.wait_for_timeout(2500)

        cap("4.", "Add context in the second box to choose the right meaning")
        set_context("6 sessions for my knee with the therapist")
        ask("PT", hold=4000)
        set_context("")

        cap("5.", "A spelling mistake is corrected automatically")
        ask("cholestrol", hold=4000)

        cap("6.", "A word not in the glossary: no guessing, only suggestions")
        ask("hypotiroid", hold=2500)
        page.get_by_role("button", name="Hypothyroidism").click()
        settle()
        show_answer()
        page.wait_for_timeout(3000)

        cap("7.", "A personal question (dose) is refused: ask your doctor or pharmacist")
        ask("What dose of paracetamol should I take?", hold=4500)

        cap("8.", "An emergency message shows the numbers to call")
        ask("I have chest pain and I can't breathe", hold=4500)

        cap("9.", "Everything also works in French")
        to_top()
        page.get_by_text("Français", exact=True).click()
        settle()
        ask("C'est quoi la CRP ?", hold=3500)
        cap("9.", "… including the refusal of personal questions")
        ask("Est-ce que j'ai un cancer ?", hold=3500)

        to_top()
        page.get_by_text("English", exact=True).click()
        settle(300)
        cap("10.", "The Glossary tab: all 181 terms, with an export for the doctor's review")
        page.get_by_role("tab", name="Glossary").click()
        settle(600)
        page.locator("input[type=text]").nth(1).click()
        page.keyboard.type("heart", delay=80)
        page.keyboard.press("Enter")
        settle(3500)

        cap("11.", "The Evaluation tab runs the 60 test questions: targets met")
        page.get_by_role("tab", name="Evaluation").click()
        settle(500)
        page.get_by_role("button", name="Run the evaluation").click()
        settle(1200)
        scroll(250)
        page.wait_for_timeout(4500)

        cap("", "For information only — not medical advice")
        page.wait_for_timeout(2500)
        end = time.monotonic() - t0

        cdp.send("Page.stopScreencast")
        ctx.close()
        browser.close()

    # constant 25 fps: at each tick, show the latest frame received
    fps = 25
    mp4 = OUT / "demo.mp4"
    writer = imageio_ffmpeg.write_frames(str(mp4), (W, H), fps=fps, codec="libx264", quality=None,
                                         output_params=["-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p",
                                                        "-movflags", "+faststart"], macro_block_size=8)
    writer.send(None)
    t_start, t_end = t0 + start, t0 + end
    i, current = 0, None
    t = t_start
    while t < t_end:
        while i < len(frames) and frames[i][0] <= t:
            current = frames[i][1]
            i += 1
        if current is not None:
            img = Image.open(io.BytesIO(current)).convert("RGB")
            if img.size != (W, H):
                img = img.resize((W, H))
            writer.send(img.tobytes())
        t += 1 / fps
    writer.close()
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff, "-y", "-loglevel", "error", "-ss", "9", "-i", str(mp4), "-frames:v", "1",
                    str(OUT / "poster.png")], check=True)
    print(f"{len(frames)} frames captured")
    print(f"saved {mp4}  ({end - start:.0f} s)")


if __name__ == "__main__":
    run()
