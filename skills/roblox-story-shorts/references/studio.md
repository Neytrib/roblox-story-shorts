# Production from a clean folder

## First run

Use the absolute installation directory containing SKILL.md for SKILL below. Pick a new episode name. Run commands from the user's workspace. These commands use a Unix shell. On Windows, use the environment's Scripts/python.exe and set the path using the shell's syntax.

```sh
python3 "$SKILL/scripts/new_episode.py" episodes/dawn
cd episodes/dawn
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python render.py --preview --out test.mp4
```

Check the interpreter version first. If python3 is older than 3.10, use a newer interpreter for both setup commands. A compatible existing Python environment works too. The copy needs Python 3.10+, ModernGL, NumPy and Pillow, an OpenGL 3.3 context, FFmpeg with libx264 and AAC, and ffprobe. No game client, game account or browser is involved in rendering. On a headless Linux machine with EGL and Mesa try `SHORTS_GL=egl`. Use `SHORTS_FONT` for a path to an available thick, rounded TrueType font. If no matching system font is available, Pillow's default is used.

The test is a silent 5.6-second alarm clock chase. Check that the clock grows legs and the kid runs in the final shot. If OpenGL is unavailable, use an available 3D pipeline for the picture and retain the timing and finishing workflow below. If software installation is restricted, respect that restriction.

## Build the real cut

Edit only the episode copy. The commands below write new files and expect unused output paths. Increment names for revisions.

1. Assemble the edited narration as voice.wav on the movie timeline from second zero, including planned gaps. Save original takes separately. Use 48 kHz mono or stereo WAV. Confirm actual speech before marking times.
2. Align the recording using an available word-level transcription or forced-alignment tool. Otherwise listen in short overlapping windows and mark the words against the waveform. The included renderer consumes timestamps. It does not invent or extract them. Save words.json in UTF-8 as an ordered list of triples with start and end in seconds. One word per row, attach punctuation to the word. For example, `[[0.12, 0.36, "My"], [0.38, 0.72, "shoe"], [0.76, 1.21, "vanished!"]]`. Verify first and last words, pauses and every splice. Keep positive durations and increasing starts and ends, with at most 50 ms overlap. All words must fit the voice and picture.
3. Replace scene.py, including the demo words and alarm action. Set DURATION in seconds to cover the complete voice and planned end beat. Use an exact number of frames at 30 fps. Multiples of 0.1 seconds are convenient for score generation. Design each shot against word timings.
4. Prepare music.wav and optionally effects.wav as 48 kHz mono or stereo files aligned at zero. The score should cover the entire picture and resolve before the end. A supplied stereo mix.wav can replace all three stems. The voice and premix cannot be longer than the picture. Pad intentional gaps into the tracks. Keep original media separate from exports.

## Scene API

The renderer calls `scene.shot(t)` with the absolute time in seconds. Draw the actors and moving objects, then return a Camera. Define sets as stable, no-argument functions that draw only static scenery. Reusing a set function caches its meshes. Avoid creating a new set function every frame. Use a local time for each shot. Here is a minimal camera move.

```python
from math import sin
from stage import Camera, group, soft
from cast import actor
import village

DURATION = 2.5

def shot(t):
    with group((0, 0, -.6 + t*.23), (0, .13, 0)):
        anchors = actor(t, style="cherry", pose="hold", face="shock")
        x, y, z = anchors["grip"]
        soft((x, y, z+.24), (.73, .75, .62), "#ffd327")
    return Camera(eye=(.7*sin(t), 3.6, 11-t), aim=(0, 3, 0), set=village.street)
```

- Positions are XYZ with Y up and the actors looking toward +Z. A full-size avatar is about five units tall. Place the camera on +Z looking toward the origin. FOV is vertical degrees, roll is radians. Adjust Camera.shadows to cover large scenes.
- Use `with group(pos, rot, scale)` to nest transforms. Rotations are local Euler radians in X, Y, Z order. Shapes `box`, `soft`, `oval` and `cylinder` accept center, full dimensions and hex color. Cylinders run along Y. Use positive dimensions. Use `world(point)` inside a group for a transformed position.
- The actor styles are sky, mint and cherry. For a new palette, customize STYLES in cast.py or use `cast.STYLES["mint"] = cast.STYLES["mint"]._replace(coat="#7647c7")` in your scene module. Keep the existing style key to preserve that character’s hair or hat. Poses are idle, walk, run, point, hold, cheer, wave, scared and kneel. Faces are smile, happy, sad, angry and shock. Use action from 0 to 1 to ease into a pose, look and tilt in radians, and talk from 0 to 1 to match voiced syllables. Keep prop attachments in actor-local space. The left hand is screen right when the actor faces the camera.
- Use village.street or village.room as starting sets. Create new story-specific locations, props, palettes and actions. Define an optional `scene.overlay(image, t)` for short labels. render.py draws word captions afterward. It reads words.json automatically.

## Render, listen and finish

Run these inside the episode folder with the configured Python interpreter. Pick actual shot times, a good title and a cover frame from the new story.

```sh
python render.py --sheet 0 1 3 5 --out hooks.jpg
python render.py --preview --out preview.mp4
python render.py --out picture.mp4
python render.py --still 3.4 --title "THE LOST SHOE" --no-captions --out Dawn-Cover.jpg
python finish.py Dawn --effects effects.wav
```

For a silent animation with no word file, use `python render.py --no-captions --out clip.mp4` after replacing scene.py. Skip the audio finishing step for a silent deliverable.

Use `python finish.py Dawn` without an effects track, or `python finish.py Dawn --mix mix.wav` with a complete stereo mix. Pass `--picture picture-v2.mp4` if using a revised picture. Keep the same word file in both passes. The master script normalizes and limits levels, ducks the score under narration in stem mode, preserves video frames, exports Dawn.mp4 and Dawn.en.srt, then reports technical measurements. It uses a local filesystem supporting hard links to avoid overwriting outputs.

Review the black, freeze, silence and loudness messages. The default finishing check rejects clipping, missing audio and at least half a second of trailing silence. An intentionally silent ending may need a tailored check in the episode copy. Never add meaningless noise to pass a check.

Watch the actual video and listen to the full mix. Check for different voices creeping into one take, words cut short, audio disappearing before the last beat and captions following a discarded take. Review the SRT for natural line breaks, reading time and correct spelling. Where playback isn't available, inspect exported frames around all cuts, review available audio separately and disclose exactly what you could check.
