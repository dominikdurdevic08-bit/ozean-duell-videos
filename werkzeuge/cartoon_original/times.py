import json, sys
c = json.load(open(f'ep/{sys.argv[1]}/captions.json')); T, C = c['T'], c['cue']
fl = C['h2'] + (.9 if json.load(open(f'ep/{sys.argv[1]}/ep.json'))['fight'][2]['type'] == 'roll' else 0)
ts = [.6, T['r1'] + 1.5, C['r0_0'] + .6, T['r2'] - .8, T['r2'] + 1.5, C['r1_0'] + .6, T['r3'] - .5, T['r3'] + 1.2, C['r2_0'] + .6, T['fight'] - .4, C['h0'] + .1, C['h1'] + .25, C['h2'] + .1, fl + .35, C['fact'] + .6]
print(' '.join(f'{x:.2f}' for x in ts))
