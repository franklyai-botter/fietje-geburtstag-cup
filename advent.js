// --- Fietje-Adventskalender 2026 ---
// Türchen N öffnet am N. Dezember (Berliner Zeit). Ab dem 1. Advent (29.11.)
// erscheint der Kalender in der Navigation und auf der Startseite.
// Testen: ?advent=2026-12-10 simuliert ein Datum, ?advent=alle öffnet alles.

const ADVENT_YEAR = 2026;
const ADVENT_VISIBLE_FROM = '2026-11-29';   // 1. Advent
const ADVENT_SEASON_UNTIL = '2027-01-06';   // danach wieder Geburtstags-Startseite
const ADVENT_STORAGE_KEY = 'fietje_advent_2026_opened';

// Feste, gemischte Reihenfolge der Türchen im Raster (wie bei einem echten Kalender)
const ADVENT_GRID_ORDER = [7, 15, 1, 22, 11, 4, 18, 9, 24, 13, 2, 20, 6, 16, 10, 3, 21, 12, 8, 23, 17, 5, 14, 19];

// type: gruss | quiz | spiel | fakt | foto — team: union | bayern | fietje (nur Optik)
// Foto-Türchen: { type: 'foto', team: 'fietje', title: '…', image: 'images/advent/01.jpg', text: 'Bildunterschrift' }
// Inhalte sind ein Entwurf – Frank sucht noch Fotos aus.
const ADVENT_DOORS = {
    1: {
        type: 'gruss', team: 'fietje', title: 'Willkommen!',
        text: 'Hallo Fietje! Ab heute geht jeden Tag ein Türchen auf: Quizfragen zu Union und Bayern, Spiele aus deinem Fietje-Cup und ein paar Fakten, die selbst eingefleischte Fans nicht kennen. Viel Spaß!'
    },
    2: {
        type: 'quiz', team: 'union', title: 'Union-Quiz',
        question: 'Wie heißt das Stadion von Union Berlin?',
        options: ['Olympiastadion', 'Stadion An der Alten Försterei', 'Mommsenstadion'], answer: 1,
        fact: 'Die Alte Försterei liegt in Köpenick, mitten im Wald – daher der Name.'
    },
    3: {
        type: 'spiel', team: 'union', title: 'Eisern-Elfmeter', game: 'penalty',
        text: 'Heute zählt nur eins: Schaffst du 5 von 5 Toren für Union?'
    },
    4: {
        type: 'quiz', team: 'bayern', title: 'Bayern-Quiz',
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
        text: 'Frohen Nikolaus! Dein Stiefel ist heute die Allianz Arena: Fang im Mia-San-Header so viele Bälle und Meisterschalen wie möglich.'
    },
    7: {
        type: 'quiz', team: 'union', title: 'Union-Quiz',
        question: 'Wie werden Union-Spieler und -Fans genannt?',
        options: ['Die Knappen', 'Die Roten Teufel', 'Die Eisernen'], answer: 2,
        fact: '„Eisern Union!“ – die Knappen sind Schalke, die Roten Teufel Kaiserslautern.'
    },
    8: {
        type: 'quiz', team: 'bayern', title: 'Bayern-Quiz',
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
        type: 'quiz', team: 'union', title: 'Union-Quiz',
        question: 'In welchem Jahr stieg Union zum ersten Mal in die Bundesliga auf?',
        options: ['2009', '2019', '2001'], answer: 1,
        fact: '2019 – in der Relegation gegen den VfB Stuttgart.'
    },
    12: {
        type: 'spiel', team: 'fietje', title: 'Eis-Goalie', game: 'hockey',
        text: 'Wintersport passt in den Dezember: Halte als Eisbären-Goalie heute so viele Pucks wie möglich.'
    },
    13: {
        type: 'quiz', team: 'bayern', title: 'Bayern-Quiz',
        question: 'Wie viele Meisterschaften in Folge holte Bayern von 2013 bis 2023?',
        options: ['7', '9', '11'], answer: 2,
        fact: 'Elf Titel am Stück – Rekord in Deutschland. Erst Leverkusen beendete die Serie 2024.'
    },
    14: {
        type: 'quiz', team: 'bayern', title: 'Bayern-Quiz',
        question: 'Was bedeutet „Mia san mia“?',
        options: ['Wir sind wir', 'Wir sind müde', 'Mir ist alles egal'], answer: 0,
        fact: 'Bairisch für „Wir sind wir“ – das Motto des FC Bayern.'
    },
    15: {
        type: 'quiz', team: 'bayern', title: 'Bayern-Quiz',
        question: 'In welchen Jahren gewann Bayern das Triple (Meisterschaft, Pokal, Champions League)?',
        options: ['2001 und 2013', '2013 und 2020', '2014 und 2019'], answer: 1,
        fact: '2013 unter Jupp Heynckes, 2020 unter Hansi Flick.'
    },
    16: {
        type: 'spiel', team: 'union', title: 'Revanche vom Punkt', game: 'penalty',
        text: 'Zweiter Anlauf im Eisern-Elfmeter. Knackst du deinen Highscore vom 3. Dezember?'
    },
    17: {
        type: 'quiz', team: 'union', title: 'Union-Quiz',
        question: 'Union stand 2001 als Drittligist im DFB-Pokalfinale. Gegen wen?',
        options: ['FC Schalke 04', 'FC Bayern München', 'Borussia Dortmund'], answer: 0,
        fact: 'Union verlor 0:2, spielte danach aber im UEFA-Pokal – als Drittligist.'
    },
    18: {
        type: 'quiz', team: 'bayern', title: 'Bayern-Quiz',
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
        type: 'quiz', team: 'fietje', title: 'Fietje-Quiz',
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
    },
    // Heiligabend: persönlicher Gruß – Text bei Bedarf anpassen
    24: {
        type: 'gruss', team: 'fietje', title: 'Frohe Weihnachten!',
        text: 'Lieber Fietje, frohe Weihnachten! Ich hoffe, der Kalender hat dir ein bisschen Spaß gemacht. Ich denke an dich und wünsche dir schöne Feiertage und einen guten Start ins neue Jahr.',
        signature: 'Papey'
    }
};

