// --- Fietje-Adventskalender 2026 ---
// Türchen N öffnet am N. Dezember (Berliner Zeit). Ab dem 1. Advent (29.11.)
// erscheint der Kalender in der Navigation und auf der Startseite.
// Testen: ?advent=2026-12-10 simuliert ein Datum, ?advent=alle öffnet alles.

// =====================================================================
// HIER ÄNDERN: FOTO UND TEXT JE TÜRCHEN
// ---------------------------------------------------------------------
// foto:  Dateiname aus dem Ordner images/advent/, z. B. 'tuer-01.jpg'.
//        Leer ('') = es wird ein Platzhalter aus der Galerie gezeigt.
// titel: Überschrift unter dem Foto.
// text:  Bildunterschrift / Gruß.
// gruss: (nur wenn gewünscht) Unterschrift, z. B. 'Papey'.
// Nach einer Änderung: python test_syntax.py – der Test meldet, wenn ein
// eingetragenes Foto fehlt oder ein abgelegtes Foto nicht eingetragen ist.
// =====================================================================
const ADVENT_TUERCHEN = {
    1:  { foto: '', titel: 'Willkommen!', text: 'Hallo Fietje! Ab heute geht jeden Tag ein Türchen auf: ein Foto für dich, dazu manchmal ein Quiz zu Union und Bayern oder ein Spiel aus deinem Fietje-Cup. Viel Spaß!' },
    2:  { foto: 'tuer-02.jpg', titel: 'Malen mit Oma', text: 'Januar 2016: Pinsel, Wasserfarben und Oma an deiner Seite. So entstehen die schönsten Bilder.' },
    3:  { foto: 'tuer-03.jpg', titel: 'Schildkrötenreiter', text: 'Februar 2015: dick eingepackt und stolz oben auf der großen Schildkröte am Brunnen.' },
    4:  { foto: 'tuer-04.jpg', titel: 'Kuscheln mit Oma', text: 'Oktober 2019: Kapuze auf, Teddy dabei und Oma ganz nah. Gemütlicher geht es nicht.' },
    5:  { foto: 'tuer-05.jpg', titel: 'Treffen mit dem Schneemann', text: 'Februar 2016: du in der blauen Jacke, hinter dir ein riesiger Schneemann, der in die Kamera winkt.' },
    6:  { foto: 'tuer-06.jpg', titel: 'Frohen Nikolaus!', text: 'Rote Mützen auf allen Köpfen, und Oma ist auch dabei. Heute hoffentlich mit vollem Stiefel. Alles Liebe zum Nikolaustag und einen schönen zweiten Advent!' },
    7:  { foto: 'tuer-07.jpg', titel: 'Auf Kufen mit Oma', text: 'Januar 2020: Schlittschuhe an, und Oma hält dich an der Bande. Zusammen klappt es auf dem Eis am besten.' },
    8:  { foto: 'tuer-08.jpg', titel: 'Mütze auf', text: 'Februar 2018: graue Strickmütze, dicke Jacke und ein Lächeln vor dem zugefrorenen Wasser.' },
    9:  { foto: 'tuer-09.jpg', titel: 'Dieses Grinsen', text: 'Juli 2024: am Fenster, draußen die Gleise, und du in Rot-Weiß. Die Farben passen ja zu beiden deiner Vereine.' },
    10: { foto: 'tuer-10.jpg', titel: 'Schneemütze', text: 'Februar 2019: Alles ist weiß, sogar der gelbe Hydrant hat eine Schneemütze. Du stehst gut eingepackt dahinter und lachst.' },
    11: { foto: 'tuer-11.jpg', titel: 'Gut festgehalten', text: 'November 2016: blaue Jacke, blaue Mütze, blauer Himmel. Und du sicher auf dem Arm.' },
    12: { foto: 'tuer-12.jpg', titel: 'Auf dem Eis', text: 'Februar 2018: mitten auf der Eisfläche, die Arme weit ausgebreitet. Platz genug hattest du.' },
    13: { foto: 'tuer-13.jpg', titel: 'Dritter Advent', text: 'Lichterkette, Sofa, Laptop und ein Peace-Zeichen in die Kamera, so wie im Dezember 2023. So gemütlich darf es heute auch werden.' },
    14: { foto: 'tuer-14.jpg', titel: 'Eisbahn', text: 'Februar 2022: Fellkapuze, graue Mütze und hinter dir die Eisbahn. Noch zehn Tage bis Heiligabend!' },
    15: { foto: 'tuer-15.jpg', titel: 'Zunge raus!', text: 'Du und Papey, beide mit der Zunge draußen. Ernst bleiben war noch nie unsere Stärke, und das ist auch gut so.' },
    16: { foto: 'tuer-16.jpg', titel: 'Siegerpose', text: 'Dezember 2020: Zunge raus, Peace-Zeichen und die Figur stolz in der Hand.' },
    17: { foto: 'tuer-17.jpg', titel: 'Kuschelzeit', text: 'Dezember 2023, zwischen den Jahren: eingekuschelt mit dem Teddy, und eine Hand winkt ins Bild.' },
    18: { foto: 'tuer-18.jpg', titel: 'Schneemann bei Nacht', text: 'Einen Tag vor Heiligabend 2021: Es hat geschneit, und der Schneemann neben dir trägt einen roten Eimer als Hut.' },
    19: { foto: 'tuer-19.jpg', titel: 'Neben dem Baum', text: 'Weihnachten 2017: Du stehst am Tisch neben dem Weihnachtsbaum und strahlst in die Kamera.' },
    20: { foto: 'tuer-20.jpg', titel: 'Vierter Advent', text: 'Weihnachten 2017: Auf dem Tisch rückt die Feuerwehr zum Großeinsatz aus, und du schaust dahinter hervor. Nur noch vier Türchen bis Heiligabend.' },
    21: { foto: 'tuer-21.jpg', titel: 'Heiligabend 2016', text: 'Fest im Arm gehalten, die Finger in die Kamera gestreckt, und im Hintergrund stehen die Spielzeugkartons.' },
    22: { foto: 'tuer-22.jpg', titel: 'Ausgepackt', text: 'Heiligabend 2021: Geschenkpapier auf dem Sofa und du mit einem neuen Geschenk in der Hand.' },
    23: { foto: 'tuer-23.jpg', titel: 'Am Weihnachtsbaum', text: 'Dezember 2020: Der Baum leuchtet, und du sitzt davor am Tisch. Morgen ist es so weit!' },
    // Heiligabend: persönlicher Gruß – Text bei Bedarf anpassen
    24: { foto: 'tuer-24.jpg', titel: 'Frohe Weihnachten!', text: 'Lieber Fietje, so hast du 2015 vor dem Weihnachtsbaum gestanden. Frohe Weihnachten! Ich hoffe, der Kalender hat dir ein bisschen Spaß gemacht. Ich denke an dich und wünsche dir schöne Feiertage und einen guten Start ins neue Jahr.', gruss: 'Papey' }
};
// ===================== ENDE DES BLOCKS ZUM ÄNDERN =====================

