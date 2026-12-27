"""Essai complet du coach. Lancer depuis la racine du dépôt : python3 outils/test.py
Joue une vraie séance sur deux tailles de téléphone, vérifie le journal, la copie, le hors ligne.
Les captures vont dans /tmp/coach-essai : toujours les regarder."""
import functools, http.server, os, pathlib, threading
from playwright.sync_api import sync_playwright
RACINE = pathlib.Path(__file__).resolve().parent.parent
SORTIE = pathlib.Path('/tmp/coach-essai'); SORTIE.mkdir(exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(RACINE)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://localhost:{srv.server_port}/'
JOURNAL = 'Date\tSéance\tExercice\n' + '\n'.join(f'{j:02d}/12/2026\tLundi PUSH force\tPompes classiques\t{8+i}\t{8+i}\t{7+i}\t{6+i}\t{29+4*i}\t7\t7\t' for i, j in enumerate((7, 14, 21)))
fautes = []
def verifie(ok, quoi):
    print('ok   ' if ok else 'FAUTE', quoi)
    if not ok: fautes.append(quoi)
with sync_playwright() as p:
    nav = p.chromium.launch()
    for (w, h) in ((393, 852), (375, 620)):
        c = nav.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, has_touch=True, locale='fr-FR', timezone_id='Europe/Paris')
        g = c.new_page(); err = []
        g.on('pageerror', lambda e: err.append(str(e)))
        g.goto(URL); g.wait_for_timeout(2300)
        def a(x): g.click(f'[data-act="{x}"]'); g.wait_for_timeout(480)
        def photo(n):
            g.screenshot(path=str(SORTIE / f'{h}-{n}.png'))
            verifie(g.evaluate('document.documentElement.scrollWidth<=innerWidth'), f'{h} {n} : rien ne dépasse en largeur')
        a('pick:Lundi'); photo('1-accueil'); a('liste'); photo('2-liste'); a('liste')
        a('start:Lundi'); photo('3-serie'); a('plus'); a('ok'); photo('4-repos'); a('go')
        a('hurt'); photo('5-stop'); a('unhurt'); a('ok'); a('go'); a('finish'); a('feel:7'); a('sleep:7.5'); photo('6-fin'); a('save'); photo('7-bravo')
        j = g.evaluate("JSON.parse(localStorage.getItem('coach-journal'))")
        verifie(len(j) == 1 and j[0][3:5] == ['9', '8'] and j[0][7] == '17', f'{h} : la séance est dans le journal')
        a('home'); a('tab:week'); photo('8-semaine'); a('tab:stats'); a('tab:cal')
        g.set_input_files('#imp', {'name': 'j.txt', 'mimeType': 'text/plain', 'buffer': JOURNAL.encode()}); g.wait_for_timeout(400)
        verifie(g.evaluate("JSON.parse(localStorage.getItem('coach-journal')).length") == 4, f'{h} : une copie se remet sans doublon ni perte')
        photo('9-regularite'); a('tab:stats'); photo('10-progres'); a('tab:prot'); a('food:40'); a('food:25'); g.wait_for_timeout(600); photo('11-proteines'); a('tab:home'); a('pick:Dimanche'); photo('12-dimanche')
        g.evaluate('navigator.serviceWorker.ready.then(()=>1)'); g.wait_for_timeout(600); c.set_offline(True); g.reload(); g.wait_for_timeout(2600)
        verifie(g.title() == 'Coach' and g.evaluate("JSON.parse(localStorage.getItem('coach-journal')).length") == 4, f'{h} : marche sans réseau, rien n’est perdu')
        verifie(not err, f'{h} : aucune erreur {err[:2]}'); c.close()
print('\n' + (f'{len(fautes)} FAUTE(S)' if fautes else 'Tout est bon.'), '· captures dans', SORTIE)
raise SystemExit(bool(fautes))
