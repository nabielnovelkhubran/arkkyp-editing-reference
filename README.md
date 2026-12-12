# arkkyp editing reference

Open [Editing Playbook](EDITING_PLAYBOOK.md) and the [cue sheet](CUE_SHEET.md) first. No setup is needed if you just want the editing style.

## Optional Windows quickstart

This is a local style sample, **not** the private production pipeline. It generates its own visuals and placeholder audio. It does not track a subject, choose clips, connect accounts, or publish anything.

Install Python 3.10+ and an FFmpeg build with libass and libx264 on PATH. Open PowerShell in this folder:

    py --version
    ffmpeg -version
    py demo.py
    Invoke-Item .\out\style-preview.mp4

The synthetic sample shows the 0.30-second intro zoom, caption pop, green emphasis, dark outline, a cut cue, and an ending accent. It does not include actual gameplay or the SFX library. No Python packages required. FFmpeg uses an installed bold font; the named reference font is DejaVu Sans.

## Optional setup prompt

    Read README.md and EDITING_PLAYBOOK.md. On this Windows PC, check Python
    and FFmpeg, then run the included offline style demo and tell me where
    the MP4 is. Use only the synthetic test inputs. Do not connect Drive or
    YouTube, make API calls, add credentials, or publish anything. Point out
    what still needs manual editing for real footage.

To edit a real Short, mark the beats with CUE_SHEET.md and apply the rules in your editor. The sample is not an automatic gameplay editor.
