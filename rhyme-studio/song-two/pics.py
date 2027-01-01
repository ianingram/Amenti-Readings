# The song's pictures live in song.json ("pics": [[beat, file]]), since Ian places them on the production board
# (tools/board/build_song.py, apply_song.py). build.py keeps whatever is there. A name ending .mp4 is a moving picture;
# its painting, same name .jpg, stands behind it. Romeo's guitar solos were filmed 1 Jan 2027 (romeo-and-juliet/veo/zeno-solos.json).
import json, os
PICS=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'song.json')))['pics']
