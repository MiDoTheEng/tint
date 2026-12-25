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
sh('am start -n app.tint.filters/app.tint.MainActivity'); time.sleep(5); shot('start')
print([n[0] for n in nodes()])
tap('Canvas') ; shot('canvas'); [sh('input swipe 540 1900 540 500 150') for _ in range(5)]; time.sleep(2); tap('Create canvas'); time.sleep(3); shot('editor')
tap('Text'); time.sleep(2); shot('writer')
line='This%sis%sa%slong%spiece%sof%swriting%sline%s'
for k in range(1,7):
    sh(f'input text {line}{k}'); sh('input keyevent 66')
time.sleep(1); shot('long_typed')
e=[n for n in nodes() if 'EditText' in n[1]][0]; print(e[1:])
cx=(e[2]+e[4])//2
sh(f'input swipe {cx} {e[3]+100} {cx} {e[5]-60} 400'); time.sleep(1); shot('scrolled_up')
tap('Start'); shot('start_btn'); sh('input text FIRST'); shot('typed_at_start')
tap('Clear'); shot('cleared'); tap('Undo'); shot('undone')
tap('Done'); time.sleep(1); shot('placed')

tap('Colour'); d=nodes(); sh('input tap 445 2075'); time.sleep(1)
w,h=map(int,re.search(r'(\d+)x(\d+)',sh('wm size')).groups())
cx,cy=w//2,int(h*.41)
shot('red')
sh(f'input swipe {cx} {cy} {cx+250} {cy+300} 600'); time.sleep(1); shot('dragged')
sh(f'input tap {cx+250} {cy+300}'); time.sleep(2); shot('tap_opens_editor')
tap('Cancel'); shot('after_cancel')
sh(f'input swipe {cx+250} {cy+300} {cx+8} {cy+300} 900'); time.sleep(1); shot('dragged_to_middle')
tap('Duplicate'); tap('Size'); sh('input tap 800 2045'); time.sleep(1); sh('input tap 900 2140'); time.sleep(1); shot('size_rotate')
sh('input keyevent 4'); time.sleep(1); shot('filters'); tap('Text'); shot('back_to_text')