const ADVENT_YEAR = 2026;
const ADVENT_VISIBLE_FROM = '2026-11-29';   // 1. Advent
const ADVENT_SEASON_UNTIL = '2027-01-06';   // danach wieder Geburtstags-Startseite
const ADVENT_STORAGE_KEY = 'fietje_advent_2026_opened';
const ADVENT_FOTO_ORDNER = 'images/advent/';

// Platzhalter aus der Galerie (images/foto-XX.jpg), solange im Block oben kein
// eigenes Foto eingetragen ist. Die Dateien werden nur per Pfad benutzt, nicht kopiert.
// Bewusst eine feste Liste statt „probieren, ob tuer-NN.jpg existiert“: eine statische
// Seite kann keinen Ordner auflisten, Probieren hieße fehlgeschlagene Abrufe (404) bei
// jedem Besuch. Der Test in test_syntax.py gleicht Ordner und Liste stattdessen ab.
// Frank, 30.11.2026: Galeriefotos kannte Fietje schon. Nur Tag 1 behält eins, ab Tag 2
// steht die Weihnachtskarte, bis oben ein neues Foto eingetragen ist.
const ADVENT_PLATZHALTER = {
    1: 'foto-26.jpg', 2: 'advent/weihnachtskarte.svg', 3: 'advent/weihnachtskarte.svg', 4: 'advent/weihnachtskarte.svg', 5: 'advent/weihnachtskarte.svg', 6: 'advent/weihnachtskarte.svg',
    7: 'advent/weihnachtskarte.svg', 8: 'advent/weihnachtskarte.svg', 9: 'advent/weihnachtskarte.svg', 10: 'advent/weihnachtskarte.svg', 11: 'advent/weihnachtskarte.svg', 12: 'advent/weihnachtskarte.svg',
    13: 'advent/weihnachtskarte.svg', 14: 'advent/weihnachtskarte.svg', 15: 'advent/weihnachtskarte.svg', 16: 'advent/weihnachtskarte.svg', 17: 'advent/weihnachtskarte.svg', 18: 'advent/weihnachtskarte.svg',
    19: 'advent/weihnachtskarte.svg', 20: 'advent/weihnachtskarte.svg', 21: 'advent/weihnachtskarte.svg', 22: 'advent/weihnachtskarte.svg', 23: 'advent/weihnachtskarte.svg', 24: 'advent/weihnachtskarte.svg'
};

