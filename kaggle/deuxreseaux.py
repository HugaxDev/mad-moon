# Second joueur, depuis un autre réseau : rejoint une salle, joue 3 minutes, mesure ce qu'il reçoit.
import json, time, threading, subprocess, sys, math
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'websocket-client']); import websocket
CODE = globals()['CODE']; T0 = time.time(); ST = dict(photos=0, ecarts=[], pings=[], evs={}, erreurs=[], go=0, fin=None); moi = [0]; pos = {}; lot = threading.Lock(); der = [0]
def msg(ws, m):
    d = json.loads(m); k = d.get('k')
    if k == 'p':
        t = time.time(); ST['photos'] += 1
        if der[0]: ST['ecarts'].append(t - der[0])
        der[0] = t; u = d['p']['u']
        for i in range(0, len(u), 6): pos.setdefault(u[i], []).append((round(d['p']['t'], 1), u[i + 1] / 100, u[i + 2] / 100))
        for e in d.get('e') or []: ST['evs'][e['e']] = ST['evs'].get(e['e'], 0) + 1
    elif k == 'pong': ST['pings'].append(time.time() * 1000 - d['t'])
    elif k == 'go': ST['go'] = round(time.time() - T0, 1); moi[0] = d.get('moi'); print('partie lancée, je suis', moi[0], flush=True)
    elif k == 'salon': print('salon', [(j['nom'], j['mage'], j['eq'], j['p'], j['la']) for j in d['j']], flush=True)
    elif k == 'non': print('refus', d, flush=True)
def ouvre(ws): ws.send(json.dumps(['entre', 'Nice', 'ondine', 'kaggle-test-reseau', 0]))
ws = websocket.WebSocketApp('wss://madmoon.hugax.fr/api/salle/' + CODE, on_open=ouvre, on_message=msg, on_error=lambda w, e: ST['erreurs'].append(str(e)[:200])); threading.Thread(target=ws.run_forever, daemon=True).start()
def env(a):
    try: ws.send(json.dumps(a))
    except Exception as e: ST['erreurs'].append(str(e)[:100])
while time.time() - T0 < 420:
    time.sleep(.1); t = time.time() - T0
    if int(t * 10) % 20 == 0: env(['p', int(time.time() * 1000)])
    if ST['go']:
        q = t - ST['go']; a = q * .5; env(['c', round(math.cos(a), 2), round(math.sin(a), 2), 1, None, 0, None])
        if int(q * 10) % 50 == 0: env(['l', 'ABC'[int(q / 5) % 3], 0, 0])
        if q > 150: break
env(['sort']); time.sleep(1); E = sorted(ST['ecarts']); P = sorted(ST['pings']); n = len(E)
print('RESULTAT', json.dumps(dict(photos=ST['photos'], ecart_median=round(E[n // 2] * 1000) if n else None, ecart_99=round(E[int(n * .99)] * 1000) if n else None, ecart_max=round(E[-1] * 1000) if n else None, ping_median=round(P[len(P) // 2]) if P else None, ping_max=round(P[-1]) if P else None, evs=ST['evs'], erreurs=ST['erreurs'][:5], moi=moi[0], heros={k: [v[0], v[len(v) // 2], v[-1]] for k, v in pos.items() if len(v) > n * .9})), flush=True)
