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
tap('Crop'); shot('crop'); sh('input swipe 540 1700 540 1300 700'); time.sleep(1); shot('dragged_inside')
tap('4:5'); shot('ratio'); sh('input swipe 1000 1560 700 1200 800'); time.sleep(1); shot('corner')
tap('Rotate'); shot('rotated'); tap('Flip'); shot('flipped'); tap('Done'); time.sleep(4); shot('applied')
tap('Cutout'); shot('cutout'); tap('Save'); time.sleep(10); shot('saved')
print([n[0] for n in nodes()])
f=sh('find /sdcard/Pictures /sdcard/DCIM -name "*.jpg" -newer /sdcard/Pictures/photo.jpg').split(); print(f)
if f: os.system(f'adb pull "{f[-1]}" shots/zz_saved.jpg')
