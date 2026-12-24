# Scripts written ahead

A script here is checked against its study by hand, so a Reel can be made without Gemini writing it
(Gemini's free limit is shared by four channels). Run **Make Reel** with `script_file` set to the file's path.
The independent check still runs when Gemini allows it, and a rejection stops the run. Nothing is posted.

```json
{
  "practice": "Slow breathing before bed",        // exactly as named in practices.json
  "format": "breathe",                             // "breathe" or "short": 3-6 scenes, 20-80 spoken words, 15-40 s
                                                   // leave it out for the usual 5-scene Reel
  "caption_hook": "Can't sleep? Breathe with this circle.",
  "caption": "One or two sentences on how to do it.",  // safety line, study, disclaimer and hashtags are added
  "scenes": [
    {"heading": "Can't sleep?", "body": "Breathe with this circle",        // heading up to 50, body up to 120 characters
     "narration": "Can't sleep? Breathe with this circle. Breathe in slowly.",  // up to 320 characters
     "breath": [{"after": "Breathe in slowly", "action": "in", "seconds": 5}]}
  ]
}
```

`breath` is optional. After the words in `after` (they must appear in that scene's narration), the voice pauses for
`seconds` (1 to 10), the circle grows (`in`), stays (`hold`) or shrinks (`out`), and the screen shows the cue with a
countdown. Write the study's own numbers into the seconds, and keep the safety line in the last scene.
