// Pour les essais : fait tourner outils/synchro.gs ici, avec un faux Drive. Lit une requête par ligne.
import { readFileSync } from 'node:fs';
import { createHash, randomUUID } from 'node:crypto';
import { createInterface } from 'node:readline';
const props = new Map(), fichiers = new Map();
const fichier = (id) => ({ getId: () => id, isTrashed: () => fichiers.get(id).jete, setTrashed: (v) => { fichiers.get(id).jete = v; },
  getBlob: () => ({ getDataAsString: () => fichiers.get(id).texte }), setContent: (t) => { fichiers.get(id).texte = t; },
  makeCopy: () => cree(fichiers.get(id).texte) });
const cree = (texte) => { const id = randomUUID(); fichiers.set(id, { texte, jete: false }); return fichier(id); };
const g = {
  PropertiesService: { getScriptProperties: () => ({ getProperty: (k) => props.get(k) ?? null, setProperty: (k, v) => props.set(k, v), deleteProperty: (k) => props.delete(k) }) },
  DriveApp: { getFileById: fichier, createFile: (n, t) => cree(t), getRootFolder: () => ({ getName: () => '' }) },
  LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) },
  Utilities: { getUuid: randomUUID, DigestAlgorithm: { SHA_256: 1 }, computeDigest: (a, t) => createHash('sha256').update(t).digest(),
    base64Encode: (b) => b.toString('base64'), formatDate: () => new Date().toISOString().slice(0, 10) },
  ContentService: { MimeType: { JSON: 'json' }, createTextOutput: (t) => ({ setMimeType: () => t }) },
};
const code = readFileSync(new URL('./synchro.gs', import.meta.url), 'utf8');
const doPost = new Function(...Object.keys(g), code + '; return doPost;')(...Object.values(g));
createInterface({ input: process.stdin }).on('line', (l) => console.log(doPost({ postData: { contents: l } })));
