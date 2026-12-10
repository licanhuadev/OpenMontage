from PIL import Image, ImageDraw, ImageFont
P='D:/videos/OpenMontage/projects/snow-white-storytime/'
F='C:/Windows/Fonts/seguibl.ttf'; FB='C:/Windows/Fonts/segoeuib.ttf'
INK=(74,59,82); PINK=(236,120,160); CREAM=(255,250,240)
def make(src,out,ty,size=112,tx=None,badge='right'):
    im=Image.open(P+'assets/images/'+src+'.png').convert('RGB').resize((1280,720),Image.LANCZOS)
    d=ImageDraw.Draw(im,'RGBA')
    f1=ImageFont.truetype(F,size); t1='SNOW WHITE'; w=d.textlength(t1,font=f1)
    x=(1280-w)/2 if tx is None else tx; pad=30; h=int(size*1.32)
    d.rounded_rectangle([x-pad,ty-6,x+w+pad,ty+h],radius=40,fill=CREAM+(240,),outline=PINK,width=8)
    d.text((x,ty+size*0.03),t1,font=f1,fill=INK)
    f2=ImageFont.truetype(FB,46); t2='YOUR TURN!'; bw=d.textlength(t2,font=f2)+56; by=610
    bx=1280-bw-30 if badge=='right' else 30
    d.rounded_rectangle([bx,by,bx+bw,by+78],radius=39,fill=PINK)
    d.text((bx+28,by+8),t2,font=f2,fill=(255,255,255))
    im.save(P+'review/thumb/'+out)
make('s38b','opt1_kiss.png',ty=22,size=96,tx=40)
make('s29','opt2_comb.png',ty=24)
make('s36','opt3_meadow.png',ty=24)
make('s33','opt4_apple.png',ty=24,size=100,tx=560)
