"""Open the animated PPTX in PowerPoint (no window) and list what PowerPoint reads from each slide's animation sequence."""
import os
import sys
from collections import Counter

import win32com.client

path = os.path.abspath(sys.argv[1])
app = win32com.client.DispatchEx('PowerPoint.Application')
had = app.Presentations.Count
pres = app.Presentations.Open(path, True, False, False)  # ReadOnly, Untitled, WithWindow
DIR = {1: 'up', 2: 'right', 3: 'down', 4: 'left'}
try:
    print('slides', pres.Slides.Count)
    for sl in pres.Slides:
        seq = sl.TimeLine.MainSequence
        if seq.Count == 0:
            continue
        kinds, trig, dirs = Counter(), Counter(), Counter()
        first = []
        for i in range(1, seq.Count + 1):
            e = seq.Item(i)
            kinds[(e.EffectType, e.Exit)] += 1
            trig[e.Timing.TriggerType] += 1
            if e.EffectType == 22:
                dirs[DIR.get(e.EffectParameters.Direction, e.EffectParameters.Direction)] += 1
            if len(first) < 4:
                first.append((e.Shape.Name, e.EffectType, e.Timing.TriggerType, round(e.Timing.TriggerDelayTime, 2), round(e.Timing.Duration, 2),
                              DIR.get(e.EffectParameters.Direction, '') if e.EffectType == 22 else ''))
        motion = 0
        for i in range(1, seq.Count + 1):
            e = seq.Item(i)
            for j in range(1, e.Behaviors.Count + 1):
                if e.Behaviors.Item(j).Type == 1:
                    motion += 1
        print(f'slide {sl.SlideIndex}: effects {seq.Count}, clicks {trig.get(1, 0)}, with-previous {trig.get(2, 0)}, '
              f'types {dict(kinds)}, wipe dirs {dict(dirs)}, motion paths {motion}')
        for f in first:
            print('     ', f)
finally:
    pres.Close()
    if app.Presentations.Count == 0 and had == 0:
        app.Quit()
