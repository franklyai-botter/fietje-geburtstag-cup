// --- Ausgaben der Seite: das Neueste vorn, alles andere als Erinnerung ---
// Frank, 30.11.2026: "die Releases sind immer die neue Seite, die anderen bleiben
// als Erinnerung erhalten".
//
// NEUE AUSGABE ANLEGEN (z. B. 16. Geburtstag): oben einen Eintrag ergänzen.
//   id     eindeutiger Name
//   titel  wie er im Menü "Erinnerungen" steht
//   ab     ab diesem Tag (Berliner Zeit) ist die Ausgabe die Startseite
//   start  Seite, mit der die Ausgabe öffnet (data-slide eines Nav-Knopfs)
//   seiten Nav-Knöpfe, die zu dieser Ausgabe gehören (Chat gehört allen)
// Die neueste Ausgabe, deren "ab" erreicht ist, ist die Startseite.
const AUSGABEN = [
    {
        id: 'advent-2026', titel: 'Adventskalender 2026', zeit: 'Dezember 2026', icon: 'fa-gift',
        ab: '2026-11-29', start: 'advent', seiten: ['advent', 'chat']
    },
    {
        id: 'geburtstag-2026', titel: 'Fietjes 15. Geburtstag', zeit: 'Mai 2026', icon: 'fa-cake-candles',
        ab: '2026-05-01', start: 'home', seiten: ['home', 'meaning', 'gallery', 'games', 'chat']
    }
];

function ausgabenHeute() {
    // advent.js kennt das Berliner Datum und den Test-Parameter ?advent=JJJJ-MM-TT
    if (typeof adventToday === 'function') return adventToday();
    return new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Berlin' }).format(new Date());
}

function gestarteteAusgaben(heute = ausgabenHeute()) {
    return AUSGABEN.filter((a) => a.ab <= heute).sort((a, b) => (a.ab < b.ab ? 1 : -1));
}

function aktuelleAusgabe(heute = ausgabenHeute()) {
    return gestarteteAusgaben(heute)[0] || AUSGABEN[AUSGABEN.length - 1];
}

let angezeigteAusgabe = null;

// switchSlide ist eine globale Funktion aus app.js (window.app entsteht erst nach dem Chat-Start).
function wechsleSeite(slideId) {
    if (typeof switchSlide === 'function') switchSlide(slideId);
}

function zeigeAusgabe(ausgabe, seiteWechseln = true) {
    angezeigteAusgabe = ausgabe;
    const aktuell = aktuelleAusgabe();
    document.body.dataset.ausgabe = ausgabe.id;

    // Navigation: nur die Knöpfe der angezeigten Ausgabe
    document.querySelectorAll('#main-nav .nav-btn[data-slide]').forEach((btn) => {
        btn.hidden = !ausgabe.seiten.includes(btn.dataset.slide);
    });

    // Hinweisband, wenn eine Erinnerung offen ist
    const band = document.getElementById('erinnerung-band');
    if (band) {
        const istErinnerung = ausgabe.id !== aktuell.id;
        band.hidden = !istErinnerung;
        if (istErinnerung) {
            band.querySelector('.erinnerung-band-text').textContent = `Erinnerung: ${ausgabe.titel} (${ausgabe.zeit})`;
            band.querySelector('.erinnerung-band-zurueck span').textContent = `Zurück zu: ${aktuell.titel}`;
        }
    }
    schliesseErinnerungsMenue();
    // Mobil: aufgeklapptes Menü schließen (app.js schaltet .open am Nav-Knopf)
    document.getElementById('main-nav')?.classList.remove('open');
    document.getElementById('nav-toggle')?.setAttribute('aria-expanded', 'false');
    if (seiteWechseln) wechsleSeite(ausgabe.start);
}

function schliesseErinnerungsMenue() {
    const menue = document.getElementById('erinnerung-menue');
    const knopf = document.getElementById('btn-erinnerungen');
    if (menue) menue.hidden = true;
    if (knopf) knopf.setAttribute('aria-expanded', 'false');
}

function baueErinnerungen() {
    const nav = document.getElementById('main-nav');
    const gestartet = gestarteteAusgaben();
    if (!nav || gestartet.length < 2) return; // nichts zu erinnern

    // Knopf "Erinnerungen" mit Menü aller Ausgaben
    const huelle = document.createElement('div');
    huelle.className = 'erinnerung-huelle';
    huelle.innerHTML =
        '<button type="button" class="nav-btn erinnerung-knopf" id="btn-erinnerungen" aria-haspopup="true" aria-expanded="false" aria-controls="erinnerung-menue">' +
        '<i class="fa-solid fa-box-archive"></i> <span>Erinnerungen</span></button>' +
        '<div class="erinnerung-menue" id="erinnerung-menue" role="menu" hidden></div>';
    nav.appendChild(huelle);

    const menue = huelle.querySelector('#erinnerung-menue');
    gestartet.forEach((a, i) => {
        const eintrag = document.createElement('button');
        eintrag.type = 'button';
        eintrag.setAttribute('role', 'menuitem');
        eintrag.className = 'erinnerung-eintrag';
        eintrag.innerHTML = `<i class="fa-solid ${a.icon}"></i><span><strong></strong><small></small></span>`;
        eintrag.querySelector('strong').textContent = a.titel;
        eintrag.querySelector('small').textContent = i === 0 ? `aktuell · ${a.zeit}` : a.zeit;
        eintrag.addEventListener('click', () => zeigeAusgabe(a));
        menue.appendChild(eintrag);
    });

    const knopf = huelle.querySelector('#btn-erinnerungen');
    knopf.addEventListener('click', (e) => {
        e.stopPropagation();
        const offen = menue.hidden;
        menue.hidden = !offen;
        knopf.setAttribute('aria-expanded', String(offen));
    });
    document.addEventListener('click', (e) => { if (!huelle.contains(e.target)) schliesseErinnerungsMenue(); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') schliesseErinnerungsMenue(); });

    // Hinweisband unter dem Kopf
    const band = document.createElement('div');
    band.className = 'erinnerung-band';
    band.id = 'erinnerung-band';
    band.hidden = true;
    band.innerHTML =
        '<span class="erinnerung-band-text"></span>' +
        '<button type="button" class="erinnerung-band-zurueck"><i class="fa-solid fa-arrow-left"></i> <span></span></button>';
    band.querySelector('button').addEventListener('click', () => zeigeAusgabe(aktuelleAusgabe()));
    document.querySelector('.app-header')?.insertAdjacentElement('afterend', band);
}

document.addEventListener('DOMContentLoaded', () => {
    baueErinnerungen();
    const aktuell = aktuelleAusgabe();
    // Start immer mit der neuesten Ausgabe; die Seite des Geburtstags heißt dort "Start".
    zeigeAusgabe(aktuell, aktuell.start !== 'home');
});
