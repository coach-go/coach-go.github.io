// Le robot des notifications de Coach. Le dépôt et ses journaux sont publics :
// on n'affiche JAMAIS le contenu de COACH_NOTIF, ni l'adresse de l'abonnement, ni l'heure choisie.
import { appendFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

export const AVANCE = 12;  // minutes : plus que les 10 entre deux réveils
export const RETARD = 60;  // au-delà, trop tard : on ne dérange pas

export function lis(brut) {
  const t = String(brut || '').trim();
  if (!t.startsWith('COACH1.')) throw new Error('format');
  const c = JSON.parse(Buffer.from(t.slice(7), 'base64').toString('utf8'));
  if (!c.s?.endpoint?.startsWith('https://') || !c.k?.pub || !c.k?.priv
      || !/^\d\d:\d\d$/.test(c.h) || !Array.isArray(c.j)) throw new Error('format');
  return c;
}

export function aParis(d) {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Europe/Paris', year: 'numeric', month: '2-digit', day: '2-digit',
    weekday: 'short', hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23',
  }).formatToParts(d).map(x => [x.type, x.value]));
  return {
    jour: `${p.year}-${p.month}-${p.day}`,
    semaine: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].indexOf(p.weekday) + 1,
    secondes: +p.hour * 3600 + +p.minute * 60 + +p.second,
  };
}

// null : rien à faire maintenant. Sinon le nombre de secondes à attendre.
export function decide(c, maintenant) {
  const n = aParis(maintenant);
  if (!c.j.includes(n.semaine)) return null;
  const [h, m] = c.h.split(':').map(Number);
  const ecart = h * 3600 + m * 60 - n.secondes;
  if (ecart > AVANCE * 60 || ecart < -RETARD * 60) return null;
  return Math.max(0, ecart);
}

const sortie = (cle, v) => process.env.GITHUB_OUTPUT && appendFileSync(process.env.GITHUB_OUTPUT, `${cle}=${v}\n`);

async function envoie(c) {
  const webpush = (await import('web-push')).default;
  try {
    await webpush.sendNotification(c.s, '{}', {
      vapidDetails: { subject: 'https://coach-go.github.io', publicKey: c.k.pub, privateKey: c.k.priv },
      TTL: 4 * 3600, urgency: 'high',
    });
    console.log('Notification envoyée.');
  } catch (e) {
    // Le message d'erreur de web-push contient l'adresse : seul le numéro sort d'ici.
    const code = Number(e?.statusCode) || 0;
    console.log(code === 404 || code === 410
      ? 'Abonnement expiré ou coupé : ouvre Coach et recopie ton code dans COACH_NOTIF.'
      : `Envoi refusé (code ${code || 'réseau'}). Au besoin, recopie ton code dans COACH_NOTIF.`);
    process.exitCode = 1;
  }
}

async function main(quoi) {
  const essai = process.env.ESSAI === 'true';
  if (!process.env.COACH_NOTIF) { console.log('Pas de secret : rien à faire.'); return; }
  let c;
  try { c = lis(process.env.COACH_NOTIF); } catch {
    console.log('COACH_NOTIF illisible : recopie le code depuis Coach.');
    if (essai) process.exitCode = 1;
    return;
  }
  if (quoi === 'envoyer') return envoie(c);
  const attente = essai ? 0 : decide(c, new Date());
  if (quoi === 'quand') {
    sortie('aller', attente === null ? 'non' : 'oui');
    sortie('jour', aParis(new Date()).jour);
    console.log(attente === null ? 'Pas maintenant.' : 'C’est pour maintenant.');
  } else if (quoi === 'attendre' && attente) {
    await new Promise(ok => setTimeout(ok, attente * 1000));
  }
}

if (import.meta.url === pathToFileURL(process.argv[1] || '').href) {
  main(process.argv[2]).catch(() => { console.log('Le robot a buté.'); process.exitCode = 1; });
}
