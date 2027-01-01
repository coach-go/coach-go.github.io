/**
 * Le réveil des notifications de Coach (Google Apps Script, gratuit).
 * Toutes les 10 minutes, sauf la nuit, il demande à GitHub de lancer le robot.
 * Le jeton GitHub se met dans « Paramètres du projet > Propriétés du script »,
 * sous le nom JETON. Jamais dans ce fichier.
 */
const ADRESSE = 'https://api.github.com/repos/coach-go/coach-go.github.io/actions/workflows/notif.yml/dispatches';

// À lancer une seule fois : met le réveil en route.
function installer() {
  ScriptApp.getProjectTriggers().forEach(function (t) { ScriptApp.deleteTrigger(t); });
  ScriptApp.newTrigger('reveil').timeBased().everyMinutes(10).create();
  lancer(false);
  console.log('Réveil en route.');
}

// Envoie une notification tout de suite, pour vérifier toute la chaîne.
function essayer() {
  lancer(true);
  console.log('Demandé. La notification arrive en une à deux minutes.');
}

// Appelé toutes les 10 minutes. La nuit (23 h à 5 h, heure de Paris), rien.
function reveil() {
  const heure = Number(Utilities.formatDate(new Date(), 'Europe/Paris', 'H'));
  if (heure >= 5 && heure < 23) lancer(false);
}

function lancer(essai) {
  const jeton = PropertiesService.getScriptProperties().getProperty('JETON');
  if (!jeton) throw new Error('Ajoute la propriété JETON dans les paramètres du projet.');
  const r = UrlFetchApp.fetch(ADRESSE, {
    method: 'post',
    contentType: 'application/json',
    headers: { Authorization: 'Bearer ' + jeton.trim(), Accept: 'application/vnd.github+json' },
    payload: JSON.stringify({ ref: 'main', inputs: { essai: String(essai) } }),
    muteHttpExceptions: true,
  });
  const code = r.getResponseCode();
  if (code >= 300) throw new Error('GitHub a refusé (code ' + code + '). Vérifie le jeton.');
}
