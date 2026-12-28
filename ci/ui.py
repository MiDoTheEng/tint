import atexit
atexit.register(lambda: os.system('adb logcat -d -b crash | tail -60'))
import subprocess,re,time,os
os.makedirs('shots',exist_ok=True)
def sh(c): return subprocess.run('adb shell '+c,shell=True,capture_output=True,text=True).stdout
def nodes():
    sh('uiautomator dump /sdcard/u.xml'); x=sh('cat /sdcard/u.xml')
    out=[]
    for m in re.finditer(r'<node [^>]*?text="([^"]*)"[^>]*?class="([^"]*)"[^>]*?bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',x): out.append((m[1],m[2],*map(int,m.groups()[2:])))
    return out
def tap(t):
    for _ in range(3):
        for n in sorted(nodes(),key=lambda n:n[0]!=t):
            if t in n[0]:
                sh(f'input tap {(n[2]+n[4])//2} {(n[3]+n[5])//2}'); time.sleep(1.5); return True
        time.sleep(1)
    print('MISSING',t,[n[0] for n in nodes()]); return False
i=0
def shot(n):
    global i; i+=1
    os.system(f'adb exec-out screencap -p > shots/{i:02d}_{n}.png')
sh('settings put system screen_off_timeout 1800000')
sh('am start -n app.tint.filters/app.tint.MainActivity'); time.sleep(25)
print(sh('pidof app.tint.filters'))
if any('responding' in n[0] for n in nodes()): tap('Wait'); time.sleep(10)
sh('am start -n app.tint.filters/app.tint.MainActivity'); time.sleep(5); shot('start')
print([n[0] for n in nodes()])
os.system('adb push ci/photo.jpg /sdcard/Pictures/photo.jpg')
sh('content call --method scan_file --uri content://media --arg /sdcard/Pictures/photo.jpg'); time.sleep(3)
q=sh('content query --uri content://media/external/images/media --projection _id:_display_name'); print(q)
id=re.findall(r'_id=(\d+)',q)[-1]
print(sh(f'am start -a android.intent.action.EDIT -t image/jpeg -d content://media/external/images/media/{id} --grant-read-uri-permission -n app.tint.filters/app.tint.MainActivity')); time.sleep(8); shot('photo')
tap('Clean'); shot('clean')
v=[n for n in nodes() if n[0] in('Paint over the white area, a little past its edges',)]; print(v)
B=v[0][3]; T=200; W=1080; H=B-T     # rough photo box
def P(fx,fy):                        # fraction of the photo -> screen
    pw=min(W-52,(H-52)*3/4); ph=pw*4/3
    return int(W/2+(fx-.5)*pw), int((T+B)/2+(fy-.5)*ph)+41
def scrub(fx0,fy0,fx1,fy1,n):
    pts=[]
    for k in range(n+1):
        y=fy0+(fy1-fy0)*k/n; pts+=[P(fx0 if k%2==0 else fx1,y),P(fx1 if k%2==0 else fx0,y)]
    sh('input motionevent DOWN %d %d'%pts[0])
    for p,q in zip(pts,pts[1:]):
        for t in (.33,.66,1): sh('input motionevent MOVE %d %d'%(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
    sh('input motionevent UP %d %d'%pts[-1])
scrub(.2,.45,.75,.72,7); shot('painted')
tap('✦  Clean it'); time.sleep(4); shot('haze_cleaned'); sh('input tap 1000 2137'); time.sleep(3); shot('stronger'); sh('input tap 747 2137'); time.sleep(3)
tap('Spots'); 
for x,y in((500,900),(2500,700),(2700,1300)):
    a=P(x/3072,y/4000); sh('input swipe %d %d %d %d 200'%(a[0]-3,a[1]-3,a[0]+4,a[1]+4))
shot('spots_painted'); tap('✦  Clean it'); time.sleep(4); shot('spots_cleaned')
tap('Undo'); time.sleep(3); shot('undone')
for x,y in((500,900),(2500,700),(2700,1300)):
    a=P(x/3072,y/4000); sh('input swipe %d %d %d %d 200'%(a[0]-3,a[1]-3,a[0]+4,a[1]+4))
tap('✦  Clean it'); time.sleep(4)
tap('Done'); time.sleep(8); shot('applied')
tap('Save'); time.sleep(10); shot('saved')
f=sh('find /sdcard/Pictures/Tint -name "*.jpg"').split(); print(f)
if f: os.system(f'adb pull "{f[-1]}" shots/zz_saved.jpg')
tap('New'); time.sleep(2); shot('start_again')
sh('am force-stop app.tint.filters'); sh('am start -n app.tint.filters/app.tint.MainActivity'); time.sleep(6)
sh('input tap 195 1700'); time.sleep(5); shot('reopened'); tap('Clean'); shot('clean_again'); tap('Start over'); time.sleep(3); shot('start_over')
