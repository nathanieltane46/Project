# Review: Operation Mincemeat reel (30 s, 1080x1920)

- Built storyline A (The Man Who Never Was). Not built: B (Wojtek the bear), C (The Ghost Army); see STORYLINES.md.
- Measured: `hyperframes check` clean (0 errors, 0 warnings) after fixes: safe zones for TikTok/Reels/Shorts,
  red darkened to #861710 for 3:1 contrast on kraft, SFX given real lengths, closing stamp held 2 s.
- Audio measured, not heard: -14.6 LUFS, true peak -6.2 dB, no clipping; stamp hits at 0.69 s and 27.95 s.
- Looked at: beat sheet, seams 5 and 6, phone width, frames from the final MP4.
- No music: no music source on this machine (no HeyGen sign-in, no local MusicGen). SFX only (Pixabay licence).
- Weakest shot: s6 -> s7 is a hard cut from the sea to the telegram; with more time, carry the drifting briefcase into the telegram.
- Kept on purpose: frame 0 has the headline but the lower half is empty until the stamp lands at 0.5 s.
- Faces are plain silhouettes on purpose: no real photo used, nothing invented.

## Narration (added)
- Voice: Kokoro `bm_george` (British male), generated locally, free; speed 1.1, edge silence trimmed. Files: assets/voice/v1-v8.wav.
- Script (one line per scene, never the on-screen words verbatim):
  1. In 1943, a dead man fooled Hitler.
  2. The Allies had to take Sicily. And the Germans knew it.
  3. So British intelligence invented an officer, and gave him a real body.
  4. A fiancée's letters. Ticket stubs. A whole life, faked.
  5. Chained to him, a briefcase of fake invasion plans.
  6. A submarine left him off Spain. His papers reached German hands.
  7. Hitler took the bait, and moved troops to Greece.
  8. Then the Allies landed in Sicily.
- Mix measured, not heard: -16.1 LUFS, true peak -1.6 dBTP, no clipping. SFX lowered to 0.3-0.4 under the voice.
- Tight spots: lines 3-5 run nearly back to back (0.03-0.1 s gaps).
- Re-generating a line needs `pip install kokoro-onnx soundfile` and HYPERFRAMES_PYTHON pointing at that Python.
