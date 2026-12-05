"""Check the plugin lights the same nodes as xLights' own Faces effect.

Writes a sequence with one Faces effect per mouth shape on a model, renders it
with xLights (headless), and compares the lit nodes, shape by shape, with what
shoutouts.FaceRenderer draws from the same face definition.

usage: python3 xlights_check.py <show folder> "<xLights model>" <face name>
The render goes in <show folder>/_render_check (xLights' sandbox only reaches
the show folder) and is deleted afterwards.
"""
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from xml.sax.saxutils import quoteattr

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import shoutouts as so  # noqa: E402

SHOW, MODEL, FACE = sys.argv[1:4]
XL = "/Applications/xLights.app/Contents/MacOS/xLights"
STEP, PER = 25, 4                              # ms per frame, frames per shape
SHAPES = [p for p in so.PHONEMES]
OUT = os.path.join(SHOW, "_render_check")
os.makedirs(OUT, exist_ok=True)

root = ET.parse(os.path.join(SHOW, "xlights_rgbeffects.xml")).getroot()
model = next(m for m in root.iter("model") if m.get("name") == MODEL)
face = next(f for f in model.findall("faceInfo") if f.get("Name") == FACE)

pal = ",".join("C_BUTTON_Palette%d=#FFFFFF,C_CHECKBOX_Palette%d=1" % (i, i) for i in range(1, 9))
dur = (len(SHAPES) + 1) * PER * STEP
effects = ["E_CHECKBOX_Faces_Outline=1,E_CHOICE_Faces_Eyes=Open,E_CHOICE_Faces_FaceDefinition=%s,"
           "E_CHOICE_Faces_Phoneme=%s,E_CHOICE_Faces_TimingTrack=" % (FACE, p) for p in SHAPES]
o = ['<?xml version="1.0" encoding="UTF-8"?>',
     '<xsequence BaseChannel="0" ChanCtrlBasic="0" ChanCtrlColor="0" FixedPointTiming="1" ModelBlending="false">',
     '  <head><version>2026.21</version><author></author><author-email></author-email><author-website></author-website>'
     '<song>faces</song><artist></artist><album></album><MusicURL></MusicURL><comment></comment>'
     '<sequenceTiming>25 ms</sequenceTiming><sequenceType>Animation</sequenceType><mediaFile></mediaFile>'
     '<sequenceDuration>%.3f</sequenceDuration><imageDir></imageDir></head>' % (dur / 1000),
     '  <nextid>%d</nextid>' % (len(SHAPES) + 1),
     '  <ColorPalettes><ColorPalette>%s</ColorPalette></ColorPalettes>' % pal,
     '  <EffectDB>' + "".join("<Effect>%s</Effect>" % e for e in effects) + '</EffectDB>',
     '  <DataLayers></DataLayers>',
     '  <DisplayElements><Element collapsed="false" type="model" name=%s visible="true" /></DisplayElements>' % quoteattr(MODEL),
     '  <ElementEffects><Element type="model" name=%s><EffectLayer>' % quoteattr(MODEL)]
for i, p in enumerate(SHAPES):
    a = i * PER * STEP
    o.append('<Effect ref="%d" name="Faces" id="%d" startTime="%d" endTime="%d" palette="0" />' % (i, i + 1, a, a + PER * STEP))
o += ['</EffectLayer></Element></ElementEffects>', '  <lastView>0</lastView>', '</xsequence>', '']
xsq = os.path.join(OUT, "faces_check.xsq")
open(xsq, "w").write("\n".join(o))
subprocess.run([XL, "--headless", "-q", "-s", SHOW, "-od", OUT, xsq], check=True, timeout=120)

# xLights' render: absolute channels through the sparse ranges.
step, chans, sparse, frames = so.read_fseq(os.path.join(OUT, "faces_check.fseq"))


def absolute(frame):
    if not sparse:
        return {i: v for i, v in enumerate(frame) if v}
    out, at = {}, 0
    for s, c in sparse:
        for k in range(c):
            if frame[at + k]:
                out[s + k] = frame[at + k]
        at += c
    return out


# The plugin, with the same face, model channels from the layout's start.
start = int(sys.argv[4]) - 1 if len(sys.argv) > 4 else None
lit_any = absolute(frames[PER // 2])
if start is None:
    start = min(lit_any) - (min(lit_any) % 3)   # first lit channel's node
cfg = so.load_config.__globals__["DEFAULTS"].copy()
cfg = dict(cfg, colors={k: "#ffffff" for k in so.COLOR_KEYS}, glowModels=[], restOfShow="dark", blink=False)
cfg["faces"] = so.clean_faces([{"model": "M", "parts": dict(face.attrib)}])
count = int(model.get("PixelCount") or 0) * 3 or 100000
renderer = so.FaceRenderer(cfg, {"M": (start, count, 3)})

bad = 0
for i, p in enumerate(SHAPES):
    theirs = set(absolute(frames[i * PER + PER // 2]))
    buf = bytearray(start + count)
    renderer.draw(buf, i, False, 1.0)
    mine = {k for k, v in enumerate(buf) if v}
    tn, mn = {(c - start) // 3 + 1 for c in theirs}, {(c - start) // 3 + 1 for c in mine}
    ok = tn == mn
    bad += not ok
    print("%-5s xLights %3d nodes, plugin %3d nodes  %s" % (p, len(tn), len(mn), "same" if ok else
          "DIFFERENT: only xLights %s, only plugin %s" % (sorted(tn - mn)[:12], sorted(mn - tn)[:12])))
print("model starts at channel", start + 1)
shutil.rmtree(OUT)
sys.exit(1 if bad else 0)
