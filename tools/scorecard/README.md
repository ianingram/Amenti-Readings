# Production scorecard

Measures every production from its files and builds one page with a tab per book.

    curl -s https://raw.githubusercontent.com/ianingram/Amenti.live/main/amenti-voice.js > /tmp/av.js
    node tools/scorecard/seams.js . /tmp/av.js > /tmp/seams.json
    python3 tools/scorecard/measure.py . /tmp/seams.json > /tmp/scores.json
    # fetch each chapter's opening picture and the placards to <imgdir>/md5(url).img, then
    python3 tools/scorecard/prep.py /tmp/scores.json <imgdir> <tc-hero.json> > /tmp/works.json
    # page.html: replace WORKS with works.json and STAMP with the date

Targets for 10 are in measure.py. Scenes marked `recorded` in sound.json count as fully sounded and scored.
Placard, colour and grouping for each book are in prep.py (CFG).

The Album and Hardcopy tables are written by hand in page.html (album: the Rhyme Studio songs, masters, instrumentals, videos; hardcopy: the print editions). Update them there before a rebuild.
