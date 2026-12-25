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
for k in range(1,31):
    sh(f'input text {line}{k}'); sh('input keyevent 66')
time.sleep(1); shot('long_typed')
e=[n for n in nodes() if 'EditText' in n[1]][0]; print(e[1:])
cx=(e[2]+e[4])//2
sh(f'input swipe {cx} {e[3]+100} {cx} {e[5]-60} 400'); time.sleep(1); shot('scrolled_up')
tap('Start'); shot('start_btn'); sh('input text FIRST'); shot('typed_at_start')
tap('Clear'); shot('cleared'); tap('Undo'); shot('undone')
tap('Done'); time.sleep(1); shot('placed')
for t in ['Style','Colour','Stroke','Size']: tap(t); shot('sec_'+t)
tap('Duplicate'); shot('dup'); tap('Delete'); shot('deleted'); tap('Undo delete'); shot('undo_delete')
tap('Add'); shot('add'); tap('Stickers'); shot('stickers')
g=[n for n in nodes() if n[2]>50 and n[3]>1200 and n[0]]; n=g[-6] if len(g)>6 else (0,0,300,1700,300,1700); sh(f'input tap {(n[2]+n[4])//2} {(n[3]+n[5])//2}'); time.sleep(2); shot('sticker')
for t in ['Picture','Opacity','Size']: tap(t); shot('pic_'+t)
w,h=map(int,re.search(r'(\d+)x(\d+)',sh('wm size')).groups())
sh(f'input tap {w//2} {int(h*.42)}'); time.sleep(1); shot('tap_middle')
sh(f'input tap {w//2} {int(h*.25)}'); time.sleep(1); shot('tap_text')
print(subprocess.run('adb logcat -d -b crash',shell=True,capture_output=True,text=True).stdout[-4000:])