// Feste, gemischte Reihenfolge der Türchen im Raster (wie bei einem echten Kalender)
const ADVENT_GRID_ORDER = [7, 15, 1, 22, 11, 4, 18, 9, 24, 13, 2, 20, 6, 16, 10, 3, 21, 12, 8, 23, 17, 5, 14, 19];

// Kleiner Zusatz unter dem Foto (aus dem ersten Entwurf übernommen). Kein Eintrag = nur Foto.
// type: quiz | spiel | fakt — team: union | bayern | fietje (nur Optik)
const ADVENT_ZUSATZ = {
    2: {
        type: 'quiz', team: 'union',
        question: 'Wie heißt das Stadion von Union Berlin?',
        options: ['Olympiastadion', 'Stadion An der Alten Försterei', 'Mommsenstadion'], answer: 1,
        fact: 'Die Alte Försterei liegt in Köpenick, mitten im Wald – daher der Name.'
    },
    3: {
        type: 'spiel', team: 'union', title: 'Eisern-Elfmeter', game: 'penalty',
        text: 'Heute zählt nur eins: Schaffst du 5 von 5 Toren für Union?'
    },
    4: {
        type: 'quiz', team: 'bayern',
        question: 'In welchem Jahr wurde der FC Bayern München gegründet?',
        options: ['1900', '1920', '1949'], answer: 0,
        fact: 'Gegründet am 27. Februar 1900 in München.'
    },
    5: {
        type: 'fakt', team: 'union', title: 'Gebaut von den Fans',
        text: 'Als die Alte Försterei 2008 umgebaut wurde, packten über 2.000 Union-Fans ehrenamtlich mit an – zusammen rund 140.000 Arbeitsstunden. Ein Stadion, das die Fans selbst gebaut haben, gibt es kein zweites Mal in der Bundesliga.'
    },
    6: {
        type: 'spiel', team: 'bayern', title: 'Nikolaus-Header', game: 'keepup',
        text: 'Dein Stiefel ist heute die Allianz Arena: Fang im Mia-San-Header so viele Bälle und Meisterschalen wie möglich.'
    },
    7: {
        type: 'quiz', team: 'union',
        question: 'Wie werden Union-Spieler und -Fans genannt?',
        options: ['Die Knappen', 'Die Roten Teufel', 'Die Eisernen'], answer: 2,
        fact: '„Eisern Union!“ – die Knappen sind Schalke, die Roten Teufel Kaiserslautern.'
    },
    8: {
        type: 'quiz', team: 'bayern',
        question: 'Wie heißt das Stadion des FC Bayern?',
        options: ['Allianz Arena', 'Olympiastadion München', 'Signal Iduna Park'], answer: 0,
        fact: 'Seit 2005 spielt Bayern in der Allianz Arena. Davor war das Olympiastadion die Heimat – deshalb die Fangfrage.'
    },
    9: {
        type: 'spiel', team: 'fietje', title: 'Matchball', game: 'tennis',
        text: 'Wie lange hältst du heute die Rally? Ab auf den Tennisplatz!'
    },
    10: {
        type: 'fakt', team: 'bayern', title: 'Die leuchtende Arena',
        text: 'Die Hülle der Allianz Arena besteht aus fast 3.000 Luftkissen, die von innen beleuchtet werden. Bei Bayern-Heimspielen leuchtet sie rot.'
    },
    11: {
        type: 'quiz', team: 'union',
        question: 'In welchem Jahr stieg Union zum ersten Mal in die Bundesliga auf?',
        options: ['2009', '2019', '2001'], answer: 1,
        fact: '2019 – in der Relegation gegen den VfB Stuttgart.'
    },
    12: {
        type: 'spiel', team: 'fietje', title: 'Eis-Goalie', game: 'hockey',
        text: 'Wintersport passt in den Dezember: Halte als Eisbären-Goalie heute so viele Pucks wie möglich.'
    },
    13: {
        type: 'quiz', team: 'bayern',
        question: 'Wie viele Meisterschaften in Folge holte Bayern von 2013 bis 2023?',
        options: ['7', '9', '11'], answer: 2,
        fact: 'Elf Titel am Stück – Rekord in Deutschland. Erst Leverkusen beendete die Serie 2024.'
    },
    14: {
        type: 'quiz', team: 'bayern',
        question: 'Was bedeutet „Mia san mia“?',
        options: ['Wir sind wir', 'Wir sind müde', 'Mir ist alles egal'], answer: 0,
        fact: 'Bairisch für „Wir sind wir“ – das Motto des FC Bayern.'
    },
    15: {
        type: 'quiz', team: 'bayern',
        question: 'In welchen Jahren gewann Bayern das Triple (Meisterschaft, Pokal, Champions League)?',
        options: ['2001 und 2013', '2013 und 2020', '2014 und 2019'], answer: 1,
        fact: '2013 unter Jupp Heynckes, 2020 unter Hansi Flick.'
    },
    16: {
        type: 'spiel', team: 'union', title: 'Revanche vom Punkt', game: 'penalty',
        text: 'Zweiter Anlauf im Eisern-Elfmeter. Knackst du deinen Highscore vom 3. Dezember?'
    },
    17: {
        type: 'quiz', team: 'union',
        question: 'Union stand 2001 als Drittligist im DFB-Pokalfinale. Gegen wen?',
        options: ['FC Schalke 04', 'FC Bayern München', 'Borussia Dortmund'], answer: 0,
        fact: 'Union verlor 0:2, spielte danach aber im UEFA-Pokal – als Drittligist.'
    },
    18: {
        type: 'quiz', team: 'bayern',
        question: 'Wer brach 2021 den Rekord von Gerd Müller (40 Bundesliga-Tore in einer Saison)?',
        options: ['Harry Kane', 'Thomas Müller', 'Robert Lewandowski'], answer: 2,
        fact: 'Lewandowski traf 41-mal – das letzte Tor in der letzten Minute des letzten Spieltags.'
    },
    19: {
        type: 'spiel', team: 'bayern', title: 'Mia-San-Header', game: 'keepup',
        text: 'Letzte Trainingseinheit vor Weihnachten im Kopfball-Duell. Rote Karten meiden!'
    },
    20: {
        type: 'fakt', team: 'union', title: 'Union in der Königsklasse',
        text: 'In der Saison 2023/24 spielte Union zum ersten Mal in der Champions League. Weil die Alte Försterei zu klein war, liefen die Heimspiele im Olympiastadion – unter anderem gegen Real Madrid.'
    },
    21: {
        type: 'quiz', team: 'fietje',
        question: 'Welche Vereinsfarben haben Union und Bayern gemeinsam?',
        options: ['Blau und Weiß', 'Rot und Weiß', 'Schwarz und Gelb'], answer: 1,
        fact: 'Rot-Weiß – passt also beides zusammen.'
    },
    22: {
        type: 'spiel', team: 'fietje', title: 'Der ganze Fietje-Cup', game: 'cup',
        text: 'Alle vier Stationen am Stück: Union, Bayern, Tennis, Eisbären. Danach trägst du dich in die Freunde-Top-10 ein.'
    },
    23: {
        type: 'fakt', team: 'union', title: 'Weihnachtssingen',
        text: 'Heute ist es so weit: Wie jedes Jahr am 23. Dezember singen die Union-Fans in der Alten Försterei Weihnachtslieder. 2003 fing es mit 89 Leuten an – heute kommen Zehntausende.'
    }
};

