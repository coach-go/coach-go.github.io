/* Coach : marche sans réseau. La dernière version d'abord, la copie gardée si ça ne répond pas en 2,5 s */
const V='coach-1',F=['./','./manifest.webmanifest','./icone-192.png','./icone-180.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(V).then(c=>c.addAll(F.map(u=>new Request(u,{cache:'reload'})))))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('coach-')&&n!==V).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  const q=e.request,u=new URL(q.url);if(q.method!=='GET'||u.origin!==location.origin)return;
  const net=fetch(q.mode==='navigate'?new Request(q.url,{cache:'no-cache'}):q).then(r=>{if(r.ok){const k=r.clone();e.waitUntil(caches.open(V).then(c=>c.put(u.pathname,k)))}return r});
  net.catch(()=>{});
  const garde=()=>caches.open(V).then(async c=>await c.match(u.pathname)||(q.mode==='navigate'?c.match('./'):undefined));
  e.respondWith(Promise.race([net,new Promise((_,n)=>setTimeout(n,2500))]).catch(()=>garde().then(h=>h||net)));
});

/* Notifications : le texte se choisit ici, sur le téléphone. Rien de personnel ne passe par le robot. */
const lire=()=>new Promise(ok=>{const q=indexedDB.open('coach-notif',1);q.onupgradeneeded=()=>q.result.createObjectStore('k');q.onerror=()=>ok(null);
  q.onsuccess=()=>{const db=q.result,r=db.transaction('k').objectStore('k').get('etat');r.onsuccess=()=>{db.close();ok(r.result||null)};r.onerror=()=>{db.close();ok(null)}}});
function texte(e){
  const d=new Date(),auj=[d.getDate(),d.getMonth()+1].map(n=>String(n).padStart(2,'0')).join('/')+'/'+d.getFullYear();
  if(!e)return ['C’est l’heure','Ta séance t’attend.'];
  if(e.fait===auj)return ['Déjà fait','Ta séance du jour est terminée. Bravo.'];
  const s=e.jours[d.getDay()];
  return s?[s,'Ta séance t’attend. Une répétition de plus que la dernière fois.']:['Repos','Récup active : marche ou vélo.'];
}
// Une notification s’affiche toujours, même si la lecture échoue : l’iPhone l’exige.
const montre=()=>lire().catch(()=>null).then(e=>{let t;try{t=texte(e)}catch(x){t=texte(null)}
  return self.registration.showNotification(t[0],{body:t[1],icon:'./icone-192.png',tag:'coach'})});
self.addEventListener('push',e=>e.waitUntil(montre()));
self.addEventListener('message',e=>{if(e.data==='essai')e.waitUntil(montre())});
self.addEventListener('notificationclick',e=>{e.notification.close();
  e.waitUntil(self.clients.matchAll({type:'window',includeUncontrolled:true}).then(l=>l.length?l[0].focus():self.clients.openWindow('./')))});
self.addEventListener('pushsubscriptionchange',e=>e.waitUntil(self.registration.showNotification('Notifications à refaire',{body:'Ouvre Coach et recopie ton code.',tag:'coach'})));
