"""Build the final presentation and the speech.

  python build.py             proof crops, map and explainer slides, animated PPTX, speech PDF, then copies:
                              ../Emin_Bakhishli_FinalProject.pptx and Desktop/speech.pdf
  python build.py --check     also renders every slide to out/preview and lists the PPTX animations

Needs Python with playwright (Chrome), python-pptx, lxml, Pillow; --check also needs PowerPoint.
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(ROOT, 'tools')
OUT = os.path.join(ROOT, 'out')
PPTX = os.path.join(OUT, 'Emin_Bakhishli_FinalProject.pptx')
PDF = os.path.join(OUT, 'speech.pdf')
FINAL_PPTX = os.path.abspath(os.path.join(ROOT, '..', 'Emin_Bakhishli_FinalProject.pptx'))
FINAL_PDF = os.path.join(os.path.expanduser('~'), 'Desktop', 'speech.pdf')


def run(tool, *args):
    print(f'\n== {tool} {" ".join(args)}')
    subprocess.run([sys.executable, os.path.join(TOOLS, tool), *args], cwd=ROOT, check=True)


os.makedirs(OUT, exist_ok=True)
run('crops.py', os.path.join('..', 'screenshots'), os.path.join('img', 'shots'))
run('netmap.py', os.path.join('deck', 'project', 'slides'))
run('explain.py', os.path.join('deck', 'project', 'slides'))
run('build_anim_pptx.py', 'deck', PPTX, os.path.join(OUT, 'work'))
run('speech_pdf.py', 'deck', PDF)
if '--check' in sys.argv:
    run('preview.py', 'deck', os.path.join(OUT, 'preview'), '--scale', '0.5')
    run('ppt_verify.py', PPTX)
shutil.copyfile(PPTX, FINAL_PPTX)
shutil.copyfile(PDF, FINAL_PDF)
print('\ncopied', FINAL_PPTX)
print('copied', FINAL_PDF)
