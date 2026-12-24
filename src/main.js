import { Game } from './game/game.js';
const game = (window.game = new Game(document.getElementById('c'))); game.boot().catch((e) => { console.error(e); game.err = String(e.stack || e); document.getElementById('note')?.replaceChildren('The Hollow Sky could not start: ' + e.message); });
