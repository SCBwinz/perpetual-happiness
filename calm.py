"""Draws a calm 1080x1920 Reel for Perpetual Happiness: a soft gradient, a slowly breathing circle,
the scene's heading and line, and captions that light up word by word with the narration.

Only Pillow, numpy and ffmpeg are needed, so a Reel renders in a couple of minutes on a GitHub runner.
"""
import datetime as dt
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from align import scene_cuts, word_times

W, H, FPS = 1080, 1920, 30
FONT = Path(__file__).with_name('assets') / 'fonts' / 'Montserrat-ExtraBold.ttf'
# Calm palettes: top colour, bottom colour, glow colour, highlight colour for the spoken word.
PALETTES = [
    ((28, 31, 74), (203, 120, 72), (255, 214, 160), (255, 205, 112)),    # dawn: indigo to saffron
    ((12, 52, 61), (196, 170, 128), (210, 245, 236), (255, 224, 150)),   # river: deep teal to sand
    ((58, 28, 66), (226, 150, 130), (255, 220, 210), (255, 214, 140)),   # dusk: plum to peach
    ((20, 44, 34), (160, 178, 120), (226, 248, 210), (255, 230, 150)),   # forest: green to moss
]
WHITE = (250, 247, 240)
BREATH = 8.0  # seconds for one slow in-and-out of the circle


def font(size):
    return ImageFont.truetype(str(FONT), size)


def palette_for(day=None):
    day = day or dt.date.today()
    return PALETTES[day.toordinal() % len(PALETTES)]


def gradient(top, bottom):
    t = np.linspace(0, 1, H)[:, None]
    rows = (np.array(top)[None, :] * (1 - t) + np.array(bottom)[None, :] * t).astype(np.uint8)
    return Image.fromarray(np.repeat(rows[:, None, :], W, axis=1), 'RGB')


def glow(color, radius):
    """A soft round glow, drawn once and scaled each frame."""
    size = radius * 4
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i in range(24, 0, -1):
        r = radius * (0.55 + 0.045 * i)
        a = int(10 + 5.5 * (24 - i))
        d.ellipse((size / 2 - r, size / 2 - r, size / 2 + r, size / 2 + r), fill=(*color, min(a, 140)))
    d.ellipse((size / 2 - radius * .55, size / 2 - radius * .55, size / 2 + radius * .55, size / 2 + radius * .55),
              outline=(*color, 230), width=6)
    return img.filter(ImageFilter.GaussianBlur(radius / 10))


