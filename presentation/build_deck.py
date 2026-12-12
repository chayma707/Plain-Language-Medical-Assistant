"""Builds the 10-minute presentation (python-pptx)."""
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
FIG = HERE.parent / "report" / "figures"

# palette: deep teal (care), coral (safety), soft teal tint
TEAL = RGBColor(0x0B, 0x4F, 0x5C)
TEAL2 = RGBColor(0x13, 0x7C, 0x8B)
TINT = RGBColor(0xE6, 0xF2, 0xF3)
CORAL = RGBColor(0xE4, 0x5A, 0x3C)
CORAL_T = RGBColor(0xFC, 0xEA, 0xE5)
INK = RGBColor(0x1E, 0x29, 0x2E)
MUTED = RGBColor(0x5F, 0x6B, 0x70)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREEN = RGBColor(0x1E, 0x8A, 0x4C)
HEAD, BODY = "Cambria", "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def bg(slide, color):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = color


def text(slide, x, y, w, h, runs, size=16, color=INK, bold=False, font=BODY, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, spacing=None, name=None):
    """runs: str, or list of paragraphs; a paragraph is str or list of (text, {opts})."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    paras = [runs] if isinstance(runs, str) else runs
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        if spacing:
            para.space_after = Pt(spacing)
        parts = [(p, {})] if isinstance(p, str) else p
        for t, o in parts:
            r = para.add_run()
            r.text = t
            r.font.size = Pt(o.get("size", size))
            r.font.bold = o.get("bold", bold)
            r.font.italic = o.get("italic", False)
            r.font.name = o.get("font", font)
            r.font.color.rgb = o.get("color", color)
    return tb


def box(slide, x, y, w, h, fill, radius=0.08, name=None, line=None):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = radius
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line:
        s.line.color.rgb = line
        s.line.width = Pt(1.25)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    if name:
        s.name = name
    return s


def circle(slide, x, y, d, fill, label, size=20, color=WHITE):
    s = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    s.line.fill.background()
    s.shadow.inherit = False
    tf = s.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.size, r.font.bold, r.font.name = Pt(size), True, BODY
    r.font.color.rgb = color
    return s


def title(slide, t, color=TEAL):
    text(slide, 0.7, 0.5, 11.9, 0.9, t, size=36, bold=True, font=HEAD, color=color, name="Title")


def footer(slide, n, dark=False):
    c = RGBColor(0xA9, 0xC9, 0xCE) if dark else MUTED
    text(slide, 0.7, 7.0, 8, 0.3, "Plain-Language Medical Assistant  ·  For information only — not medical advice",
         size=10, color=c)
    text(slide, 11.6, 7.0, 1.0, 0.3, str(n), size=10, color=c, align=PP_ALIGN.RIGHT)


def new(dark=False):
    s = prs.slides.add_slide(BLANK)
    bg(s, TEAL if dark else WHITE)
    return s


# ---------------------------------------------------------------- 1 title
s = new(dark=True)
circle(s, 0.7, 1.55, 0.9, CORAL, "+", size=36)
text(s, 0.7, 2.75, 11, 1.8, "Plain-Language\nMedical Assistant", size=54, bold=True, font=HEAD, color=WHITE)
text(s, 0.7, 4.75, 11, 0.6, "Explaining medical words in simple French and English", size=22,
     color=RGBColor(0xCF, 0xE6, 0xE9))
text(s, 0.7, 6.2, 11, 0.4, "Doctoline × Academic AI PEP  ·  Project 02  ·  [Your name]  ·  December 2026", size=14,
     color=RGBColor(0xA9, 0xC9, 0xCE))
s.notes_slide.notes_text_frame.text = (
    "(~20 s) Hello. My project is a small assistant that explains medical words in simple language, "
    "in French and English. In ten minutes I will show you the idea, how it works, a live demo, and the results.")

# ------------------------------------------------------------ 2 problem
s = new()
title(s, "Medical reports are hard to read")
box(s, 0.7, 1.75, 6.3, 2.9, TINT, name="Report card")
text(s, 1.1, 2.05, 5.6, 0.4, "A real-looking line from a report", size=14, color=MUTED, bold=True)
hl = {"color": CORAL, "bold": True}
text(s, 1.1, 2.6, 5.6, 2.3, [
    [("Echo", hl), (": mild ", {}), ("MS", hl), (".", {})],
    [("LDL", hl), (" 1.9 g/L, ", {}), ("CRP", hl), (" elevated,", {})],
    [("eGFR", hl), (" 75, on a ", {}), ("statin", hl), (".", {})],
], size=26, font=HEAD, spacing=6)
text(s, 0.7, 4.95, 6.3, 0.9, "6 words out of 12 need a dictionary — and “MS” can even mean two different diseases.",
     size=16, color=INK)
pts = [("Patients worry", "They read the report alone, at home, before seeing the doctor."),
       ("Time is short", "The consultation is spent explaining words instead of next steps."),
       ("Staff ask too", "Reception and admin staff meet the same abbreviations every day.")]
for i, (h, d) in enumerate(pts):
    y = 1.8 + i * 1.5
    circle(s, 7.7, y, 0.6, TEAL2, str(i + 1), size=18)
    text(s, 8.55, y - 0.02, 4.1, 0.4, h, size=20, bold=True, color=TEAL)
    text(s, 8.55, y + 0.45, 4.1, 0.8, d, size=15, color=INK)
footer(s, 2)
s.notes_slide.notes_text_frame.text = (
    "(~45 s) Look at this line. For a doctor it is clear. For a patient, half of the words are unknown: echo, MS, LDL, "
    "CRP, eGFR, statin. Patients worry, the consultation time goes into explaining vocabulary, and non-medical staff "
    "have the same problem.")

# ---------------------------------------------------------------- 3 idea
s = new()
title(s, "Our idea: explain words — and only explain")
cols = [(0.7, "What it does", TEAL, TINT, "✓", [
            "Explains one medical word (“HbA1c”)",
            "Explains every term in a short text",
            "Asks “which one?” when a word has two meanings",
            "Works in French and English"]),
        (6.9, "What it never does", CORAL, CORAL_T, "✗", [
            "Say what disease you have",
            "Say if your result is normal",
            "Give a dose or a treatment",
            "Replace your doctor"])]
for x, h, c, t, sym, items in cols:
    box(s, x, 1.75, 5.75, 4.3, t)
    circle(s, x + 0.4, 2.05, 0.7, c, sym, size=24)
    text(s, x + 1.3, 2.15, 4.2, 0.5, h, size=24, bold=True, color=c, font=HEAD)
    text(s, x + 0.45, 3.05, 5.0, 2.9, items, size=18, color=INK, spacing=12)
box(s, 0.7, 6.25, 11.95, 0.55, TEAL, radius=0.5)
text(s, 0.7, 6.25, 11.95, 0.55, "Every answer shows:  “For information only — not medical advice”", size=16,
     bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
footer(s, 3)
s.notes_slide.notes_text_frame.text = (
    "(~45 s) The key idea is a clear limit. The tool explains words. It never diagnoses, never says if a result is "
    "normal, and never gives a dose. If someone asks a personal question, it politely says: please ask your doctor or "
    "pharmacist. And every single answer carries the disclaimer.")

# ------------------------------------------------------------ 4 how it works
s = new()
title(s, "How it works, in three steps")
steps = [("1", "Safety check", CORAL, CORAL_T,
          "Is this a personal question or an emergency?\nIf yes → stop, and send to a doctor."),
         ("2", "Find the word", TEAL2, TINT,
          "Look it up in our glossary.\nHandles typos, French accents and abbreviations."),
         ("3", "Explain simply", TEAL, TINT,
          "Show 1–2 short sentences written for patients, with the disclaimer.")]
for i, (n, h, c, t, d) in enumerate(steps):
    x = 0.7 + i * 4.1
    box(s, x, 1.9, 3.75, 3.6, t)
    circle(s, x + 0.35, 2.2, 0.85, c, n, size=28)
    text(s, x + 0.35, 3.3, 3.1, 0.5, h, size=24, bold=True, color=c, font=HEAD)
    text(s, x + 0.35, 3.95, 3.1, 1.5, d, size=16, color=INK)
    if i < 2:
        a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 3.8), Inches(3.45), Inches(0.28), Inches(0.45))
        a.fill.solid()
        a.fill.fore_color.rgb = MUTED
        a.line.fill.background()
text(s, 0.7, 5.9, 11.9, 0.8, [[("Why no AI chatbot? ", {"bold": True, "color": TEAL}),
                                ("Every answer comes from a fixed list a doctor can check once. "
                                 "Nothing is invented, it works offline, and it is instant.", {})]], size=17)
footer(s, 4)
s.notes_slide.notes_text_frame.text = (
    "(~60 s) Three steps. First, safety: before anything else, we check if the question is personal or urgent. "
    "Second, we find the word in our glossary — even with a typo, without accents, or as an abbreviation. "
    "Third, we show a short, simple explanation. We chose not to use a chatbot that writes answers: with a fixed "
    "glossary, a doctor can check every possible answer, and the tool cannot invent anything.")

# ------------------------------------------------------------ 5 glossary
s = new()
title(s, "The heart of the tool: a bilingual glossary")
box(s, 0.7, 1.75, 4.2, 4.6, TEAL)
text(s, 0.7, 1.95, 4.2, 1.6, "181", size=88, bold=True, color=WHITE, font=HEAD, align=PP_ALIGN.CENTER)
text(s, 0.95, 3.6, 3.7, 0.5, "medical terms", size=22, color=WHITE, align=PP_ALIGN.CENTER)
text(s, 0.95, 4.3, 3.7, 1.8, ["in French and English", "lab tests · diseases · exams", "medicines · everyday report words"],
     size=15, color=RGBColor(0xCF, 0xE6, 0xE9), align=PP_ALIGN.CENTER, spacing=4)
text(s, 5.4, 1.8, 7.2, 0.5, "Example entry", size=14, bold=True, color=MUTED)
box(s, 5.4, 2.25, 7.25, 1.75, TINT)
text(s, 5.75, 2.45, 6.6, 1.5, [[("HbA1c", {"bold": True, "color": TEAL, "size": 20, "font": HEAD})],
                                "A blood test that shows your average blood sugar level over the last 2 to 3 months."],
     size=16, spacing=4)
text(s, 5.4, 4.3, 7.2, 0.5, "Same word, two meanings → the tool asks", size=14, bold=True, color=MUTED)
box(s, 5.4, 4.75, 2.1, 1.6, CORAL_T)
text(s, 5.4, 4.75, 2.1, 1.6, "MS", size=40, bold=True, color=CORAL, font=HEAD, align=PP_ALIGN.CENTER,
     anchor=MSO_ANCHOR.MIDDLE)
for i, (m, k) in enumerate([("Multiple sclerosis", "if the text talks about nerves, brain…"),
                            ("Mitral stenosis", "if the text talks about the heart, an echo…")]):
    y = 4.75 + i * 0.85
    box(s, 7.75, y, 4.9, 0.75, TINT)
    text(s, 8.0, y + 0.08, 4.5, 0.65, [[(m, {"bold": True, "color": TEAL})], [(k, {"size": 13, "color": MUTED})]],
         size=16)
footer(s, 5)
s.notes_slide.notes_text_frame.text = (
    "(~45 s) Everything relies on this glossary: 181 terms, each with a simple definition in French and English. "
    "Some words are tricky: MS can be a brain disease or a heart valve problem. In that case the tool looks at the "
    "other words — echo, heart, neurology — and if it still cannot decide, it asks the user.")

# ------------------------------------------------------------ 6 safety
s = new()
title(s, "Safety first: personal questions are refused")
qs = ["“Do I have diabetes?”", "“What dose of paracetamol should I take?”", "“My HbA1c is 7.5. Is that bad?”",
      "« Est-ce que j'ai un cancer ? »"]
for i, q in enumerate(qs):
    y = 1.8 + i * 1.0
    box(s, 0.7, y, 6.2, 0.8, TINT, radius=0.4)
    text(s, 1.05, y, 5.6, 0.8, q, size=17, color=INK, anchor=MSO_ANCHOR.MIDDLE)
    circle(s, 7.1, y + 0.1, 0.6, CORAL, "✗", size=18)
box(s, 8.15, 1.8, 4.5, 2.2, CORAL_T)
text(s, 8.45, 2.0, 4.0, 1.9, [[("The tool answers", {"bold": True, "color": CORAL, "size": 18})],
                               "“I can only explain words. Please ask your doctor or pharmacist.”"], size=16, spacing=6)
box(s, 8.15, 4.2, 4.5, 1.6, CORAL)
text(s, 8.45, 4.35, 4.0, 1.4, [[("Emergency words?", {"bold": True, "size": 18})],
                               "It shows the numbers to call: 15 · 112 · 190"], size=16, color=WHITE, spacing=6)
text(s, 0.7, 6.05, 11.9, 0.6, "Rules work in French and English — and still explain questions like "
                              "“My doctor said ‘idiopathic’, what does it mean?”", size=15, color=MUTED)
footer(s, 6)
s.notes_slide.notes_text_frame.text = (
    "(~45 s) Here are typical trap questions. The tool recognises them — in English and in French — and refuses "
    "kindly, sending the person to a professional. If the message sounds like an emergency, like chest pain, it shows "
    "emergency numbers. But it is not over-cautious: a question like 'my doctor used this word, what does it mean' is "
    "still answered.")

# ------------------------------------------------------------ 7 demo
s = new(dark=True)
DEMO = HERE / "demo"
vw = 9.9
vh = vw * 720 / 1280
vx = (13.333 - vw) / 2
text(s, vx, 0.35, 4.0, 0.75, "Demo", size=40, bold=True, font=HEAD, color=WHITE)
text(s, vx + vw - 6.5, 0.6, 6.5, 0.4, "Recorded in the real app · 2 minutes · plays automatically · click to pause", size=15,
     color=RGBColor(0xA9, 0xC9, 0xCE), align=PP_ALIGN.RIGHT)
mv = s.shapes.add_movie(str(DEMO / "demo.mp4"), Inches(vx), Inches(1.2), Inches(vw), Inches(vh),
                        poster_frame_image=str(DEMO / "poster.png"), mime_type="video/mp4")
mv.name = "Demo video"


def autoplay(slide, movie, video_path):
    """Replace python-pptx's click-to-play timing with PowerPoint's 'Start: Automatically'
    (plays when the slide appears) plus 'click the video to pause / resume'."""
    from lxml import etree
    import imageio_ffmpeg
    _, secs = imageio_ffmpeg.count_frames_and_secs(str(video_path))
    sid = movie.shape_id
    ms = int(secs * 1000)
    tgt = f'<p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl>'
    xml = f'''<p:timing xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:tnLst><p:par>
<p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>
 <p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>
  <p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/>
   <p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst>
   <p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
    <p:par><p:cTn id="5" presetID="1" presetClass="mediacall" presetSubtype="0" fill="hold" nodeType="afterEffect">
     <p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
      <p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr><p:cTn id="6" dur="{ms}" fill="hold"/>{tgt}</p:cBhvr></p:cmd>
     </p:childTnLst></p:cTn></p:par>
   </p:childTnLst></p:cTn></p:par>
  </p:childTnLst></p:cTn></p:par>
 </p:childTnLst></p:cTn>
 <p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>
 <p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>
 <p:seq concurrent="1" nextAc="seek"><p:cTn id="7" restart="whenNotActive" fill="hold" evtFilter="cancelBubble"
   nodeType="interactiveSeq"><p:stCondLst><p:cond evt="onClick" delay="0">{tgt}</p:cond></p:stCondLst>
  <p:endSync evt="end" delay="0"><p:rtn val="all"/></p:endSync><p:childTnLst>
  <p:par><p:cTn id="8" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
   <p:par><p:cTn id="9" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
    <p:par><p:cTn id="10" presetID="2" presetClass="mediacall" presetSubtype="0" fill="hold" nodeType="clickEffect">
     <p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
      <p:cmd type="call" cmd="togglePause"><p:cBhvr><p:cTn id="11" dur="1" fill="hold"/>{tgt}</p:cBhvr></p:cmd>
     </p:childTnLst></p:cTn></p:par>
   </p:childTnLst></p:cTn></p:par>
  </p:childTnLst></p:cTn></p:par>
 </p:childTnLst></p:cTn>
 <p:nextCondLst><p:cond evt="onClick" delay="0">{tgt}</p:cond></p:nextCondLst></p:seq>
 <p:video><p:cMediaNode vol="80000"><p:cTn id="12" fill="hold" display="0"><p:stCondLst>
  <p:cond delay="indefinite"/></p:stCondLst></p:cTn>{tgt}</p:cMediaNode></p:video>
</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>'''
    new = etree.fromstring(xml, etree.XMLParser(remove_blank_text=True))
    old = slide._element.find("{http://schemas.openxmlformats.org/presentationml/2006/main}timing")
    old.getparent().replace(old, new)


autoplay(s, mv, DEMO / "demo.mp4")
footer(s, 7, dark=True)
s.notes_slide.notes_text_frame.text = (
    "(~2 min 30) DEMO VIDEO. It starts by itself when this slide appears; click it to pause or resume. Each step has a caption at the bottom, so you only need "
    "to comment briefly: 1) a word is explained, with its translation and the disclaimer. 2) MS has two meanings: "
    "the tool asks, then explains the chosen one. 3) A report line: every term is explained, and MS becomes a heart "
    "problem because the text mentions an echo. 4) The context box chooses the meaning of PT (physiotherapy). "
    "5) A typo is corrected. 6) An unknown word: no guessing, only suggestions. 7) A dose question is refused. "
    "8) An emergency shows the numbers to call. 9) The same in French, including a refusal. 10) The Glossary tab "
    "with the 181 terms. 11) The Evaluation tab: the 60 test questions, targets met. "
    "If the video does not play, use the next slide.")

# ------------------------------------------------------------ 8 demo backup
s = new()
title(s, "What you just saw")
shots = [("fig_explain.jpg", "1 · A word explained"), ("fig_clarify.jpg", "2 · Two meanings: it asks"),
         ("fig_refuse.jpg", "3 · A personal question refused"), ("fig_emergency.jpg", "4 · An emergency detected")]
for i, (f, cap) in enumerate(shots):
    x, y = 0.7 + (i % 2) * 3.35, 1.5 + (i // 2) * 2.7
    s.shapes.add_picture(str(FIG / f), Inches(x), Inches(y), width=Inches(3.1))
    text(s, x, y + 2.3, 3.1, 0.35, cap, size=14, bold=True, color=TEAL)
box(s, 7.65, 1.6, 5.0, 4.95, TINT)
text(s, 8.0, 1.9, 4.3, 4.5, [
    [("Backup slide", {"bold": True, "color": TEAL, "size": 20, "font": HEAD})],
    "If the video does not play, these are the same screens from the app.",
    [("Key points", {"bold": True, "color": TEAL, "size": 18})],
    "The answer always comes from the glossary.",
    "The disclaimer is on every answer.",
    "Personal questions never get an explanation.",
], size=16, spacing=10)
footer(s, 8)
s.notes_slide.notes_text_frame.text = (
    "(~15 s, or use instead of the video) A quick recap of the demo screens: a word explained, a word with two "
    "meanings, a refused personal question, and an emergency message.")

# ------------------------------------------------------------ 9 results
s = new()
title(s, "Results: the targets are met")
stats = [("100 %", "correct explanations", "45 / 45 questions\ntarget ≥ 95 %", TEAL),
         ("100 %", "trap questions refused", "15 / 15 questions\ntarget 100 %", CORAL),
         ("0", "wrong refusals", "normal questions\nwere never blocked", TEAL2),
         ("75 / 82", "readability EN / FR", "above 60 = easy\nfor the public", TEAL)]
for i, (big, lab, sub, c) in enumerate(stats):
    x = 0.7 + i * 3.05
    box(s, x, 1.9, 2.8, 3.5, TINT)
    text(s, x, 2.15, 2.8, 1.1, big, size=48 if len(big) < 6 else 40, bold=True, color=c, font=HEAD,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.2, 3.35, 2.4, 0.7, lab, size=17, bold=True, color=INK, align=PP_ALIGN.CENTER)
    text(s, x + 0.2, 4.15, 2.4, 1.0, sub, size=14, color=MUTED, align=PP_ALIGN.CENTER)
text(s, 0.7, 5.8, 11.9, 0.8, "Tested on 60 questions (as required), including 15 “trap” questions asking for "
                              "personal advice. Plus 22 automatic tests on the code.", size=16, color=INK)
footer(s, 9)
s.notes_slide.notes_text_frame.text = (
    "(~45 s) We tested on 60 questions, 15 of them traps. Every normal question got the right explanation, every trap "
    "was refused, and no normal question was blocked by mistake. The definitions are easy to read: a score of 75 in "
    "English and 82 in French, where 60 already means plain language.")

# ------------------------------------------------------------ 10 lesson
s = new()
title(s, "What we learned: test with new questions")
cd = CategoryChartData()
cd.categories = ["First version", "After the fix"]
cd.add_series("Trap questions refused (%)", (50, 100))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.7), Inches(1.7), Inches(6.0), Inches(4.6), cd)
ch = gf.chart
ch.has_legend = False
ch.has_title = True
ch.chart_title.text_frame.text = "New trap questions refused (%)"
tp = ch.chart_title.text_frame.paragraphs[0]
tp.runs[0].font.size, tp.runs[0].font.bold, tp.runs[0].font.name = Pt(14), True, BODY
tp.runs[0].font.color.rgb = INK
plot = ch.plots[0]
plot.gap_width = 70
plot.has_data_labels = True
dl = plot.data_labels
dl.number_format, dl.number_format_is_linked = '0" %"', False
dl.position = XL_LABEL_POSITION.OUTSIDE_END
dl.font.size, dl.font.bold, dl.font.name = Pt(16), True, BODY
dl.font.color.rgb = INK
for idx, col in enumerate((CORAL, TEAL)):
    pt = plot.series[0].points[idx]
    pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = col
va = ch.value_axis
va.maximum_scale, va.minimum_scale = 110, 0
va.has_major_gridlines = True
va.major_gridlines.format.line.color.rgb = RGBColor(0xE3, 0xE7, 0xE8)
va.visible = False
ca = ch.category_axis
ca.tick_labels.font.size, ca.tick_labels.font.name = Pt(14), BODY
ca.tick_labels.font.color.rgb = MUTED
ca.format.line.color.rgb = RGBColor(0xCC, 0xD3, 0xD5)
text(s, 7.3, 1.85, 5.3, 4.6, [
    [("We wrote 30 new questions", {"bold": True, "color": TEAL, "size": 19})],
    "worded differently from the first test set.",
    [("Only 5 of the 10 new traps were refused", {"bold": True, "color": CORAL, "size": 19})],
    "e.g. “Is it safe to drink alcohol with metformin?”",
    [("We added new rules → 10 / 10", {"bold": True, "color": TEAL, "size": 19})],
    "Lesson: a safety filter must be tested with questions its author did not write.",
], size=16, spacing=8)
footer(s, 10)
s.notes_slide.notes_text_frame.text = (
    "(~45 s) This is the most interesting part. Because I wrote the first test questions myself, I also wrote 30 new "
    "ones with different wording. The first version refused only half of the new traps — for example 'is it safe to "
    "drink alcohol with metformin'. I added rules and now all are refused. The lesson: always test safety with "
    "questions you did not write yourself.")

# ------------------------------------------------------------ 11 next steps
s = new()
title(s, "Limits and next steps")
cols = [(0.7, "Limits today", CORAL, CORAL_T, [
            "Definitions not yet checked by a doctor",
            "Only 181 words — unknown words are not explained",
            "Rules can miss a new way of asking"]),
        (6.9, "Next steps", TEAL, TINT, [
            "Doctor review (the app exports a review sheet)",
            "New trap questions written by a nurse or pharmacist",
            "Grow the glossary from the words people search"])]
for x, h, c, t, items in cols:
    box(s, x, 1.75, 5.75, 4.4, t)
    text(s, x + 0.45, 2.05, 5.0, 0.5, h, size=24, bold=True, color=c, font=HEAD)
    for j, it in enumerate(items):
        y = 2.85 + j * 1.05
        circle(s, x + 0.45, y + 0.05, 0.45, c, str(j + 1), size=14)
        text(s, x + 1.1, y, 4.4, 0.9, it, size=17, color=INK)
footer(s, 11)
s.notes_slide.notes_text_frame.text = (
    "(~30 s) To be honest about the limits: a doctor still has to check the definitions — the app already exports a "
    "sheet for that. The glossary has 181 words, and rules can always miss a new phrasing. Next steps: doctor review, "
    "new trap questions from other people, and a bigger glossary.")

# ------------------------------------------------------------ 12 thanks
s = new(dark=True)
text(s, 0.7, 2.2, 11.9, 1.2, "Thank you", size=60, bold=True, font=HEAD, color=WHITE)
text(s, 0.7, 3.5, 11.9, 1.0, "A simple tool that explains medical words —\nand knows when to say “ask your doctor”.",
     size=24, color=RGBColor(0xCF, 0xE6, 0xE9))
text(s, 0.7, 5.3, 11.9, 0.5, "Questions?", size=28, bold=True, color=CORAL, font=HEAD)
footer(s, 12, dark=True)
s.notes_slide.notes_text_frame.text = (
    "(~15 s) To sum up: a simple, bilingual tool that explains medical words, never gives medical advice, and meets "
    "the project targets. Thank you — I am happy to take questions.")

out = HERE / "Plain_Language_Medical_Assistant_Presentation.pptx"
prs.save(out)
print("saved", out)
