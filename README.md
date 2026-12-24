# Perpetual Happiness

A calm 35 to 45 second Reel each day: one practice from Indian traditions, especially Jain philosophy, and what one published study found about it. Owned by Mr Subhash Burad (SCBwinz). Adapted from the AI Lingo pipeline.

## How it works

1. `practices.json` holds the practices. Each entry has the tradition, how to do it, one study (citation, link, design, findings, limits) and a safety line. Every study detail was checked against the paper. Add new practices in the same shape, and check each study yourself before adding it.
2. **Make Reel** (Actions tab) picks the next practice, has Gemini write five scenes from that entry only, and has a second Gemini check reject any claim the entry doesn't support, any medical claim and any overstated finding. Gemini then reads it in a calm voice, and `calm.py` draws it: a soft gradient, a breathing circle, the scene's words and captions that light up as they are spoken.
3. Watch the **reel** artifact on the run page. To post it, run **Publish reviewed Reel** with that run's ID and tick the approval box. It goes to Instagram (with the AI label) and then, if switched on, to YouTube as a Short.
4. After a month of reviewed posts, set `ENABLE_SCHEDULE=true` (a preview every morning at 6 AM India time) and, if you want, `AUTO_PUBLISH=true` to post it without review.

## Setup

- Secrets and variables: see `SECRETS.md` and `.env.example`. Put real keys only in Settings > Secrets and variables > Actions, never in a file here.
- Run **Check service connections** after adding keys.
- Switches (repository variables): `ENABLE_PUBLISH`, `ENABLE_YOUTUBE`, `YT_PRIVACY` (private first), `ENABLE_SCHEDULE`, `AUTO_PUBLISH`. Optional: `TTS_VOICE` (default Algenib, a deep male voice with an Indian accent), `GEMINI_MODEL`, `BRAND_NAME`.
- `python ph.py render-test` draws a sample Reel locally with no key, to check the look.
- `docs/` is the website for GitHub Pages (home page and privacy policy), which Google needs for the YouTube upload app. Pages works once the repo is public.

## Safety rules built in

- Only facts from the practice's entry; no cure, treatment or prevention claims; "a study found", never "science proves".
- Each caption names the study and says it is general wellbeing information, not medical advice.
- One post a day per platform, never the same video twice, and an uncertain post stops later posts until checked.
