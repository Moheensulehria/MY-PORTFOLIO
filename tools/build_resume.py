"""Blur the photo background and build the résumé PDF.
Usage: python tools/build_resume.py [path/to/photo.jpg]
Optional better cut-out: pip install rembg  (otherwise a soft centre-focus blur is used)."""
import sys, os
from PIL import Image, ImageFilter, ImageDraw, ImageChops, ImageStat
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import Color

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
photo_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "assets/images/moheen.jpg")
OUT = os.path.join(ROOT, "assets/Moheen_Sulehria_Resume.pdf")
PROC = os.path.join(ROOT, "assets/images/moheen_blur.jpg")

def is_placeholder(img):
    # the shipped placeholder is a near-black tile with gold text
    return ImageStat.Stat(img.convert("L").resize((64, 80))).stddev[0] < 45

def blur_background(img):
    img = img.convert("RGB"); w, h = img.size
    try:
        from rembg import remove, new_session
        mask = remove(img, only_mask=True, session=new_session("u2net_human_seg")).convert("L").filter(ImageFilter.GaussianBlur(1.5))
    except Exception:
        mask = Image.new("L", (w, h), 0)  # soft oval around the subject
        ImageDraw.Draw(mask).ellipse((w*.12, h*.06, w*.88, h*1.02), fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(w*.06))
    bg = img.filter(ImageFilter.GaussianBlur(max(w, h)/40))
    return Image.composite(img, bg, mask), mask

img = Image.open(photo_path); has_photo = len(sys.argv) > 1 or not is_placeholder(img)
if has_photo:
    full, mask = blur_background(img)
    x0, y0, x1, y1 = mask.point(lambda v: 255 if v > 128 else 0).getbbox()
    cx, s = (x0+x1)//2, int((x1-x0)*1.05)
    top = max(0, y0-int(s*.08)); left = max(0, min(img.width-s, cx-s//2))
    full.crop((left, top, left+s, top+s)).resize((700, 700), Image.LANCZOS).save(PROC, quality=93)
    w4 = int((y1-top)*.8); l4 = max(0, min(img.width-w4, cx-w4//2))
    full.crop((l4, top, l4+w4, y1)).resize((800, 1000), Image.LANCZOS).save(os.path.join(ROOT, "assets/images/moheen.jpg"), quality=93)

W, H = A4; c = canvas.Canvas(OUT, pagesize=A4)
c.setTitle("Moheen Sulehria - Resume"); c.setAuthor("Moheen Sulehria")
gold, gold2 = Color(.84, .70, .36), Color(.96, .85, .53)
ink, soft = Color(.10, .09, .08), Color(.38, .35, .30)

# soft aurora background
c.setFillColor(Color(.96, .93, .87)); c.rect(0, 0, W, H, fill=1, stroke=0)
for x, y, r, col, a in [(60, H-40, 260, gold2, .55), (W-30, H-120, 230, Color(.55, .60, 1), .30),
                        (W-80, 60, 260, Color(1, .62, .74), .28), (40, 140, 210, Color(.35, .85, .80), .25)]:
    for i in range(24, 0, -1):
        c.setFillColor(Color(col.red, col.green, col.blue, alpha=a/24)); c.circle(x, y, r*i/24, fill=1, stroke=0)

def glass(x, y, w, h, r=18):
    c.setFillColor(Color(1, 1, 1, alpha=.55)); c.setStrokeColor(Color(1, 1, 1, alpha=.95)); c.setLineWidth(1.2)
    c.roundRect(x, y, w, h, r, fill=1, stroke=1)
    c.setStrokeColor(Color(.84, .70, .36, alpha=.25)); c.setLineWidth(.5); c.roundRect(x+2, y+2, w-4, h-4, r-2, fill=0, stroke=1)

# header card with photo
glass(30, H-210, W-60, 180, 26)
px, py, d = 58, H-192, 144
if has_photo:
    c.saveState(); p = c.beginPath(); p.circle(px+d/2, py+d/2, d/2); c.clipPath(p, stroke=0, fill=0)
    c.drawImage(ImageReader(PROC), px, py, d, d); c.restoreState()
else:
    c.setFillColor(Color(.10, .09, .08)); c.circle(px+d/2, py+d/2, d/2, fill=1, stroke=0)
    c.setFillColor(gold2); c.setFont("Helvetica-Bold", 46); c.drawCentredString(px+d/2, py+d/2-16, "MS")
c.setStrokeColor(gold); c.setLineWidth(2.5); c.circle(px+d/2, py+d/2, d/2, fill=0, stroke=1)
tx = px + d + 28
c.setFillColor(ink); c.setFont("Helvetica-Bold", 30); c.drawString(tx, H-95, "MOHEEN SULEHRIA")
c.setFillColor(gold); c.setFont("Helvetica-Bold", 12); c.drawString(tx, H-116, "SOFTWARE ENGINEER")
c.setFillColor(soft); c.setFont("Helvetica", 9.5)
for i, t in enumerate(["moheensulehria@gmail.com", "github.com/Moheensulehria", "linkedin.com/in/moheen-sulehria-480338405"]):
    c.drawString(tx, H-142-i*15, t)

def section(title, y, h, lines, size=10.5):
    glass(30, y-h, W-60, h, 20)
    c.setFillColor(gold); c.setFont("Helvetica-Bold", 10); c.drawString(54, y-26, title)
    c.setFillColor(ink); yy = y-48
    for ln, bold in lines:
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size); c.drawString(54, yy, ln); yy -= 15

y = H-230
section("PROFILE", y, 92, [("Computer Engineering Technology student with an interest in software engineering,", 0),
    ("web development, programming, and building practical digital tools. Focused on learning,", 0),
    ("problem-solving, and delivering work with care and excellence.", 0)]); y -= 108
section("EDUCATION", y, 62, [("BS Computer Engineering Technology", 1)]); y -= 78
section("TECHNICAL SKILLS", y, 92, [("Web: HTML, CSS, JavaScript, React", 0), ("Programming: Python, C#, C++", 0),
    ("Interests: Software engineering, UI implementation, AI-assisted workflows, project automation", 0)]); y -= 108
section("PROJECTS", y, 150, [("Software Development Life Cycle (SDLC) - AI-assisted workflow concept", 1),
    ("A concept to coordinate work across a software project lifecycle from one place, aiming to", 0),
    ("reduce repetitive tasks. Presented as in-progress; no shipped features or results are claimed.", 0),
    ("Personal Portfolio", 1), ("Responsive liquid-glass portfolio with theme switching, project filtering and a", 0),
    ("GitHub-backed content update workflow.", 0)])
c.setFillColor(soft); c.setFont("Helvetica-Oblique", 8)
c.drawCentredString(W/2, 36, "Uses only details supplied for the portfolio. Add verified dates, institution, certifications and experience before formal applications.")
c.save(); print("PDF written; real photo used:", has_photo)
