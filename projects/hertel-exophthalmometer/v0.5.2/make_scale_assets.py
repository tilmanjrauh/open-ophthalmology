"""Generate nominal, uncalibrated bench scales for V05.1 photo-corrected CAD.

All geometry is in mm. These are construction aids, not certified measuring
scales. Verify the physical print and the assembled optical geometry.
"""
from pathlib import Path
from math import sqrt
import html
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT
OUT.mkdir(exist_ok=True)
MIRROR_CY = 17.1
MIRROR_LENGTH = 50
VERSION = 'V05.1'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
pdfmetrics.registerFont(TTFont('DejaVu', FONT))
pdfmetrics.registerFont(TTFont('DejaVu-Bold', FONT.replace('.ttf', '-Bold.ttf')))

def svg_scale(kind, reverse=False):
    width, height = (50, 6) if kind == 'mirror' else (42, 8)
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}mm" height="{height}mm" viewBox="0 0 {width} {height}">',
             '<title>Nominal bench scale V05.1; print at 100 percent; verify dimensions</title>']
    # No background: the forward scale must be printed on transparent film.
    lines.append(f'<rect x="0.05" y="0.05" width="{width-.1}" height="{height-.1}" fill="none" stroke="#909090" stroke-width="0.1"/>')
    for e in range(31):
        x = MIRROR_LENGTH/2 + (e-MIRROR_CY)*sqrt(2) if kind == 'mirror' else 6+e
        if reverse:
            x = width-x
        length = 2.7 if e%5==0 else 1.6
        ink = '#b3261e' if e == 18 else '#111111'
        lines.append(f'<line x1="{x:.7f}" y1="0.45" x2="{x:.7f}" y2="{length:.2f}" stroke="{ink}" stroke-width="0.10"/>')
        if e%5==0:
            lines.append(f'<text x="{x:.7f}" y="4.8" font-family="DejaVu Sans,sans-serif" font-size="1.8" text-anchor="middle" fill="#111">{e}</text>')
    lines.append('</svg>')
    return '\n'.join(lines)

def draw_scale(c, x, y, kind, reverse=False):
    # x,y is the bottom left corner. The PDF has true physical dimensions.
    width,height = (50,6) if kind=='mirror' else (42,8)
    c.setStrokeColor(colors.HexColor('#909090')); c.setLineWidth(.1*mm)
    c.rect(x*mm,y*mm,width*mm,height*mm,stroke=1,fill=0)
    for e in range(31):
        sx = MIRROR_LENGTH/2+(e-MIRROR_CY)*sqrt(2) if kind=='mirror' else 6+e
        if reverse: sx=width-sx
        length = 2.7 if e%5==0 else 1.6
        c.setStrokeColor(colors.HexColor('#b3261e' if e==18 else '#111111'))
        c.line((x+sx)*mm,(y+height-.45)*mm,(x+sx)*mm,(y+height-length)*mm)
        if e%5==0:
            c.setFillColor(colors.HexColor('#111111')); c.setFont('DejaVu',1.8*mm)
            c.drawCentredString((x+sx)*mm,(y+height-4.8)*mm,str(e))

def line(c,text,x,y,size=9,bold=False,color='#27313b'):
    c.setFillColor(colors.HexColor(color)); c.setFont('DejaVu-Bold' if bold else 'DejaVu',size)
    c.drawString(x*mm,y*mm,text)

def main():
    for kind in ['mirror','front']:
        for reverse in [False, True]:
            name=f'{kind}_scale_{"descending" if reverse else "ascending"}.svg'
            (OUT/name).write_text(svg_scale(kind,reverse),encoding='utf-8')
    c=canvas.Canvas(str(OUT/'Skalenblatt_V05_1.pdf'),pagesize=(210*mm,297*mm))
    c.setTitle('Hertel-Prinzip V05.1 - nominales Skalenblatt für den Prüfstand')
    line(c,'Hertel-Prinzip | Skalenblatt V05.1',18,279,17,True)
    line(c,'EIGENENTWURF - PRÜFSTAND - NICHT KALIBRIERT',18,269,9,True,'#a42d26')
    line(c,'Ausdruck: tatsächliche Größe / 100 %. Jede automatische Seitenanpassung ausschalten.',18,256,8.5)
    line(c,'Kontrollstrecken mit unabhängigem Messmittel prüfen. Die Datei allein belegt keine Genauigkeit.',18,250,8.5)
    line(c,'1  Spiegelstreifen',18,235,11,True)
    line(c,'50 x 6 mm. Teilung entlang des 45°-Spiegels: 1,414214 mm pro 1 mm sagittaler Strecke.',18,228,8.5)
    draw_scale(c,22,210,'mirror'); draw_scale(c,110,210,'mirror',True)
    line(c,'aufsteigend',22,204,8); line(c,'absteigend',110,204,8)
    line(c,'0 liegt 0,816948 mm vom nahen Spiegelende; 30 zeigt nach vorn (+y).',18,193,8.5)
    line(c,'50-mm-Streifen exakt zur Spiegelkante ausrichten. Alte Spiegelstreifen ersetzen.',18,187,8.5)
    line(c,'2  Vordere Vergleichsskala',18,171,11,True)
    line(c,'42 x 8 mm. Aktiver Bereich 30 mm, je 6 mm Rand. Unbedingt transparente Folie verwenden.',18,164,8.5)
    draw_scale(c,22,144,'front'); draw_scale(c,110,144,'front',True)
    line(c,'aufsteigend',22,138,8); line(c,'absteigend',110,138,8)
    line(c,'Vorne beträgt die Teilung 1 mm. Die Nullmarke liegt lokal bei x = 5 mm, y = 60 mm.',18,127,8.5)
    line(c,'Jeweils dieselbe Markierung auf beiden Skalen nahe dem Zielwert zur Deckung bringen.',18,121,8.5)
    line(c,'Die rote 18-mm-Marke ist nur eine Orientierungshilfe. Sie genügt nicht als einzige Ausrichtung.',18,115,8.5)
    line(c,'3  Physische Druckkontrolle',18,99,11,True)
    c.setStrokeColor(colors.HexColor('#111111'));c.setLineWidth(.2*mm)
    c.line(22*mm,85*mm,122*mm,85*mm)
    for xx in [22,122]: c.line(xx*mm,82*mm,xx*mm,88*mm)
    line(c,'100 mm zwischen den Endlinien',22,77,8.5)
    c.rect(155*mm,78*mm,10*mm,10*mm,stroke=1,fill=0)
    line(c,'10 x 10 mm',148,72,8)
    line(c,'Erst die Montagegeometrie prüfen, dann Nullpunkt und mehrere Sollwerte am Phantom.',18,57,8.5)
    line(c,'Folie, Klebstoff, Druckskalierung und Spiegelspiel können den Nullpunkt verschieben.',18,51,8.5)
    line(c,'Vordere Folie unverändert. Spiegelmarken gegenüber V04 um 2,969848 mm versetzt.',18,45,8.5)
    line(c,'Konstruktionsannahme: reflektierende Fläche x - y = 5 mm; Spiegelzentrum (22,1; 17,1) mm.',18,30,7.5)
    line(c,'35 x 50 x 3 mm Spiegel; Skalen sind keine vom Hersteller gelieferte Zubehörteile.',18,25,7.5)
    line(c,'30.11.2026 | Digital geprüft; neuer Prototyp noch nicht physisch oder klinisch validiert.',18,16,7.5)
    c.save()
    print(str(OUT/'Skalenblatt_V05_1.pdf'))

if __name__=='__main__': main()
