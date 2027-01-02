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
    sh("mkdir -p /sdcard/Pictures; screencap -p /sdcard/Pictures/t.png"); sh("content call --uri content://media --method scan_volume --arg external_primary"); time.sleep(5)
    mid=re.search(r"_id=(\d+)",sh("content query --uri content://media/external/images/media --projection _id")); mid=mid.group(1) if mid else "0"
    share=lambda act: sh(f"am start -n {P}/{act} -a android.intent.action.SEND -t image/png --grant-read-uri-permission --eu android.intent.extra.STREAM content://media/external/images/media/{mid}")

    shot("01-home"); swipe(); shot("02-home2"); sh("input swipe 540 700 540 1900 300"); tap("Canvas",3); shot("03-canvas"); back(2); sp.run(["adb","root"]); time.sleep(6)
    D=f"/data/data/{P}/files"; own=sh(f"stat -c %u:%g /data/data/{P}").strip(); sh(f"mkdir -p {D}; cp /sdcard/Pictures/t.png {D}/t.png; chown {own} {D} {D}/t.png; restorecon -R {D}")
    sh(f"am start -n {P}/app.tint.MainActivity -a android.intent.action.SEND -t image/png --eu android.intent.extra.STREAM file://{D}/t.png"); time.sleep(12); shot("04-edit"); back(5); shot("05-back"); sh(f"am start -n {P}/app.tint.MainActivity"); time.sleep(3); shot("06-again"); time.sleep(5); shot("07-again8"); time.sleep(8); shot("08-again16"); print(sh("dumpsys activity activities | grep -i resumed")); sh(f"am force-stop {P}"); sh(f"am start -n {P}/app.tint.MainActivity"); time.sleep(3); shot("09-cold3"); time.sleep(4); shot("10-cold7")
except Exception: traceback.print_exc(); shot("99-stuck")
end(P)
