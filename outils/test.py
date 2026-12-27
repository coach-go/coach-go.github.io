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
        a('start:Lundi'); photo('2b-echauffement'); verifie(g.evaluate("S.view==='chaud'"), f'{h} : la séance commence par l’échauffement'); a('sortie'); photo('3-serie'); a('plus'); a('ok'); photo('4-repos'); a('go')
        a('hurt'); photo('5-stop'); a('unhurt'); a('ok'); a('go'); a('finish'); verifie(g.evaluate("S.view==='froid'"), f'{h} : les étirements avant le bilan'); photo('5b-etirements'); a('chrono'); g.wait_for_timeout(5300+30000+5200); verifie(g.evaluate('tenue!==null&&S.run.pas===0'), f'{h} : second côté lancé tout seul'); g.wait_for_timeout(30000); verifie(g.evaluate('tenue!==null&&S.run.pas===1'), f'{h} : mouvement suivant lancé tout seul'); a('hurt'); photo('5c-stop-etirement'); a('saute'); verifie(g.evaluate('S.run.pas===2&&!S.run.hurt'), f'{h} : J’ai mal saute le mouvement'); a('sortie'); a('feel:7'); a('sleep:7.5'); photo('6-fin'); a('save'); photo('7-bravo')
        j = g.evaluate("JSON.parse(localStorage.getItem('coach-journal'))")
        verifie(len(j) == 1 and j[0][3:5] == ['9', '8'] and j[0][7] == '17', f'{h} : la séance est dans le journal')
        a('home'); a('tab:week'); photo('8-semaine'); a('tab:stats'); a('tab:cal')
        g.set_input_files('#imp', {'name': 'j.txt', 'mimeType': 'text/plain', 'buffer': JOURNAL.encode()}); g.wait_for_timeout(400)
        verifie(g.evaluate("JSON.parse(localStorage.getItem('coach-journal')).length") == 4, f'{h} : une copie se remet sans doublon ni perte')
        photo('9-regularite'); a('tab:stats'); photo('10-progres'); a('tab:prot'); a('food:40'); a('food:25'); g.wait_for_timeout(600); photo('11-proteines'); a('tab:home'); a('pick:Dimanche'); photo('12-dimanche')
        j4 = g.evaluate("JSON.parse(localStorage.getItem('coach-journal'))")
        # douleur, séance écourtée, rappel de copie, chrono de tenue
        ligne = lambda d, sets, note: [d, 'Lundi PUSH force', 'Pompes classiques', *sets, '0', '7', '7', note]
        but = "r=>{ecrit(r);const x=goals('Lundi',PROGRAM.Lundi.ex[0]);return x.g}"
        normale = ligne('14/12/2026', ['10', '10', '9', '9'], '')
        for sets in (['6', '', '', ''], ['', '', '', '']):
            verifie(g.evaluate(but, [normale, ligne('21/12/2026', sets, 'Arrêté : douleur')]) == [10, 10, 9, 9], f'{h} : après douleur, on reprend sans rien ajouter')
        verifie(g.evaluate(but, [ligne('21/12/2026', ['10', '10', '9', '9'], 'Douleur : Genou')]) == [10, 10, 9, 9], f'{h} : douleur au bilan, rien en plus')
        verifie(g.evaluate(but, [normale]) == [10, 10, 10, 9], f'{h} : sinon une répétition de plus')
        g.evaluate("r=>{ecrit(r);S={view:'stats',run:null};picked=null;draw()}", [ligne('07/12/2026', ['8', '8', '7', '7'], ''), normale, ligne('21/12/2026', ['9', '', '', ''], '')]); g.wait_for_timeout(500)
        verifie('de plus depuis le début' in g.inner_text('#app'), f'{h} : une séance écourtée n’est pas un recul'); photo('13-progres-ecourtee')
        g.evaluate("localStorage.removeItem('coach-copie');S={view:'saved',run:null};draw()"); g.wait_for_timeout(500); photo('14-rappel-copie')
        verifie(g.locator('[data-act="sors"]').count() == 1, f'{h} : rappel de copie')
        g.evaluate("localStorage.setItem('coach-copie',iso(new Date()));draw()")
        verifie(g.locator('[data-act="sors"]').count() == 0, f'{h} : pas de rappel après une copie')
        g.evaluate("S={view:'home',run:null};start('Lundi');S.view='set';S.run.i=5;S.run.items[5].val=5;draw()"); g.wait_for_timeout(500); photo('15-planche')
        a('chrono'); photo('16-place-toi'); g.wait_for_timeout(5200); photo('17-tiens'); g.wait_for_timeout(5000)
        verifie(g.evaluate('tenue===null&&cur().val===5&&son&&son.state==="running"'), f'{h} : le chrono de planche va au bout, son prêt')
        g.evaluate("cur().val=30;draw()"); a('chrono'); g.wait_for_timeout(7000); a('lache')
        verifie(g.evaluate('tenue===null&&cur().val>=2&&cur().val<=4'), f'{h} : arrêt avant la fin, on garde le temps tenu')
        a('chrono'); a('hurt')
        verifie(g.evaluate('tenue===null&&S.run.hurt'), f'{h} : J’ai mal coupe le chrono')
        g.evaluate("S={view:'home',run:null};keep();draw()")
        verifie(g.evaluate("[...Object.values(PROGRAM).flatMap(p=>p.ex.map(e=>e.n)),...PAS.chaud.map(x=>x[0]),...PAS.froid.map(x=>x[0])].every(n=>FICHES[n]&&FICHES[n].length===4)"), f'{h} : chaque mouvement a sa fiche')
        g.evaluate("start('Lundi')"); g.wait_for_timeout(500); g.locator('[data-act^="fiche:"]').click(); g.wait_for_timeout(500); photo('18-fiche-echauffement'); a('ferme')
        g.evaluate("sortie()"); g.evaluate("draw()"); g.wait_for_timeout(500); photo('19-serie-lien'); g.locator('[data-act^="fiche:"]').click(); g.wait_for_timeout(500); photo('20-fiche'); a('ferme')
        verifie(g.evaluate("S.view==='set'&&!fiche"), f'{h} : on revient à la série')
        g.evaluate("S={view:'week',run:null};openDay='Mercredi';draw()"); g.wait_for_timeout(500); photo('21-semaine-liste'); g.locator('[data-act="fiche:Rowing serviette (porte fermée à clé)"]').click(); g.wait_for_timeout(500); photo('22-fiche-longue'); a('ferme')
        g.evaluate("S={view:'home',run:null};keep();draw()")
        g.evaluate("r=>ecrit(r)", j4)
        # une séance en cours survit au rechargement (bouton vert)
        g.evaluate("S={view:'home',run:null};start('Lundi');sortie();draw()"); a('ok')
        g.reload(); g.wait_for_timeout(2300)
        verifie(g.evaluate("!!S.run&&S.run.items[0].done.length===1&&S.view==='home'"), f'{h} : la séance en cours survit au rechargement')
        a('resume'); verifie(g.evaluate("S.view==='rest'"), f'{h} : on la reprend où elle était')
        g.evaluate("S={view:'home',run:null};keep();draw()")
        # le bouton vert : absent pendant une séance, présent quand la version en ligne a changé
        neuf = (RACINE / 'index.html').read_text().replace('name="version" content="', 'name="version" content="9')
        c2 = nav.new_context(viewport={'width': w, 'height': h}, service_workers='block'); v = c2.new_page(); v.goto(URL); v.wait_for_timeout(2300)
        v.route(URL, lambda route: route.fulfill(body=neuf, content_type='text/html'))
        v.evaluate("start('Lundi')"); v.wait_for_timeout(2500)
        verifie(v.locator('.maj').count() == 0, f'{h} : pas de bouton vert pendant une séance')
        v.evaluate("S={view:'home',run:null};keep();draw();document.dispatchEvent(new Event('visibilitychange'))"); v.wait_for_timeout(700)
        verifie(v.locator('.maj').count() == 1, f'{h} : bouton vert quand une nouvelle version est en ligne')
        v.screenshot(path=str(SORTIE / f'{h}-23-bouton-vert.png'))
        v.click('[data-act="pick:Lundi"]'); v.click('[data-act="start:Lundi"]')
        verifie(v.locator('.maj').count() == 0, f'{h} : le bouton vert disparaît au lancement'); c2.close()
        # les chronos ne sautent pas : cadre fixe et aucune animation d'une seconde à l'autre
        suivi = """(sel)=>new Promise(fin=>{const vus=new Set(),anim=new Set();let k=0;const t=setInterval(()=>{const v=document.querySelector(sel+' svg');vus.add(v.getAttribute('viewBox'));v.getAnimations().forEach(a=>anim.add(a.animationName));if(++k>60){clearInterval(t);fin([vus.size,anim.size])}},50)})"""
        g.evaluate("S={view:'home',run:null};start('Lundi');sortie();draw()"); a('ok')
        g.evaluate("S.run.rest=Date.now()+72000;S.run.restAll=90000"); g.wait_for_timeout(1200)
        r1 = g.evaluate(suivi, '.hor'); verifie(r1 == [1, 0], f'{h} : le repos ne saute pas {r1}'); photo('24-repos-fixe')
        g.evaluate("S.view='set';S.run.i=5;S.run.items[5].val=30;draw()"); a('chrono'); g.wait_for_timeout(6200)
        r2 = g.evaluate(suivi, '.g'); verifie(r2 == [1, 0], f'{h} : le chrono de planche ne saute pas {r2}'); photo('25-planche-fixe')
        g.evaluate("S={view:'home',run:null};keep();draw()")
        g.evaluate('navigator.serviceWorker.ready.then(()=>1)'); g.wait_for_timeout(600); c.set_offline(True); g.reload(); g.wait_for_timeout(2600)
        verifie(g.title() == 'Coach' and g.evaluate("JSON.parse(localStorage.getItem('coach-journal')).length") == 4, f'{h} : marche sans réseau, rien n’est perdu')
        verifie(not err, f'{h} : aucune erreur {err[:2]}'); c.close()
    # à l'ouverture, l'appli installée se voit d'abord trop courte : le GO doit garder sa taille
    c = nav.new_context(viewport={'width': 393, 'height': 793}, screen={'width': 393, 'height': 852})
    c.add_init_script("Object.defineProperty(navigator,'standalone',{get:()=>true})")
    g = c.new_page(); g.goto(URL); g.wait_for_timeout(200)
    verifie(g.evaluate("document.getElementById('lo').getBoundingClientRect().height") == 852, 'ouverture : le GO a la hauteur de l’écran')
    g.wait_for_timeout(2300)
    verifie(g.evaluate("[document.documentElement,document.querySelector('.v')].every(e=>e.getBoundingClientRect().height>=852)"), 'page trop courte annoncée : l’appli prend quand même tout l’écran')
    g.screenshot(path=str(SORTIE / 'installee.png')); c.close()
print('\n' + (f'{len(fautes)} FAUTE(S)' if fautes else 'Tout est bon.'), '· captures dans', SORTIE)
raise SystemExit(bool(fautes))
