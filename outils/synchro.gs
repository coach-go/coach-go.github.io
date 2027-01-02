/**
 * La synchro de Coach (Google Apps Script, gratuit).
 * Range les séances dans un fichier de ton Drive, pour que ton iPhone et ton ordinateur
 * aient la même chose. Rien de personnel n'est écrit dans ce script.
 *
 * Mise en route : coller ce fichier dans un nouveau projet sur script.google.com,
 * lancer « autoriser » une fois, puis Déployer > Nouveau déploiement > Application Web,
 * « Exécuter en tant que : Moi », « Qui a accès : Tout le monde ».
 * L'adresse obtenue se colle dans Coach. Elle est secrète : ne la partage pas.
 * Le premier appareil relié pose la clé ; sans elle, le script ne répond rien.
 */
const NOM = 'coach-synchro';

// À lancer une fois : Google demande alors l'accès au Drive.
function autoriser() {
  DriveApp.getRootFolder().getName();
  console.log('C’est autorisé. Tu peux déployer.');
}

// Si tu as perdu le code : lance cette fonction, puis relie à nouveau tes appareils.
function oublier() {
  PropertiesService.getScriptProperties().deleteProperty('CLE');
  console.log('Clé oubliée. Relie à nouveau ton iPhone en premier.');
}

function doPost(e) {
  const verrou = LockService.getScriptLock();
  verrou.waitLock(20000);
  try {
    return reponse(traite(JSON.parse(e.postData.contents)));
  } catch (x) {
    return reponse({ ok: false, erreur: 'panne' });
  } finally {
    verrou.releaseLock();
  }
}

function reponse(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

function empreinte(t) {
  return Utilities.base64Encode(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, t));
}

function traite(q) {
  const p = PropertiesService.getScriptProperties();
  if (!q.cle || String(q.cle).length < 40) return { ok: false, erreur: 'cle' };
  if (!p.getProperty('CLE')) p.setProperty('CLE', empreinte(q.cle));
  if (p.getProperty('CLE') !== empreinte(q.cle)) return { ok: false, erreur: 'cle' };

  const id = p.getProperty('FICHIER');
  const fichier = id ? DriveApp.getFileById(id) : null;
  if (fichier && fichier.isTrashed()) return { ok: false, erreur: 'corbeille' };
  const coffre = fichier ? JSON.parse(fichier.getBlob().getDataAsString()) : { id: Utilities.getUuid(), version: 0, donnees: {} };
  const etat = { ok: true, id: coffre.id, version: coffre.version, donnees: coffre.donnees };

  if (q.action !== 'ecrire') return etat;
  // un autre appareil a écrit entre-temps : on renvoie son contenu, l'appli mélange et réessaie
  if (q.version !== coffre.version) { etat.ok = false; etat.conflit = true; return etat; }
  if (!q.donnees || typeof q.donnees !== 'object') return { ok: false, erreur: 'vide' };

  const texte = JSON.stringify({ id: coffre.id, version: coffre.version + 1, donnees: q.donnees });
  if (fichier) {
    garde(p, fichier);
    fichier.setContent(texte);
  } else {
    p.setProperty('FICHIER', DriveApp.createFile(NOM + '.json', texte, 'application/json').getId());
  }
  return { ok: true, id: coffre.id, version: coffre.version + 1 };
}

// Une copie de secours par jour, les 14 dernières restent dans le Drive.
function garde(p, fichier) {
  const jour = Utilities.formatDate(new Date(), 'Europe/Paris', 'yyyy-MM-dd');
  if (p.getProperty('COPIE') === jour) return;
  const copies = JSON.parse(p.getProperty('COPIES') || '[]');
  copies.push(fichier.makeCopy(NOM + ' ' + jour + '.json').getId());
  while (copies.length > 14) {
    try { DriveApp.getFileById(copies.shift()).setTrashed(true); } catch (x) {}
  }
  p.setProperty('COPIES', JSON.stringify(copies));
  p.setProperty('COPIE', jour);
}
