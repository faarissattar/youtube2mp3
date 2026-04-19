#!/opt/homebrew/bin/python3
import sys, json, struct, subprocess, os, shutil

os.environ['PATH'] = '/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:' + os.environ.get('PATH', '')

import aubio
import numpy as np
import librosa

FFMPEG = '/opt/homebrew/bin/ffmpeg'

# Krumhansl-Schmuckler key profiles
_KS_MAJOR = np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88])
_KS_MINOR = np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
_NOTE_NAMES = ['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B']

def _detect_key(samples, sr):
    chroma = librosa.feature.chroma_cqt(y=samples, sr=sr, bins_per_octave=36)
    mean_chroma = chroma.mean(axis=1)
    best_score, best_key = -np.inf, 'Unknown'
    for i in range(12):
        major_score = np.corrcoef(np.roll(_KS_MAJOR, i), mean_chroma)[0,1]
        minor_score = np.corrcoef(np.roll(_KS_MINOR, i), mean_chroma)[0,1]
        if major_score > best_score:
            best_score, best_key = major_score, _NOTE_NAMES[i]
        if minor_score > best_score:
            best_score, best_key = minor_score, _NOTE_NAMES[i] + 'm'
    return best_key

def analyze(path):
    proc = subprocess.run(
        [FFMPEG, '-i', path, '-f', 'f32le', '-ar', '44100', '-ac', '1', '-t', '60', '-'],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=30
    )
    samples = np.frombuffer(proc.stdout, dtype=np.float32)
    hop = 512
    detector = aubio.tempo("default", 1024, hop, 44100)
    for i in range(0, len(samples) - hop, hop):
        detector(samples[i:i+hop])
    bpm = int(round(detector.get_bpm()))
    key = _detect_key(samples, 44100)
    return bpm, key

def read_msg():
    raw = sys.stdin.buffer.read(4)
    if not raw:
        sys.exit(0)
    n = struct.unpack('@I', raw)[0]
    return json.loads(sys.stdin.buffer.read(n).decode())

def send_msg(obj):
    data = json.dumps(obj).encode()
    sys.stdout.buffer.write(struct.pack('@I', len(data)) + data)
    sys.stdout.buffer.flush()

msg = read_msg()
url = msg.get('url', '')
out_dir = os.path.expanduser('~/Desktop/Beats')
os.makedirs(out_dir, exist_ok=True)

ytdlp = shutil.which('yt-dlp') or '/opt/homebrew/bin/yt-dlp'
env = os.environ.copy()
env['PATH'] = '/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:' + env.get('PATH', '')

final_path = None
last_pct = -1

try:
    process = subprocess.Popen([
        ytdlp,
        '-x', '--audio-format', 'mp3', '--audio-quality', '0',
        '--ffmpeg-location', '/opt/homebrew/bin/ffmpeg',
        '--cookies-from-browser', 'chrome',
        '--newline',
        '-o', os.path.join(out_dir, '%(title)s.%(ext)s'),
        url
    ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1, env=env)

    for line in process.stdout:
        line = line.strip()
        if '[download]' in line and '%' in line:
            try:
                pct = int(float(line.split('%')[0].split()[-1]))
                if pct != last_pct:
                    send_msg({'progress': pct})
                    last_pct = pct
            except Exception:
                pass
        if 'Destination:' in line:
            final_path = line.split('Destination:')[-1].strip()

    process.wait()

    if process.returncode == 0 and final_path and os.path.exists(final_path):
        try:
            bpm, key = analyze(final_path)
            base, ext = os.path.splitext(final_path)
            new_path = f"{base} [{bpm}bpm {key}]{ext}"
            os.rename(final_path, new_path)
            final_path = new_path
        except Exception:
            pass
        subprocess.run(['open', '-R', final_path])
        subprocess.run(['osascript',
            '-e', 'tell application "System Events"',
            '-e', 'set frontmost of process "Finder" to true',
            '-e', 'end tell'
        ])
        send_msg({'ok': True, 'filename': os.path.basename(final_path)})
    elif process.returncode == 0:
        subprocess.run(['open', out_dir])
        subprocess.run(['osascript', '-e', 'tell application "Finder" to activate'])
        send_msg({'ok': True, 'filename': 'Done'})
    else:
        send_msg({'ok': False, 'error': 'yt-dlp failed'})

except FileNotFoundError:
    send_msg({'ok': False, 'error': 'yt-dlp not found — run: brew install yt-dlp'})
except subprocess.TimeoutExpired:
    send_msg({'ok': False, 'error': 'Download timed out'})
except Exception as e:
    send_msg({'ok': False, 'error': str(e)})
