from pathlib import Path
import math
import qrcode
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import fitz
import cv2

OUT = Path(__file__).resolve().parent
URL = 'https://tomanon.tom-routhiau.workers.dev/'
for name, filename in [('Sans','Arial.ttf'),('Serif','Georgia.ttf'),('Italic','Georgia Italic.ttf')]:
    pdfmetrics.registerFont(TTFont(name, '/System/Library/Fonts/Supplemental/'+filename))
W,H = 105*mm,148*mm
GREEN='#153E35'; CREAM='#FAF7EF'; GOLD='#C8B383'; PALE='#AFC9BB'
qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=12,border=4)
qr.add_data(URL);qr.make(fit=True)
qr.make_image(fill_color='black',back_color=CREAM).save(OUT/'TOMANON-QR.png')

def draw(c, ox=0, oy=0):
    c.saveState();c.translate(ox,oy)
    c.setFillColor(HexColor(CREAM));c.rect(0,0,W,H,fill=1,stroke=0)
    c.setFillColor(HexColor(GREEN));c.rect(0,70*mm,W,78*mm,fill=1,stroke=0)
    # Fine nautical chart contours, entirely vector.
    c.setStrokeColor(HexColor('#295247'));c.setLineWidth(.45)
    for i in range(5):
        p=c.beginPath();p.moveTo(-5*mm,(75+i*3)*mm)
        p.curveTo(25*mm,(89+i*3)*mm,65*mm,(61+i*3)*mm,110*mm,(80+i*3)*mm)
        c.drawPath(p)
    def text(y, value, font, size, color):
        c.setFillColor(HexColor(color));c.setFont(font,size);c.drawCentredString(W/2,y*mm,value)
    # Bow-on boat emblem.
    c.saveState();c.translate(W/2,125*mm);c.scale(.55*mm,.55*mm)
    c.setStrokeColor(HexColor(GOLD));c.setLineWidth(.8)
    c.circle(0,0,18,stroke=1,fill=0)
    p=c.beginPath();p.moveTo(0,12);p.lineTo(0,8);p.moveTo(-6,8);p.lineTo(6,8);p.lineTo(9,-1);p.lineTo(0,2);p.lineTo(-9,-1);p.close()
    p.moveTo(-12,-3);p.lineTo(0,2);p.lineTo(12,-3);p.lineTo(7,-11);p.lineTo(-7,-11);p.close();p.moveTo(0,2);p.lineTo(0,-10)
    c.drawPath(p);c.restoreState()
    text(107,'TOMANON','Serif',29,CREAM)
    text(100,'C O M P A G N O N   D E   B O R D','Sans',7,PALE)
    text(86,'Joyeux Noël, Papa.','Italic',18,CREAM)
    text(78,'Pour nos prochaines sorties en mer.','Sans',9,PALE)
    text(61,'Le large nous attend.','Serif',16,GREEN)
    text(54,'Scanne ce code avec ton téléphone','Sans',8,GREEN)
    text(49,'pour découvrir ton application TOMANON.','Sans',8,GREEN)
    # Four-module quiet zone included. A vector QR stays sharp at print size.
    matrix=qr.get_matrix(); n=len(matrix); side=34*mm; x=(W-side)/2;y=10*mm; unit=side/n
    c.setFillColor(HexColor(CREAM));c.rect(x,y,side,side,fill=1,stroke=0)
    c.setFillColor(HexColor('#000000'))
    for row,line in enumerate(matrix):
        for col,on in enumerate(line):
            if on:c.rect(x+col*unit,y+(n-row-1)*unit,unit,unit,fill=1,stroke=0)
    c.restoreState()

def draw_message(c, ox=0, oy=0):
    from reportlab.platypus import Paragraph
    from reportlab.lib.styles import ParagraphStyle
    c.saveState();c.translate(ox,oy)
    c.setFillColor(HexColor(CREAM));c.rect(0,0,W,H,fill=1,stroke=0)
    c.setStrokeColor(HexColor(GOLD));c.setLineWidth(.6)
    c.line(13*mm,132*mm,30*mm,132*mm)
    c.setFillColor(HexColor(GREEN));c.setFont('Italic',23)
    c.drawString(13*mm,117*mm,'Papa,')
    paragraphs = [
        "Depuis toujours, tu sais trouver ton cap.",
        "Cette année, j'ai voulu t'offrir quelque chose que tu ne trouveras dans aucun magasin.",
        "J'ai passé du temps à imaginer et concevoir ce GPS marin, spécialement pour toi.",
        "Pour que chacune de tes sorties en mer soit accompagnée d'un petit morceau de moi."
    ]
    style=ParagraphStyle('message',fontName='Serif',fontSize=10.5,leading=15,textColor=HexColor(GREEN))
    y=106*mm
    for value in paragraphs:
        para=Paragraph(value,style);_,height=para.wrap(79*mm,H)
        para.drawOn(c,13*mm,y-height);y-=height+5*mm
    y-=3*mm
    assert y>15*mm, 'Message exceeds printable card area'
    c.setFont('Italic',17);c.drawString(13*mm,y,'Joyeux Noël')
    # Vector heart preserves the red heart without relying on emoji fonts.
    c.saveState();c.translate(13*mm+pdfmetrics.stringWidth('Joyeux Noël','Italic',17)+5*mm,y+1*mm);c.scale(4*mm,4*mm)
    c.setFillColor(HexColor('#B34F4D'));heart=c.beginPath();heart.moveTo(0,0)
    heart.curveTo(-1,.65,-.65,1.2,0,.72);heart.curveTo(.65,1.2,1,.65,0,0)
    c.drawPath(heart,fill=1,stroke=0);c.restoreState()
    c.restoreState()

pdf=OUT/'TOMANON-carte-Noel-A6.pdf'
c=canvas.Canvas(str(pdf),pagesize=(W,H));c.setTitle('TOMANON — Joyeux Noël, Papa')
for face in [draw,draw_message]: face(c);c.showPage()
c.save()
# Two centred A4 pages for duplex printing, long-edge binding.
a4w,a4h=210*mm,297*mm
c=canvas.Canvas(str(OUT/'TOMANON-carte-Noel-A4.pdf'),pagesize=(a4w,a4h));c.setTitle('TOMANON — Carte A6 recto-verso sur A4')
for face in [draw,draw_message]:
    x=(a4w-W)/2;y=(a4h-H)/2;face(c,x,y);c.setStrokeColor(HexColor('#888888'));c.setLineWidth(.3)
    for xx,dx in [(x,-1),(x+W,1)]:
        for yy,dy in [(y,-1),(y+H,1)]:
            c.line(xx+dx*2*mm,yy,xx+dx*6*mm,yy);c.line(xx,yy+dy*2*mm,xx,yy+dy*6*mm)
    c.setFillColor(HexColor(GREEN));c.setFont('Sans',8)
    c.drawCentredString(a4w/2,25*mm,'Recto-verso, bord long · Taille réelle / 100 % · Découper aux repères')
    c.showPage()
c.save()
doc=fitz.open(pdf)
for i,filename in enumerate(['TOMANON-carte-Noel.png','TOMANON-carte-Noel-verso.png']):
    doc[i].get_pixmap(dpi=300).save(str(OUT/filename))
for filename in ['TOMANON-QR.png','TOMANON-carte-Noel.png']:
    decoded,_,_=cv2.QRCodeDetector().detectAndDecode(cv2.imread(str(OUT/filename)))
    assert decoded==URL,(filename,decoded)
assert len(doc)==2
print('Cartes recto-verso créées, message et QR vérifiés.')
