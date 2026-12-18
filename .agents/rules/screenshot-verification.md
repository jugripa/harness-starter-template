# Screenshot Verification & Cropping

**Trigger:** whenever an image is selected for a guide, attached to a task, or uploaded anywhere.

## Core principle
Never use an image you haven't looked at. Guessing a timestamp leads to transitional frames, loading spinners, or the wrong screen.

## Protocol
1. **Extract candidates first.** For a video, take several frames around the moment (±2–5 s; with 0.2 s sampling you already have them in `frames/`).
2. **Look at every candidate.** Open each image with your file/image viewing tool.
3. **Reject bad frames:** blank, blurry, near-black (files < 20 kB are suspect), loading states, half-open menus, or a cursor covering the key element.
4. **Check accuracy:** the image must show exactly what the step text says (same screen, same button label, same state).
5. **Crop tightly** to the relevant area — the button, form, modal, or table being discussed. Remove browser chrome, desktop, and empty margins. Keep surrounding UI only when it's needed to find the element (e.g. where a menu lives).
6. **Redact** personal data visible in the frame (emails, phone numbers, real customer names, payment details) before saving.
7. **Log what you chose:** one line per image describing what it shows, so a reviewer can check it.
8. **Clean up** unused candidates.

Cropping example with ffmpeg (width:height:x:y in pixels):
```bash
ffmpeg -y -i frames/frame_00-01-23-400.jpg -vf "crop=820:460:310:180" guides/<slug>/img/03-save-button.png
```
