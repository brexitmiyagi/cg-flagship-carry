# The two price charts: CG against its 50- and 200-day averages, and CG against an
# equal-weight peer average. Daily closes are from Seeking Alpha's historical prices; the
# CSVs hold the weekly (Friday) points the charts use, plus December 2.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
t = list(csv.DictReader(open(os.path.join(D, 'cg_technicals_weekly_2026_12_02.csv'))))
last = t[-1]
print(f"2 Dec: close ${float(last['CG close']):.2f}, 50-day ${float(last['50-day average']):.2f}, 200-day ${float(last['200-day average']):.2f}")
since = [r for r in t if r['Date'] >= '2026-02-13']
print('Friday closes at or above the 200-day since 13 Feb:', sum(float(r['CG close']) >= float(r['200-day average']) for r in since))
x = [r for r in t if float(r['50-day average']) < float(r['200-day average'])]
print('first weekly point with the 50-day under the 200-day:', x[0]['Date'], '(daily cross on 2026-03-12)')
autumn = [r for r in t if r['Date'] >= '2026-09-01']
lows = sorted(autumn, key=lambda r: float(r['CG close']))[:2]
print('two lowest Friday closes since September:', ', '.join(f"${float(r['CG close']):.2f} on {r['Date']}" for r in lows))
back = [r for r in t if r['Date'] >= '2026-11-01' and float(r['CG close']) > float(r['50-day average'])]
print('first Friday back above the 50-day in November:', back[0]['Date'])
p = list(csv.DictReader(open(os.path.join(D, 'cg_vs_peers_weekly_2026.csv'))))
print(f"2 Dec indexed: CG {p[-1]['CG indexed']}, peer average {p[-1]['Peer average indexed']}")
ahead = [r['Date'] for r in p if float(r['CG indexed']) >= float(r['Peer average indexed'])]
print('last week CG at or above the peer average:', ahead[-1])
jul = [r for r in p if r['Date'] == '2026-07-31'][0]
print(f"gap at 31 Jul: {float(jul['Peer average indexed']) - float(jul['CG indexed']):.1f} points; at 2 Dec: {float(p[-1]['Peer average indexed']) - float(p[-1]['CG indexed']):.1f}")
