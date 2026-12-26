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
tap('Canvas') ; shot('canvas'); [sh('input swipe 540 1900 540 500 150') for _ in range(5)]; time.sleep(2); tap('Create canvas'); time.sleep(3); shot('editor')
tap('Text'); time.sleep(2); shot('writer')
sh('input text SPOT'); tap('Done'); tap('Colour'); sh('input tap 445 2075'); time.sleep(1)
w,h=map(int,re.search(r'(\d+)x(\d+)',sh('wm size')).groups())
sh('input swipe 540 1050 300 600 700'); time.sleep(1); shot('text_topleft')
tap('Draw'); time.sleep(1); sh('input swipe 700 1200 900 1400 500'); time.sleep(1); shot('drawn')
tap('Crop'); time.sleep(1); shot('crop_screen')
def right():  # drag the right side in, from the middle of the photo
    sh(f'input swipe {w-74} 1050 700 1050 700'); time.sleep(1)
right(); shot('side_pulled')
tap('Rotate'); shot('rotated'); tap('Flip'); shot('flipped'); tap('Done'); time.sleep(3); shot('applied_rot_flip')
tap('Crop'); time.sleep(1); shot('reopened'); tap('Reset'); shot('reset'); tap('Done'); time.sleep(3); shot('back_to_full')
tap('Crop'); tap('1:1'); shot('square'); tap('Done'); time.sleep(3); shot('square_applied')
tap('Crop'); tap('Cancel'); shot('cancelled'); tap('Cutout'); shot('cutout_tab')
