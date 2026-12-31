# Rules for every reel in this repo

## A reel is not complete without a cover and a short caption
When a reel is finished, deliver these three together, without being asked:

1. **The video** (MP4).
2. **A reel cover**: 1080x1920 JPG, saved as `out/<name>_cover.jpg`. Same 3D look or style as the reel, one clear idea, a headline of 2 or 3 short lines in the brand's own font (Anek Devanagari for Prasanna Explains and Tarun Udyojak). Keep all text inside y 240 to 1680 so the profile grid does not cut it.
3. **A short caption**: saved as `caption.txt` and written out in the chat, ready to copy.

### Caption: keep it short
- At most 4 short lines plus hashtags, about 250 characters before the hashtags.
- Line 1: the hook. Line 2: one line of context, without giving away the answer. Line 3: one question for comments.
- 3 to 5 hashtags. No lists, no full breakdown, no retelling of the script.
- If the reel uses estimated figures, say so in a few words (for example `अंदाजे आकडे`).
- Claim nothing that the reel does not say.

## Voiceovers location
All voiceovers are in the `voiceovers/` folder on the `main` branch, one folder per reel: `voiceovers/<reel-name>/vo.mp3` with its `script.txt`. The list is in `voiceovers/README.md`.

- Before making a reel, look there first and use the voiceover that is already made (copy it to the reel's `public/vo.mp3`). On another branch, get it with `git fetch origin main && git checkout origin/main -- voiceovers/<reel-name>`.
- Save every new voiceover there, on `main`, and add its row to the list.
