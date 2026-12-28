"""Which approved Reel is due now, if any. It picks only from approved.json and posts nothing itself.

  python3 approved.py          print the due Reel's run ID to GITHUB_OUTPUT as run_id (empty when none is due)
  python3 approved.py wait     sleep until the next Reel's time, when that is less than 5.5 hours away
  python3 approved.py check    after the video is downloaded: is it the approved one, and is it not on Instagram yet?

A Reel posts only on its own day (India time), from its time onward; one already in state.json, or any
other Reel posted that day, or an unfinished earlier post, means nothing is due."""
import datetime as dt, hashlib, json, os, sys, time, urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

IST = ZoneInfo('Asia/Kolkata')


def now():
    return dt.datetime.now(IST)


def output(**kv):
    with open(os.environ.get('GITHUB_OUTPUT', '/dev/null'), 'a') as f:
        for k, v in kv.items(): f.write(f'{k}={v}\n')


def load():
    return json.loads(Path('approved.json').read_text())['reels'], json.loads(Path('state.json').read_text())


def due():
    reels, state = load()
    if state.get('pending'):
        print('::warning::An earlier post is unfinished in state.json; nothing will post until someone checks Instagram.')
        return None
    done = {p.get('video_sha256') for p in state['published']}
    today = now().date().isoformat()
    if any(p.get('date') == today for p in state['published']):
        print('A Reel was already posted today.'); return None
    for r in reels:
        if r['video_sha256'] in done: continue
        if r['day'] != today: continue
        start = dt.datetime.fromisoformat(r['from']).replace(tzinfo=IST)
        if now() >= start:
            return r
        print(f"Next: {r['story']} at {r['from']} India time."); return None
    print('Nothing approved is due today.'); return None


def wait():
    reels, state = load()
    done = {p.get('video_sha256') for p in state['published']}
    today = now().date().isoformat()
    for r in reels:
        if r['video_sha256'] in done or r['day'] != today: continue
        start = dt.datetime.fromisoformat(r['from']).replace(tzinfo=IST)
        left = (start - now()).total_seconds()
        if 0 < left < 5.5 * 3600:
            print(f"Waiting {left / 60:.0f} minutes for {r['story']}.")
            time.sleep(left + 30)
        return


def recent_captions():
    token, account = os.environ['IG_ACCESS_TOKEN'], os.environ['IG_USER_ID']
    version = os.getenv('IG_API_VERSION', 'v27.0')
    req = urllib.request.Request(f'https://graph.facebook.com/{version}/{account}/media?fields=caption,timestamp&limit=6',
                                 headers={'Authorization': 'Bearer ' + token})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return [(m.get('caption') or '', m.get('timestamp', '')) for m in json.load(resp).get('data', [])]


def check(run_id):
    reels, _ = load()
    r = next(x for x in reels if x['run_id'] == run_id)
    # Compare the picture and sound themselves: a copy of the file can differ only in its wrapper.
    import subprocess
    def md5(stream):
        out = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', 'output/reel.mp4', '-map', stream, '-c', 'copy', '-f', 'md5', '-'], text=True)
        return out.strip().split('=')[-1]
    if (md5('0:v'), md5('0:a')) != (r['picture_md5'], r['sound_md5']):
        raise SystemExit('::error::The downloaded video is not the one that was approved; nothing was posted.')
    # Posted by hand already? Look at the newest posts on the account.
    for caption, when in recent_captions():
        if caption.strip().startswith(r['hook']):
            print(f'::warning::"{r["story"]}" is already on Instagram (posted {when}), so it was not posted again.')
            output(ok='false'); return
    print(f'Approved video confirmed: {r["story"]}.')
    output(ok='true')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'due'
    if cmd == 'wait': wait()
    elif cmd == 'check': check(os.environ['RUN_ID'])
    else:
        r = due()
        output(run_id=r['run_id'] if r else '')
        if r: print(f"Due now: {r['story']} (run {r['run_id']}).")
