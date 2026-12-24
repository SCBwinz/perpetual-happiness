# Scripts written ahead

A script here is checked against its study by hand, so a Reel can be made without Gemini writing it
(Gemini's free limit is shared by four channels). Run **Make Reel** with `script_file` set to the file's path.
The independent check still runs when Gemini allows it, and a rejection stops the run. Nothing is posted.

```json
{
  "practice": "Slow breathing in the evening",   // exactly as named in practices.json
  "format": "breathe",                           // "breathe" or "short": 3-6 scenes, 20-80 spoken words, 15-40 s
                                                 // leave it out for the usual 5-scene Reel
  "caption_hook": "Can't sleep? Breathe with this circle.",
  "caption": "How to do it and what the study found.",  // safety line, study, disclaimer and hashtags are added
  "scenes": [
    {"heading": "In as it grows, out as it shrinks", "body": "About six breaths a minute",
     "narration": "Breathe in as it grows. And out, slowly, as it shrinks.",
     "breath": [{"at": "Breathe in as it grows", "action": "in", "seconds": 4.5},
                {"at": "And out slowly as it shrinks", "action": "out", "seconds": 5.5}]}
  ]
}
```

Each beat in `breath` starts as the words in `at` are spoken (or, with `after`, once they are spoken) and lasts
`seconds` (1 to 10). The voice speaks over it and the next sentence waits until it ends. Actions:

- `in`, `out`: the circle grows or shrinks, with a cue and a countdown
- `sip`: a little more air on top of an in-breath
- `hold`: the circle stays
- `hum`: a slow out-breath with a soft low tone under it (the voice never reads a hum aloud)
- `pause`: quiet time with no breathing cue, for practices where the pause is the point

Write the study's own counts into the seconds. Heading up to 50 characters, body up to 120, narration up to 320.
