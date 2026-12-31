# Roblox Story Shorts

A Codex skill for making original, narrated vertical stories with chunky 3D characters. Give it a theme or let it pick one. It studies reference videos, compares story ideas, animates the winning hook, mixes the audio, creates subtitles and checks the export.

![Silent rendered sample of an alarm clock growing legs and running from a surprised child](docs/clock.gif)

*The included 5.6-second graphics test is silent. The skill uses your available audio tools for full episodes.*

## Install in Codex

Paste this into a Codex chat with GitHub access.

```text
$skill-installer Install https://github.com/Neytrib/roblox-story-shorts/tree/main/skills/roblox-story-shorts
```

Start a fresh chat in a writable project folder. To try the renderer first, paste this.

```text
$roblox-story-shorts Set up a fresh episode folder and render the included
silent alarm-clock test. Check that I can play the MP4.
```

## Make your first short

```text
$roblox-story-shorts Make one original 60-second comedy. Watch the reference
videos, choose the clearest surprising hook and show it in the first three
seconds. Keep the plot easy to follow with the sound off. Make the complete
3D video with English narration, an original score, effects, animated
captions, a cover and a timed SRT. Review the ending. Save everything locally.
```

For a series, ask for separate episodes with different conflicts and endings. Use a new folder for each one. Provide your own public reference links or authorized local clips if you want a different style.

## What you need

- Codex with a writable workspace and shell access. The [skill](skills/roblox-story-shorts/SKILL.md) guides Codex through creative work and production.
- For the included renderer, Python 3.10 or newer, OpenGL 3.3, FFmpeg with libx264 and AAC, and ffprobe. Python dependencies are listed in [requirements.txt](skills/roblox-story-shorts/assets/studio/requirements.txt). See [studio setup](skills/roblox-story-shorts/references/studio.md) for commands and headless Linux notes.
- For narration, original music and effects, use Sound if available in your environment or supply recordings you can use. Audio generation access and speech alignment tools are separate from this repository.
- Viewing TikToks depends on access in your session. The [story guide](skills/roblox-story-shorts/references/story.md) includes the references, viewing checklist and a fallback if playback is unavailable.

## What you get

The starter includes a local renderer, three original characters, two sets, a sample animation and tools for timed captions, audio mixing, subtitle export and technical review. A full episode involves writing new scenes, preparing audio and checking word times. Running the test alone produces only the sample.

Default deliverables are a portrait **1080 × 1920 MP4** at 30 fps, a **JPG cover**, a matching **English SRT** and editable episode files. The included Python tools run locally. They never publish your work.

This independent project uses original block characters and geometry. It has no affiliation with Roblox.
