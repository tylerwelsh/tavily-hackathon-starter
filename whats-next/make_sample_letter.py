"""Draws sample-letter.png: a made-up notice for the demo. Every name, number and date in it is invented."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1240, 1600
img = Image.new("RGB", (W, H), "#fbfaf6")
d = ImageDraw.Draw(img)


def font(size, bold=False):
    for name in (("arialbd.ttf", "DejaVuSans-Bold.ttf") if bold else ("arial.ttf", "DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def para(text, y, size=25, bold=False, x=110, width=1020, gap=10):
    f, line = font(size, bold), ""
    for word in text.split():
        if d.textlength(f"{line} {word}".strip(), font=f) > width:
            d.text((x, y), line, font=f, fill="#111")
            y += size + gap
            line = word
        else:
            line = f"{line} {word}".strip()
    d.text((x, y), line, font=f, fill="#111")
    return y + size + gap


y = para("New York State Department of Labor", 90, 34, True)
y = para("Unemployment Insurance Division · PO Box 15130 · Albany, NY 12212-5130", y, 21)
d.line((110, y + 8, W - 110, y + 8), fill="#111", width=2)
y = para("NOTICE OF DETERMINATION TO CLAIMANT", y + 40, 30, True)
y = para("Date mailed: December 3, 2026", y + 12)
y = para("Claimant: Alex Rivera", y)
y = para("Claimant ID: ending in 4417", y)
y = para("Last employer: Northside Fulfillment LLC", y)
y = para("DETERMINATION", y + 30, 25, True)
y = para(
    "You are disqualified from receiving unemployment insurance benefits effective November 23, 2026, "
    "because you voluntarily separated from employment without good cause. This disqualification remains "
    "in effect until you have subsequently worked in employment and earned remuneration at least equal to "
    "10 times your weekly benefit rate.",
    y,
)
y = para("REASON", y + 30, 25, True)
y = para(
    "Your employer reported that you resigned your position on November 20, 2026. The information "
    "available does not establish that you had good cause, as defined by the Unemployment Insurance Law, "
    "for leaving your employment.",
    y,
)
y = para("YOUR RIGHT TO A HEARING", y + 30, 25, True)
y = para(
    "If you disagree with this determination, you may request a hearing before an Administrative Law "
    "Judge. Your request must be made within thirty (30) days of the date mailed shown above. You may "
    "request a hearing online through your NY.gov account, or in writing to the address above. Continue "
    "to claim weekly benefits while your hearing is pending.",
    y,
)
y = para("Questions: Telephone Claims Center, 888-209-8124.", y + 30)
d.rectangle((110, H - 170, W - 110, H - 100), outline="#b3261e", width=3)
para("SAMPLE FOR A DEMO · NOT A REAL NOTICE · the person and employer are made up", H - 152, 22, True, x=140)
img.save(Path(__file__).parent / "sample-letter.png")