const ADVENT_TYPE_LABELS = {
    gruss: { icon: 'fa-envelope-open-text', label: 'Gruß' },
    quiz: { icon: 'fa-circle-question', label: 'Quiz' },
    spiel: { icon: 'fa-gamepad', label: 'Spiel' },
    fakt: { icon: 'fa-lightbulb', label: 'Wusstest du?' },
    foto: { icon: 'fa-camera', label: 'Foto' }
};

let adventLastFocus = null;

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

// --- Rendering ---
function renderAdventCalendar() {
    const grid = document.getElementById('advent-grid');
    if (!grid) return;

    const today = adventToday();
    const opened = loadOpenedDoors();
    grid.innerHTML = '';

    ADVENT_GRID_ORDER.forEach(day => {
        const door = ADVENT_DOORS[day];
        const unlocked = isDoorUnlocked(day, today);
        const isToday = adventDoorDate(day) === today;

        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = `advent-door team-${door.team}`;
        btn.id = `advent-door-${day}`;
        if (!unlocked) {
            btn.classList.add('locked');
            btn.setAttribute('aria-disabled', 'true');
        }
        if (opened.includes(day)) btn.classList.add('opened');
        if (isToday) btn.classList.add('today');
        if (day === 24) btn.classList.add('big');

        btn.setAttribute('aria-label', unlocked ? `Türchen ${day} öffnen` : `Türchen ${day} – öffnet am ${day}. Dezember`);
        btn.innerHTML = `
            <span class="advent-door-number">${day}</span>
            ${unlocked ? '' : '<i class="fa-solid fa-lock advent-door-lock"></i>'}
        `;
        btn.addEventListener('click', () => {
            if (!isDoorUnlocked(day)) {
                btn.classList.remove('shake');
                void btn.offsetWidth;
                btn.classList.add('shake');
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

function openAdventDoor(day) {
    const door = ADVENT_DOORS[day];
    const modal = document.getElementById('advent-modal');
    const body = document.getElementById('advent-modal-body');
    if (!door || !modal || !body) return;

    const typeInfo = ADVENT_TYPE_LABELS[door.type];
    let content = `
        <div class="advent-modal-head team-${door.team}">
            <span class="advent-modal-day">${day}. Dezember</span>
            <span class="advent-modal-type"><i class="fa-solid ${typeInfo.icon}"></i> ${typeInfo.label}</span>
        </div>
        <h3 class="advent-modal-title">${escapeAdventText(door.title)}</h3>
    `;

    if (door.type === 'quiz') {
        content += `
            <p class="advent-modal-text">${escapeAdventText(door.question)}</p>
            <div class="advent-quiz-options">
                ${door.options.map((opt, i) => `<button type="button" class="advent-quiz-option" data-index="${i}">${escapeAdventText(opt)}</button>`).join('')}
            </div>
            <p class="advent-quiz-result" id="advent-quiz-result" hidden></p>
        `;
    } else {
        if (door.type === 'foto' && door.image) {
            content += `<img class="advent-modal-photo" src="${escapeAdventText(door.image)}" alt="${escapeAdventText(door.title)}">`;
        }
        if (door.text) content += `<p class="advent-modal-text">${escapeAdventText(door.text)}</p>`;
        if (door.signature) {
            content += `<p class="advent-modal-signature">${escapeAdventText(door.signature)}</p>`;
        }
        if (door.type === 'spiel') {
            content += `<button type="button" class="btn btn-primary advent-play-btn"><i class="fa-solid fa-play"></i> Jetzt spielen</button>`;
        }
    }

    body.innerHTML = content;
    adventLastFocus = document.activeElement;
    modal.classList.add('open');
    modal.setAttribute('aria-hidden', 'false');
    document.getElementById('advent-modal-close')?.focus();

    if (door.type === 'quiz') {
        body.querySelectorAll('.advent-quiz-option').forEach(optBtn => {
            optBtn.addEventListener('click', () => answerAdventQuiz(door, Number(optBtn.dataset.index)));
        });
    }
    if (door.type === 'spiel') {
        body.querySelector('.advent-play-btn').addEventListener('click', () => playAdventGame(door.game));
    }

    saveOpenedDoor(day);
    document.getElementById(`advent-door-${day}`)?.classList.add('opened');
    if (window.app && typeof window.app.triggerConfetti === 'function') window.app.triggerConfetti();
}

function answerAdventQuiz(door, chosen) {
    const buttons = document.querySelectorAll('#advent-modal-body .advent-quiz-option');
    buttons.forEach((b, i) => {
        b.disabled = true;
        if (i === door.answer) b.classList.add('correct');
        else if (i === chosen) b.classList.add('wrong');
    });

    const result = document.getElementById('advent-quiz-result');
    const correct = chosen === door.answer;
    result.innerHTML = `<strong>${correct ? 'Richtig!' : 'Knapp daneben.'}</strong> ${escapeAdventText(door.fact)}`;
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

// --- Startseite & Chat für die Adventszeit umstellen ---
function applyAdventSeason() {
    const navBtn = document.getElementById('btn-advent');
    if (isAdventVisible() && navBtn) navBtn.hidden = false;
    if (!isAdventSeason()) return;

    const hero = document.querySelector('#slide-home .hero-content');
    const heroBadge = document.querySelector('#slide-home .hero-badge');
    const heroTitle = hero?.querySelector('h1');
    const heroSubtitle = hero?.querySelector('.hero-subtitle');
    if (heroTitle && heroSubtitle) {
        heroTitle.innerHTML = 'Frohe<br><span class="highlight-text">Adventszeit!</span>';
        heroSubtitle.innerHTML = 'Liebe Grüße aus Berlin von Schütts und Dietrichs.<br>Dein Fietje-Adventskalender ist da – jeden Tag ein Türchen mit Union, Bayern und deinen Spielen.';
        const primary = hero.querySelector('.btn-primary');
        if (primary) {
            primary.innerHTML = '<i class="fa-solid fa-gift"></i> Adventskalender öffnen';
            primary.setAttribute('onclick', "window.app.switchSlide('advent')");
        }
    }
    if (heroBadge) {
        heroBadge.innerHTML = '<i class="fa-solid fa-tree"></i>';
        heroBadge.classList.add('advent');
    }

    const chatIntro = document.querySelector('#slide-chat .section-header p');
    if (chatIntro) chatIntro.textContent = 'Hier kannst du einen Gruß hinterlassen. Jede Nachricht wird sofort angezeigt.';
}

document.addEventListener('DOMContentLoaded', () => {
    applyAdventSeason();
    renderAdventCalendar();

    document.getElementById('advent-modal-close')?.addEventListener('click', closeAdventModal);
    document.getElementById('advent-modal')?.addEventListener('click', (e) => {
        if (e.target.id === 'advent-modal') closeAdventModal();
    });
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') closeAdventModal();
    });

    window.advent = { renderAdventCalendar, openAdventDoor, closeAdventModal, isDoorUnlocked, adventToday };
});
