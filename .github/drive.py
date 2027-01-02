import subprocess as sp, re, time, glob, traceback
def sh(c): return sp.run(["adb","shell",c],capture_output=True,text=True).stdout
def dump():
    for _ in range(4):
        sh("uiautomator dump /sdcard/u.xml"); u=sh("cat /sdcard/u.xml").replace("&amp;","&")
        m=re.search(r'text="Close app"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',u)
        if not m: return u
        a=list(map(int,m.groups())); sh(f"input tap {(a[0]+a[2])//2} {(a[1]+a[3])//2}"); time.sleep(3)
    return u
def start(c,w=22):
    """opens the app, closes any emulator pop-up, and opens it again so the first picture is clean"""
    sh("settings put global hide_error_dialogs 1"); sh("logcat -c"); sh(f"am start -n {c}"); time.sleep(w); dump(); sh(f"am start -n {c}"); time.sleep(4)
def find(t,n=6):
    for _ in range(n):
        for x in re.findall(r"<node[^>]*>",dump()):
            m=re.search(r' text="([^"]*)"',x).group(1); d=re.search(r'content-desc="([^"]*)"',x).group(1)
            if t in m or t==d:
                a=list(map(int,re.search(r'bounds="\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]"',x).groups())); return (a[0]+a[2])//2,(a[1]+a[3])//2
        time.sleep(1)
    print("NOT FOUND",t); LOST.append(t); return None
LOST=[]
def tap(t,wait=2,n=6):
    p=find(t,n)
    if p: sh(f"input tap {p[0]} {p[1]}")
    time.sleep(wait); return p
def shot(n): open(f"out/{n}.png","wb").write(sp.run(["adb","exec-out","screencap","-p"],capture_output=True).stdout)
def back(w=2): sh("input keyevent 4"); time.sleep(w)
def swipe(): sh("input swipe 540 1800 540 600 400"); time.sleep(1.5)
def end(P):
    open("out/log.txt","w").write("LOST %s\n"%LOST+sh("logcat -d -b crash")+"\npid "+sh(f"pidof {P}"))

P="app.tint.filters"
try:
    print(sp.run(["adb","install","-r"]+glob.glob("app/build/outputs/apk/release/*.apk"),capture_output=True,text=True))
    sh(f"pm grant {P} android.permission.READ_MEDIA_IMAGES")
    start(P+"/app.tint.MainActivity")
    sp.run("python3 -c \"from PIL import Image,ImageDraw;i=Image.new('RGB',(900,1200),(90,50,35));d=ImageDraw.Draw(i);[d.text((120,200+k*110),'Sample writing line %d'%k,fill=(250,235,200),font_size=54) for k in range(7)];i.save('t.jpg')\" || (pip install -q pillow; true)",shell=True)
    sp.run(["adb","push","t.jpg","/sdcard/Pictures/t.jpg"]); sh("am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d file:///sdcard/Pictures/t.jpg"); time.sleep(4)
    mid=re.search(r"_id=(\d+)",sh("content query --uri content://media/external/images/media --projection _id")); mid=mid.group(1) if mid else "0"
    share=lambda act: sh(f"am start -n {P}/{act} -a android.intent.action.SEND -t image/jpeg --grant-read-uri-permission --eu android.intent.extra.STREAM content://media/external/images/media/{mid}")

    shot("01-home"); swipe(); shot("02-home2"); share("app.tint.MainActivity"); time.sleep(9); shot("03-edit"); print(dump()[:3000])
except Exception: traceback.print_exc(); shot("99-stuck")
end(P)
