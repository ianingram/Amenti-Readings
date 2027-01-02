# Fair Verona — by the R&J Band: Music from Romeo and Juliet

Decided with Ian, 2 Jan 2027: the title above; the cover a square crop of the drum corps marching in the finale
(`ep24-fa-corps-*`); songs first, then instrumentals; the San Zeno Score Suite counted as an instrumental. Where the album
lives (its own page or not) is decided later; for now the videos page is enough.

Tracks, level-matched to −14 LUFS (peaks at or below −0.4 dB) from the masters in `rhyme-studio/masters/` — gain then a
limiter, the masters themselves untouched. `levels.json`: [number, title, master, LUFS before, gain dB, LUFS after, peak, file].

1. I Dreamt a Dream · 2. Star-Crossed Lover · 3. In the Garden · 4. Meet Me at Zeno · 5. Prince of Cats ·
6. I Dreamt a Dream (instrumental) · 7. Star-Crossed Lover (instrumental) · 8. In the Garden (instrumental) ·
9. Meet Me at Zeno (instrumental) · 10. Prince of Cats (instrumental) · 11. Fortune's Fool (instrumental) ·
12. The San Zeno Score Suite (instrumental) · 13. The Finale

To rebuild a track: `ffmpeg -i masters/<master> -af "volume=<gain>dB,alimiter=limit=0.891:attack=5:release=60:level=disabled" -ar 44100 -c:a flac -sample_fmt s32 fair-verona-NN-<title>.flac`
The album files are not on the Media Door yet.
