"""Run inside the episode copy. See --help for preview, still, sheet and movie modes."""
import argparse
from bisect import bisect_right
from functools import lru_cache
import json
import math
import os
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont
import scene
from stage import Stage


@lru_cache(48)
def font(size):
    options = [os.getenv('SHORTS_FONT'), 'arialbd.ttf', 'DejaVuSans-Bold.ttf',
               '/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf',
               '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
               '/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf']
    for name in filter(None, options):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def caption(image, word, age, level=.735, scale=.082):
    draw = ImageDraw.Draw(image)
    factor = 1 - .18*math.exp(-age*41) + .092*math.exp(-((age-.073)/.052)**2)
    size = max(4, round(image.width*scale*factor))
    width = draw.textlength(word, font=font(size))
    if width > image.width*.87:
        size = max(4, int(size*image.width*.87/width))
    border = max(1, round(size*.09))
    draw.text((image.width*.5, image.height*level), word, font=font(size),
              anchor='mm', fill='#ffe81a', stroke_width=border, stroke_fill='#110d1d')


def render(args):
    out = args.out
    if out.exists():
        raise FileExistsError(f'Choose a new --out path. {out} already exists.')
    frames = round(scene.DURATION*30)
    if frames <= 0:
        raise ValueError("DURATION must be positive")
    if not args.sheet and args.still is None and out.suffix.lower() != '.mp4':
        raise ValueError('Movie output must end in .mp4')
    sample = getattr(scene, 'DEMO_WORDS', None)
    if args.words.exists():
        words = json.loads(args.words.read_text(encoding='utf-8-sig'))
    elif sample is not None:
        words = sample
        print("Rendering the silent alarm-clock example.")
    elif args.no_captions:
        words = []
    else:
        raise ValueError("Supply --words or use --no-captions for a picture-only pass.")
    starts = [row[0] for row in words]
    if starts != sorted(starts) or any(not 0 <= a < b <= frames/30+.001 for a,b,_ in words):
        raise ValueError('Check word order and duration against the picture.')
    width = 216 if args.sheet else 360 if args.preview else 1080
    height = width*16//9
    stage = Stage(width, height, 2 if width < 1080 else 4)

    def frame(t):
        if not 0 <= t < frames/30:
            raise ValueError(f'Frame {t} is outside this film')
        pic = stage.render(scene.shot, t)
        if hasattr(scene, 'overlay'):
            scene.overlay(pic, t)
        i = bisect_right(starts, t+.012)-1
        if i >= 0 and not args.no_captions:
            start, end, word = words[i]
            if t < end+.204:
                caption(pic, word, max(t-start, 0))
        return pic

    if args.still is not None:
        pic = frame(args.still)
        if args.title:
            caption(pic, args.title, .35, level=.135, scale=.123)
        pic.save(out, quality=96, subsampling=0)
        return
    if args.sheet:
        cols = min(5, len(args.sheet))
        sheet = Image.new('RGB', (width*cols, height*math.ceil(len(args.sheet)/cols)))
        for i, t in enumerate(args.sheet):
            pic = frame(t)
            ImageDraw.Draw(pic).text((7, 8), f'{t:.2f}', font=font(14),
                                     stroke_width=2, stroke_fill='black', fill='white')
            sheet.paste(pic, (width*(i%cols), height*(i//cols)))
        sheet.save(out, quality=95)
        return
    cmd = ['ffmpeg','-nostdin','-v','error','-n','-f','rawvideo','-s',f'{width}x{height}',
           '-r','30','-pix_fmt','rgb24','-i','pipe:0','-an','-vf',
           'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
           '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
           '-c:v','libx264','-preset','veryfast','-crf','18' if args.preview else '15',
           '-movflags','+faststart',str(out.absolute())]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for i in range(frames):
            proc.stdin.write(frame(i/30).tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('ffmpeg could not encode the picture')
    print(f'{out} • {frames} frames at 30 fps • {frames/30:.3f}s')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True, help='New movie (.mp4) or image (.jpg, .png)')
    parser.add_argument('--words', type=Path, default=Path('words.json'))
    parser.add_argument('--no-captions', action='store_true')
    parser.add_argument('--title', help='Short title to add to --still')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--preview', action='store_true', help='360x640 movie instead of 1080x1920')
    mode.add_argument('--still', type=float, help='Frame time in seconds for cover or inspection')
    mode.add_argument('--sheet', type=float, nargs='+', help='Times in seconds for captioned thumbnails')
    render(parser.parse_args())