def wrap(draw, text, fnt, width):
    lines, line = [], ''
    for word in text.split():
        trial = (line + ' ' + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def text_block(draw, text, fnt, y, fill, width=900, spacing=1.25):
    for line in wrap(draw, text, fnt, width):
        w = draw.textlength(line, font=fnt)
        draw.text(((W - w) / 2, y), line, font=fnt, fill=fill)
        y += fnt.size * spacing
    return y


def caption_groups(words):
    """Words shown together on screen: three at most, and never across a scene change."""
    groups, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        end = w['text'].endswith(('.', ',', '?', '!', ';', ':'))
        next_scene = i + 1 < len(words) and words[i + 1]['scene'] != w['scene']
        if len(cur) == 3 or end or next_scene or i == len(words) - 1:
            groups.append(cur)
            cur = []
    return groups


class Reel:
    def __init__(self, d, seconds, day=None):
        self.d, self.seconds = d, seconds
        top, bottom, self.glow_color, self.hi = palette_for(day)
        self.bg = gradient(top, bottom)
        self.orb = glow(self.glow_color, 170)
        self.f_brand, self.f_head = font(34), font(76)
        self.f_body, self.f_cap, self.f_source = font(44), font(64), font(30)

    def frame(self, t, scene, fade, words, group):
        img = self.bg.copy()
        # The breathing circle: grows on the in-breath, shrinks on the out-breath.
        phase = 0.5 - 0.5 * math.cos(2 * math.pi * t / BREATH)
        scale = 0.78 + 0.32 * phase
        size = int(self.orb.width * scale)
        orb = self.orb.resize((size, size), Image.BILINEAR)
        img.paste(orb, ((W - size) // 2, 560 - size // 2), orb)
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer)
        brand = self.d.get('brand', 'PERPETUAL HAPPINESS').upper()
        bw = draw.textlength(brand, font=self.f_brand)
        draw.text(((W - bw) / 2, 150), brand, font=self.f_brand, fill=(*WHITE, 200))
        # A thin line along the top shows how much of the Reel is left.
        draw.rectangle((0, 0, int(W * min(1, t / self.seconds)), 8), fill=(*self.hi, 220))
        s = self.d['scenes'][scene]
        a = int(255 * fade)
        y = text_block(draw, s['heading'], self.f_head, 860, (*WHITE, a))
        text_block(draw, s['body'], self.f_body, y + 24, (*WHITE, int(a * .85)), width=860)
        if scene == len(self.d['scenes']) - 1 and self.d.get('source_line'):
            text_block(draw, self.d['source_line'], self.f_source, 1700, (*WHITE, int(a * .75)), width=920)
        if group:
            # Captions: the spoken word in warm gold, the rest in white, above Instagram's own buttons.
            parts = [(words[i]['text'], words[i]['start'] <= t < words[i]['end'] or (i == group[-1] and t >= words[i]['end']))
                     for i in group]
            full = ' '.join(p for p, _ in parts)
            lines = wrap(draw, full, self.f_cap, 940)
            y = 1420 - (len(lines) - 1) * 40
            k = 0
            for line in lines:
                x = (W - draw.textlength(line, font=self.f_cap)) / 2
                for word in line.split():
                    text, now = parts[k]
                    k += 1
                    draw.text((x + 3, y + 4), word, font=self.f_cap, fill=(0, 0, 0, 110))
                    draw.text((x, y), word, font=self.f_cap, fill=(*(self.hi if now else WHITE), 255))
                    x += draw.textlength(word + ' ', font=self.f_cap)
                y += self.f_cap.size * 1.2
        return Image.alpha_composite(img.convert('RGBA'), layer).convert('RGB')

    def cover(self, path):
        s = self.d['scenes'][0]
        img = self.frame(2.0, 0, 1.0, [], [])
        draw = ImageDraw.Draw(img)
        hook = self.d.get('caption_hook') or s['heading']
        text_block(draw, hook, font(70), 1380, WHITE, width=900)
        img.save(path, quality=92)


def pad(seconds, path):
    """A soft drone under the voice: two low sine tones with a slow swell, very quiet."""
    expr = ('0.5*sin(2*PI*110*t)+0.35*sin(2*PI*164.81*t)+0.2*sin(2*PI*220*t)')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i',
                    f'aevalsrc={expr}:s=48000:d={seconds:.2f}',
                    '-af', f'tremolo=f=0.125:d=0.4,afade=t=in:d=2,afade=t=out:st={max(0, seconds - 2):.2f}:d=2,volume=0.06',
                    '-ac', '1', str(path)], check=True)


def animate(d, audio, out, seconds, day=None):
    """Render the Reel to out (an .mp4) with the narration in audio. Returns the Reel, for its cover."""
    reel = Reel(d, seconds, day)
    words, how = word_times(audio, d['scenes'], seconds)
    print('Caption timing:', how)
    cuts = scene_cuts(words, d['scenes'], seconds) or [seconds * i / len(d['scenes']) for i in range(len(d['scenes']) + 1)]
    groups = caption_groups(words)
    silent = Path(out).with_name('silent.mp4')
    enc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                            '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                            '-crf', '20', '-pix_fmt', 'yuv420p', str(silent)], stdin=subprocess.PIPE)
    frames = int(math.ceil(seconds * FPS))
    g = 0
    for n in range(frames):
        t = n / FPS
        scene = max(i for i in range(len(d['scenes'])) if cuts[i] <= t + 1e-6) if t >= cuts[0] else 0
        scene = min(scene, len(d['scenes']) - 1)
        since = t - cuts[scene]
        fade = min(1.0, since / 0.45) if scene else 1.0
        while g < len(groups) - 1 and t >= words[groups[g + 1][0]]['start']:
            g += 1
        group = groups[g] if groups and t >= words[groups[g][0]]['start'] - 0.05 else []
        enc.stdin.write(reel.frame(t, scene, fade, words, group).tobytes())
    enc.stdin.close()
    if enc.wait() != 0:
        raise RuntimeError('Video encoding failed')
    bed = Path(out).with_name('pad.wav')
    pad(seconds, bed)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(silent), '-i', str(audio), '-i', str(bed),
                    '-filter_complex', '[1:a][2:a]amix=inputs=2:duration=first:normalize=0[a]',
                    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k',
                    '-ar', '48000', '-shortest', '-movflags', '+faststart', str(out)], check=True)
    silent.unlink()
    bed.unlink()
    return reel
