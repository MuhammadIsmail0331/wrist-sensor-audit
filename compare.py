"""Compare paired sensor ablations, using participants as the sampling unit."""
import argparse
import csv
import math
import random
from collections import defaultdict
from statistics import mean

def evaluate(rows, seed=42, draws=2000):
    by_user = defaultdict(dict)
    for r in rows:
        key = r['window'].strip()
        user = r['participant'].strip()
        if not key or not user or key in by_user[user]:
            raise ValueError("Missing ID or duplicate participant/window")
        truth, motion, fused, masked = [r[k].strip() for k in ('truth','motion','fused','masked')]
        if not all((truth, motion, fused, masked)):
            raise ValueError("Incomplete paired prediction")
        seconds = float(r['seconds'])
        if not math.isfinite(seconds) or seconds <= 0:
            raise ValueError("Each window needs positive finite duration")
        by_user[user][key] = (seconds, truth, motion, fused, masked)
    if len(by_user) < 2:
        raise ValueError("Provide at least two held-out participants")
    results = []
    for person, windows in sorted(by_user.items()):
        bg = sum(w[0] for w in windows.values() if w[1]=='rest')
        active = sum(w[1]!='rest' for w in windows.values())
        if not bg or not active:
            raise ValueError("Need rest and gesture windows for each participant")
        metrics = []
        for j in (2,3,4):
            accuracy = mean(w[j]==w[1] for w in windows.values())
            misses = sum(w[1]!='rest' and w[j]=='rest' for w in windows.values())
            false = sum(w[1]=='rest' and w[j]!='rest' for w in windows.values())
            metrics.append((accuracy*100,100*misses/active,3600*false/bg))
        results.append((person,*metrics))
    loss = [f[0]-m[0] for _,_,f,m in results]
    rng = random.Random(seed)
    interval = sorted(mean(rng.choices(loss,k=len(loss))) for _ in range(draws))
    return results,(mean(loss),interval[int(.025*draws)],interval[int(.975*draws)])

def demo():
    # Fixed artificial predictions for a software check only.
    rng = random.Random(17)
    for u in range(12):
        for i in range(600):
            y = 'rest' if i%3 else rng.choice(['left','right'])
            z = rng.random()
            def pred(p):
                return y if z>=p else ('left' if y=='rest' else 'rest')
            p = .01 if y=='rest' else .08+.02*u
            yield dict(participant=str(u+1).zfill(2),window=str(i),seconds=1,
                       truth=y,motion=pred(p),fused=pred(.6*p),masked=pred((.6+u/20)*p))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('csv_file',nargs='?')
    args=ap.parse_args()
    if args.csv_file:
        with open(args.csv_file,encoding='utf-8-sig',newline='') as f:
            results,stats=evaluate(csv.DictReader(f))
    else:
        print('SYNTHETIC DEMO ONLY')
        results,stats=evaluate(demo())
    print('Participant   motion%   fused%   masked%   fused-minus-masked (pp)')
    for u,a,b,c in results:
        print(f'{u:12} {a[0]:8.2f} {b[0]:8.2f} {c[0]:9.2f} {b[0]-c[0]:10.2f}')
    print('Mean paired loss %.2f pp (participant bootstrap 95%% interval %.2f to %.2f)'%stats)
    for j,k in enumerate(['motion','fused','masked'],1):
        print('%s: %.2f%% missed gestures, %.2f false positive windows/rest hour'%
              (k,mean(r[j][1] for r in results),mean(r[j][2] for r in results)))