const ADVENT_ZUSATZ_LABELS = {
    quiz: { icon: 'fa-circle-question', label: 'Quiz zum Tag' },
    spiel: { icon: 'fa-gamepad', label: 'Spiel zum Tag' },
    fakt: { icon: 'fa-lightbulb', label: 'Wusstest du?' }
};

let adventLastFocus = null;
let adventHinweisTimer = null;

// --- Datum (immer Berliner Zeit, damit Türchen um Mitternacht in Deutschland aufgehen) ---
function adventParam() {
    try {
        return new URLSearchParams(window.location.search).get('advent');
    } catch {
        return null;
    }
}

// Simuliertes Datum aus ?advent=…, sonst null (ungültige Werte werden ignoriert)
function adventSimulatedDate() {
    const param = adventParam();
    if (param && /^\d{4}-\d{2}-\d{2}$/.test(param)) return param;
    if (param === 'alle') return `${ADVENT_YEAR}-12-24`;
    return null;
}

function adventToday() {
    const simulated = adventSimulatedDate();
    if (simulated) return simulated;
    try {
        // formatToParts statt format(): unabhängig davon, wie der Browser en-CA formatiert
        const parts = new Intl.DateTimeFormat('en-CA', {
            timeZone: 'Europe/Berlin', year: 'numeric', month: '2-digit', day: '2-digit'
        }).formatToParts(new Date());
        const get = type => parts.find(part => part.type === type).value;
        return `${get('year')}-${get('month')}-${get('day')}`;
    } catch {
        // Ohne Zeitzonendaten: lokales Datum des Geräts
        const now = new Date();
        return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`;
    }
}

function adventDoorDate(day) {
    return `${ADVENT_YEAR}-12-${String(day).padStart(2, '0')}`;
}

function isDoorUnlocked(day, today = adventToday()) {
    return today >= adventDoorDate(day);
}

function isAdventVisible(today = adventToday()) {
    // Der Kalender bleibt nach dem 06.01. als Archiv erreichbar, nur die Startseite schaltet zurück
    return today >= ADVENT_VISIBLE_FROM;
}

function isAdventSeason(today = adventToday()) {
    return isAdventVisible(today) && today <= ADVENT_SEASON_UNTIL;
}

// --- Fotos ---
function adventPlatzhalterPfad(day) {
    return `images/${ADVENT_PLATZHALTER[day]}`;
}

// Eigenes Foto, wenn im Block oben eingetragen, sonst der Platzhalter
function adventFotoPfad(day) {
    const eigenes = (ADVENT_TUERCHEN[day]?.foto || '').trim();
    return eigenes ? ADVENT_FOTO_ORDNER + eigenes : adventPlatzhalterPfad(day);
}

// Sicherheitsnetz bei Tippfehlern im Dateinamen: einmalig auf den Platzhalter wechseln
function adventFotoFallback(img, day) {
    img.addEventListener('error', () => {
        const ersatz = adventPlatzhalterPfad(day);
        if (!img.src.endsWith(ersatz)) img.src = ersatz;
    }, { once: true });
}

// --- Gespeicherte geöffnete Türchen (nur Komfort, Seite funktioniert auch ohne) ---
function loadOpenedDoors() {
    try {
        const raw = localStorage.getItem(ADVENT_STORAGE_KEY);
        const parsed = raw ? JSON.parse(raw) : [];
        return Array.isArray(parsed) ? parsed : [];
    } catch {
        return [];
    }
}

function saveOpenedDoor(day) {
    try {
        const opened = loadOpenedDoors();
        if (!opened.includes(day)) {
            opened.push(day);
            localStorage.setItem(ADVENT_STORAGE_KEY, JSON.stringify(opened));
        }
    } catch {
        // localStorage blockiert (privates Fenster) – egal
    }
}

// --- Deko ---
function adventDeko(id, klasse) {
    return `<svg class="${klasse}" aria-hidden="true" focusable="false"><use href="#${id}"></use></svg>`;
}

// Das Sprite wird einmal geladen und inline eingefügt, damit <use href="#…"> überall greift
function ladeAdventDeko() {
    const ziel = document.getElementById('advent-deko-sprite');
    if (!ziel || typeof fetch !== 'function') return;
    fetch('deko/deko.svg')
        .then(antwort => (antwort.ok ? antwort.text() : ''))
        .then(svg => { if (svg.includes('<symbol')) ziel.innerHTML = svg; })
        .catch(() => { /* ohne Deko bleibt der Kalender voll benutzbar */ });
}

// --- Rendering ---
function adventThumb(day) {
    const img = document.createElement('img');
    img.className = 'advent-door-thumb';
    img.src = adventFotoPfad(day);
    img.alt = '';
    img.loading = 'lazy';
    img.decoding = 'async';
    img.width = 160;
    img.height = 160;
    adventFotoFallback(img, day);
    return img;
}

function markDoorOpened(btn, day) {
    if (!btn || btn.classList.contains('opened')) return;
    btn.classList.add('opened');
    btn.prepend(adventThumb(day));
}

function renderAdventCalendar() {
    const grid = document.getElementById('advent-grid');
    if (!grid) return;

    const today = adventToday();
    const opened = loadOpenedDoors();
    grid.innerHTML = '';

    ADVENT_GRID_ORDER.forEach(day => {
        const unlocked = isDoorUnlocked(day, today);
        const isToday = adventDoorDate(day) === today;

        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'advent-door';
        btn.id = `advent-door-${day}`;
        if (!unlocked) {
            btn.classList.add('locked');
            btn.setAttribute('aria-disabled', 'true');
        }
        if (isToday) btn.classList.add('today');
        if (day === 24) btn.classList.add('heiligabend');

        btn.setAttribute('aria-label', unlocked ? `Türchen ${day} öffnen` : `Türchen ${day} – geht am ${day}. Dezember auf`);
        btn.innerHTML = `
            ${adventDeko('tuer-ornament', 'advent-door-ornament')}
            ${day === 24 ? adventDeko('stern-gold', 'advent-door-stern') : ''}
            <span class="advent-door-number">${day}</span>
            ${unlocked ? '' : '<i class="fa-solid fa-lock advent-door-lock"></i>'}
        `;
        if (unlocked && opened.includes(day)) markDoorOpened(btn, day);

        btn.addEventListener('click', () => {
            if (!isDoorUnlocked(day)) {
                btn.classList.remove('shake');
                void btn.offsetWidth;
                btn.classList.add('shake');
                zeigeAdventHinweis(`Türchen ${day} geht am ${day}. Dezember auf.`);
                return;
            }
            openAdventDoor(day);
        });
        grid.appendChild(btn);
    });

    const status = document.getElementById('advent-status');
    if (status) {
        if (today < adventDoorDate(1)) {
            status.textContent = 'Das erste Türchen geht am 1. Dezember auf.';
        } else if (today > adventDoorDate(24)) {
            status.textContent = 'Alle 24 Türchen sind offen. Frohe Weihnachten!';
        } else {
            status.textContent = 'Das Türchen von heute leuchtet. Verpasste Türchen kannst du jederzeit nachholen.';
        }
    }
}

function zeigeAdventHinweis(text) {
    const hinweis = document.getElementById('advent-hinweis');
    if (!hinweis) return;
    hinweis.textContent = text;
    hinweis.classList.add('sichtbar');
    clearTimeout(adventHinweisTimer);
    adventHinweisTimer = setTimeout(() => hinweis.classList.remove('sichtbar'), 2600);
}

function adventZusatzHtml(zusatz) {
    if (!zusatz) return '';
    const info = ADVENT_ZUSATZ_LABELS[zusatz.type];
    let inhalt = '';
    if (zusatz.type === 'quiz') {
        inhalt = `
            <p class="advent-zusatz-text">${escapeAdventText(zusatz.question)}</p>
            <div class="advent-quiz-options">
                ${zusatz.options.map((opt, i) => `<button type="button" class="advent-quiz-option" data-index="${i}">${escapeAdventText(opt)}</button>`).join('')}
            </div>
            <p class="advent-quiz-result" id="advent-quiz-result" hidden></p>
        `;
    } else {
        inhalt = `
            ${zusatz.title ? `<p class="advent-zusatz-titel">${escapeAdventText(zusatz.title)}</p>` : ''}
            <p class="advent-zusatz-text">${escapeAdventText(zusatz.text)}</p>
            ${zusatz.type === 'spiel' ? '<button type="button" class="btn btn-primary advent-play-btn"><i class="fa-solid fa-play"></i> Jetzt spielen</button>' : ''}
        `;
    }
    return `
        <div class="advent-zusatz team-${zusatz.team}">
            <span class="advent-zusatz-label"><i class="fa-solid ${info.icon}"></i> ${info.label}</span>
            ${inhalt}
        </div>
    `;
}

function openAdventDoor(day) {
    const eintrag = ADVENT_TUERCHEN[day];
    const zusatz = ADVENT_ZUSATZ[day];
    const modal = document.getElementById('advent-modal');
    const body = document.getElementById('advent-modal-body');
    if (!eintrag || !modal || !body) return;

    body.innerHTML = `
        <p class="advent-modal-day">${day}. Dezember</p>
        <figure class="advent-modal-figure">
            <img class="advent-modal-photo" src="${escapeAdventText(adventFotoPfad(day))}" alt="${escapeAdventText(eintrag.titel || `Foto zum ${day}. Dezember`)}" decoding="async">
            <figcaption>
                ${eintrag.titel ? `<h3 class="advent-modal-title">${escapeAdventText(eintrag.titel)}</h3>` : ''}
                ${eintrag.text ? `<p class="advent-modal-text">${escapeAdventText(eintrag.text)}</p>` : ''}
                ${eintrag.gruss ? `<p class="advent-modal-signature">${escapeAdventText(eintrag.gruss)}</p>` : ''}
            </figcaption>
        </figure>
        ${adventZusatzHtml(zusatz)}
    `;
    adventFotoFallback(body.querySelector('.advent-modal-photo'), day);

    adventLastFocus = document.activeElement;
    modal.classList.add('open');
    modal.setAttribute('aria-hidden', 'false');
    modal.querySelector('.advent-modal-card').scrollTop = 0;
    document.getElementById('advent-modal-close')?.focus();

    if (zusatz?.type === 'quiz') {
        body.querySelectorAll('.advent-quiz-option').forEach(optBtn => {
            optBtn.addEventListener('click', () => answerAdventQuiz(zusatz, Number(optBtn.dataset.index)));
        });
    }
    if (zusatz?.type === 'spiel') {
        body.querySelector('.advent-play-btn').addEventListener('click', () => playAdventGame(zusatz.game));
    }

    saveOpenedDoor(day);
    markDoorOpened(document.getElementById(`advent-door-${day}`), day);
    if (window.app && typeof window.app.triggerConfetti === 'function') window.app.triggerConfetti();
}

function answerAdventQuiz(zusatz, chosen) {
    const buttons = document.querySelectorAll('#advent-modal-body .advent-quiz-option');
    buttons.forEach((b, i) => {
        b.disabled = true;
        if (i === zusatz.answer) b.classList.add('correct');
        else if (i === chosen) b.classList.add('wrong');
    });

    const result = document.getElementById('advent-quiz-result');
    const correct = chosen === zusatz.answer;
    result.innerHTML = `<strong>${correct ? 'Richtig!' : 'Knapp daneben.'}</strong> ${escapeAdventText(zusatz.fact)}`;
    result.hidden = false;
    if (correct && window.app) window.app.triggerConfetti();
}

function playAdventGame(game) {
    closeAdventModal();
    if (!window.gameEngine) return;
    if (game === 'cup') {
        window.gameEngine.startCup();
    } else {
        window.gameEngine.showCupStage(game);
    }
}

function closeAdventModal() {
    const modal = document.getElementById('advent-modal');
    if (!modal || !modal.classList.contains('open')) return;
    modal.classList.remove('open');
    modal.setAttribute('aria-hidden', 'true');
    if (adventLastFocus && typeof adventLastFocus.focus === 'function') adventLastFocus.focus();
    adventLastFocus = null;
}

function escapeAdventText(text) {
    const map = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' };
    return String(text).replace(/[&<>"']/g, m => map[m]);
}

// --- Chat unter dem Kalender ---
// Es gibt genau EINEN Chat (ein Formular, eine Firebase-Datenbank). Seine Fläche zieht
// in den Advent-Abschnitt um, solange der offen ist, und sonst zurück auf die Chat-Seite.
// So entstehen keine doppelten IDs und keine zweite Datenquelle.
function platziereAdventChat() {
    const chat = document.querySelector('.chat-layout');
    const slot = document.getElementById('advent-chat-slot');
    const chatSlide = document.getElementById('slide-chat');
    const adventSlide = document.getElementById('slide-advent');
    if (!chat || !slot || !chatSlide || !adventSlide) return;

    const ziel = adventSlide.classList.contains('active') ? slot : chatSlide;
    if (chat.parentElement !== ziel) {
        ziel.appendChild(chat);
        const liste = document.getElementById('chat-messages-container');
        if (liste) liste.scrollTop = liste.scrollHeight;
    }
}

// --- Schneefall (Canvas im Kalender-Rahmen, nur solange der Kalender sichtbar ist) ---
const adventSchnee = { canvas: null, ctx: null, flocken: [], raf: 0, breite: 0, hoehe: 0 };

function adventWenigBewegung() {
    return typeof window.matchMedia === 'function' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}

function schneeGroesse() {
    const { canvas } = adventSchnee;
    const rahmen = canvas.parentElement.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    adventSchnee.breite = rahmen.width;
    adventSchnee.hoehe = rahmen.height;
    canvas.width = Math.round(rahmen.width * dpr);
    canvas.height = Math.round(rahmen.height * dpr);
    adventSchnee.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const anzahl = Math.min(70, Math.round((rahmen.width * rahmen.height) / 9000));
    adventSchnee.flocken = Array.from({ length: anzahl }, () => ({
        x: Math.random() * rahmen.width,
        y: Math.random() * rahmen.height,
        r: 1 + Math.random() * 2.2,
        tempo: 0.25 + Math.random() * 0.7,
        drift: Math.random() * Math.PI * 2
    }));
}

function schneeBild() {
    const { ctx, flocken, breite, hoehe } = adventSchnee;
    ctx.clearRect(0, 0, breite, hoehe);
    ctx.fillStyle = 'rgba(255, 255, 255, 0.75)';
    flocken.forEach(f => {
        f.y += f.tempo;
        f.drift += 0.012;
        f.x += Math.sin(f.drift) * 0.35;
        if (f.y > hoehe + 4) { f.y = -4; f.x = Math.random() * breite; }
        ctx.beginPath();
        ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
        ctx.fill();
    });
    adventSchnee.raf = requestAnimationFrame(schneeBild);
}

function schneeStop() {
    cancelAnimationFrame(adventSchnee.raf);
    adventSchnee.raf = 0;
}

function schneeAktualisieren() {
    const canvas = document.getElementById('advent-schnee');
    const slide = document.getElementById('slide-advent');
    if (!canvas || !slide) return;
    schneeStop();
    // Wer weniger Bewegung eingestellt hat, bekommt keinen Schneefall (die Deko am Rand steht still)
    if (adventWenigBewegung() || !slide.classList.contains('active') || document.hidden) return;
    adventSchnee.canvas = canvas;
    adventSchnee.ctx = canvas.getContext('2d');
    if (!adventSchnee.ctx) return;
    schneeGroesse();
    adventSchnee.raf = requestAnimationFrame(schneeBild);
}

// --- Startseite & Chat für die Adventszeit umstellen ---
function applyAdventSeason() {
    const navBtn = document.getElementById('btn-advent');
    if (isAdventVisible() && navBtn) navBtn.hidden = false;
    if (!isAdventSeason()) return;

    // Die Geburtstagsseite bleibt unverändert als Erinnerung erhalten (ausgaben.js).
    const chatIntro = document.querySelector('#slide-chat .section-header p');
    if (chatIntro) chatIntro.textContent = 'Hier kannst du einen Gruß hinterlassen. Jede Nachricht wird sofort angezeigt.';
    const chatLabel = document.querySelector('label[for="chat-message"]');
    if (chatLabel) chatLabel.textContent = 'Deine Nachricht:';
}

document.addEventListener('DOMContentLoaded', () => {
    ladeAdventDeko();
    applyAdventSeason();
    renderAdventCalendar();

    document.getElementById('advent-modal-close')?.addEventListener('click', closeAdventModal);
    document.getElementById('advent-modal')?.addEventListener('click', (e) => {
        if (e.target.id === 'advent-modal') closeAdventModal();
    });
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') closeAdventModal();
    });

    // Wechsel auf den Kalender oder die Chat-Seite: Chat umziehen, Schnee starten/stoppen
    const beiSeitenwechsel = () => { platziereAdventChat(); schneeAktualisieren(); };
    if (typeof MutationObserver === 'function') {
        const beobachter = new MutationObserver(beiSeitenwechsel);
        ['slide-advent', 'slide-chat'].forEach(id => {
            const slide = document.getElementById(id);
            if (slide) beobachter.observe(slide, { attributes: true, attributeFilter: ['class'] });
        });
    }
    document.addEventListener('visibilitychange', schneeAktualisieren);
    let schneeResize = 0;
    window.addEventListener('resize', () => {
        clearTimeout(schneeResize);
        schneeResize = setTimeout(schneeAktualisieren, 200);
    });
    beiSeitenwechsel();

    window.advent = { renderAdventCalendar, openAdventDoor, closeAdventModal, isDoorUnlocked, adventToday, adventFotoPfad };
});
