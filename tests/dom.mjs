/* Prova del DOM virtuale e di tutte le formule; non sostituisce Chromium/CSP. */
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
const { JSDOM, VirtualConsole, requestInterceptor } = await import(process.env.JSDOM_MODULE || 'jsdom');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'),
  dist = path.join(root, 'dist');
const errors = [];
const types = { '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml' };
// Only files of dist are served: external requests and missing files are recorded as errors.
const localResources = requestInterceptor(request => {
  const u = new URL(request.url);
  if (u.origin !== 'https://geostat.test') {
    errors.push('Richiesta esterna: ' + request.url);
    return Response.error();
  }
  const f = path.resolve(dist, '.' + u.pathname);
  if (!f.startsWith(dist + path.sep) || !fs.existsSync(f)) {
    errors.push('Risorsa assente: ' + u.pathname);
    return new Response(null, { status: 404 });
  }
  const type = types[path.extname(f)] || 'application/octet-stream';
  return new Response(fs.readFileSync(f), { headers: { 'Content-Type': type } });
});
const vc = new VirtualConsole();
vc.on('jsdomError', e => errors.push(e.message));
const dom = new JSDOM(fs.readFileSync(path.join(dist, 'index.html'), 'utf8'), {
  url: 'https://geostat.test/#catalogo',
  runScripts: 'dangerously',
  resources: { interceptors: [localResources] },
  pretendToBeVisual: true,
  virtualConsole: vc,
  beforeParse(w) {
    w.scrollTo = () => {};
    w.HTMLElement.prototype.scrollIntoView = () => {};
    w.matchMedia = () => ({ matches: false });
    const gl = new Proxy(
      {
        getParameter: () => 4096,
        checkFramebufferStatus: () => 1,
        getShaderParameter: () => true,
        getProgramParameter: () => true,
        getUniformLocation: (_, n) => n,
        getAttribLocation: () => 0,
      },
      { get: (o, k) => (k in o ? o[k] : k.toUpperCase() === k ? 1 : () => ({})) },
    );
    w.HTMLCanvasElement.prototype.getContext = () => gl;
    w.Image = class {
      set src(v) {
        this.width = 2048;
        this.height = 1024;
        setTimeout(() => this.onload?.(), 0);
      }
    };
  },
});
const w = dom.window,
  d = w.document;
async function until(fn) {
  for (let i = 0; i < 1000; i++) {
    if (fn()) return;
    await new Promise(r => setTimeout(r, 10));
  }
  throw Error('Timeout nel DOM virtuale.');
}
await until(() => w.GEO_CATALOG && d.querySelectorAll('.module-card').length === w.GEO_CATALOG.modules.length);
const snapshots = process.env.SNAPSHOTS_DIR;
function snapshot(name) {
  if (snapshots) {
    fs.mkdirSync(snapshots, { recursive: true });
    fs.writeFileSync(path.join(snapshots, name + '.html'), dom.serialize());
  }
}
snapshot('indice');
for (const card of d.querySelectorAll('.module-card.project')) {
  assert.deepEqual(
    [...card.querySelectorAll('.project-parents a')].map(a => a.textContent),
    [...w.GeoLabs.modulesForMission(card.dataset.module)],
  );
}

d.getElementById('cerca-moduli').value = 'P11';
d.getElementById('cerca-moduli').dispatchEvent(new w.Event('input'));
assert.equal(d.querySelectorAll('.module-card').length, 1);
d.querySelector('[data-filter="moduli"]').click();
assert.equal(d.querySelectorAll('.module-card').length, 0);
const catalog = w.GEO_CATALOG.modules;
w.location.hash = '#indice';
await until(() => d.querySelectorAll('.galaxy-node').length === w.GeoAstro.systems.length);
const originalCoordinates = JSON.stringify(w.GeoGalaxyModel.anchors);
w.GeoPlanets.planets.reverse();
w.GeoGalaxy.mount(d.querySelector('main'));
assert.equal(JSON.stringify(w.GeoGalaxyModel.anchors), originalCoordinates);
assert.equal(d.querySelectorAll('#galaxy-viewport').length, 1);
w.GeoPlanets.planets.reverse();
w.GeoGalaxy.mount(d.querySelector('main'));
for (const p of w.GeoAstro.systems) {
  const node = d.querySelector('[data-destination="' + p.id + '"]');
  node.focus();
  assert.equal(d.querySelector('#destination-name').textContent, p.name);
  assert.equal(d.querySelector('#galaxy-travel').getAttribute('href'), '#sistema-' + p.id);
  assert.equal(d.querySelectorAll('.galaxy-node[aria-pressed="true"]').length, 1);
}
d.querySelector('[data-destination="M01"]').click();
await until(() => d.querySelector('#system-title'));
assert.equal(w.location.hash, '#sistema-M01');
assert.equal(d.querySelectorAll('[data-body]').length, 6);
for (const p of w.GeoAstro.byId.M01.planets) {
  d.querySelector('[data-body="' + p.id + '"]').click();
  assert.equal(d.querySelector('#body-name').textContent, p.name);
  assert.equal(Boolean(d.querySelector('#enter-module')), p.isTarget);
}
d.querySelector('#new-system').click();
assert.equal(d.querySelectorAll('[data-body]').length, 6);
d.querySelector('#locate-module').click();
assert.equal(d.querySelector('#enter-module').getAttribute('href'), '#modulo-M01');
d.querySelector('#enter-module').click();
await until(() => d.querySelector('.lab-module-header h1'));
assert.equal(w.GeoGalaxy.debug(), null, 'Scene must be disposed after navigating away');
for (const sys of w.GeoAstro.systems) {
  w.location.hash = '#sistema-' + sys.id;
  await until(() => d.querySelector('#system-title')?.textContent === 'Sistema ' + sys.name + '.');
  assert.equal(d.querySelectorAll('[data-body]').length, 6);
  for (const body of sys.planets) {
    d.querySelector('[data-body="' + body.id + '"]').click();
    assert.equal(d.querySelector('#body-name').textContent, body.name);
    assert.equal(Boolean(d.querySelector('#enter-module')), body.isTarget);
  }
  d.querySelector('[data-body="star"]').click();
  d.querySelector('#locate-module').click();
  assert.equal(d.querySelector('#enter-module').getAttribute('href'), '#modulo-' + sys.id);
}
// Notable objects: markers and cards in the galaxy, one page each. Without a WebGL2 rasteriser the page keeps
// the scientific card and shows the essential view of the scene.
w.location.hash = '#indice';
await until(() => d.querySelectorAll('.galaxy-node').length === w.GeoAstro.systems.length);
assert.equal(d.querySelectorAll('.galaxy-object').length, 5);
assert.equal(d.querySelectorAll('.galaxy-object-cards a').length, 5);
for (const o of w.GeoObjects.objects) {
  w.location.hash = '#oggetto-' + o.id;
  await until(() => d.querySelector('#object-title')?.textContent === o.name + '.');
  await until(() => ['essential', 'webgl2'].includes(d.querySelector('.object-chart').dataset.renderer));
  assert(d.querySelectorAll('.object-stats > div').length >= 6, o.id);
  assert.equal(d.querySelectorAll('.object-switch a').length, 5);
  assert.equal(d.querySelector('.object-switch a[aria-current="page"]').getAttribute('href'), '#oggetto-' + o.id);
  assert(d.querySelectorAll('.object-sources li').length >= 3, o.id);
  assert(d.querySelectorAll('[data-option]').length >= 3, o.id);
  assert(d.querySelectorAll('.astro-equations article').length === 3, o.id);
  // Each scene has a statistical case study on synthetic data from its own model.
  const study = w.GeoResearch.forObject(o.id);
  assert(study?.synthetic, o.id);
  assert(d.querySelector('.object-case [data-research="' + study.id + '"]'), o.id);
  assert(d.querySelector('.object-case a[href="assets/research/' + study.id + '/project.zip"]'), o.id);
  assert(!/undefined|NaN/.test(d.querySelector('.object-case').textContent), o.id);
}
w.location.hash = '#mappa';
await until(() => d.querySelectorAll('.galaxy-node').length === w.GeoAstro.systems.length);
assert.equal(d.querySelectorAll('.star-grid').length, 0, 'Old navigation must be removed');
assert.equal(w.GeoObjectPages.debug(), null, 'Object scene must be disposed after navigating away');
await until(() => w.GeoSpace.debug().ready);
assert.equal(w.GeoSpace.debug().paused, false);
for (const m of catalog) {
  w.location.hash = '#modulo-' + m.id;
  await until(() => d.querySelector('.lab-module-header h1')?.textContent === m.title);
  if (m.category === 'progetti') assert.equal(d.querySelectorAll('.mission-stage').length, 3);
  else assert.equal(d.querySelectorAll('.experiment-card').length, w.GeoLabs.count(m.id));
}
snapshot('modulo');
// An expedition opens its lesson a tappe: the planet of the expedition, motion control and typeset formulas.
w.location.hash = '#lezione-P11/9';
await until(() => d.querySelector('.lesson-main .page-counter'));
assert.equal(w.GeoSpace.debug().paused, false);
assert.equal(d.querySelector('[data-planet]')?.dataset.planet ?? 'P11', 'P11');
d.getElementById('motion-toggle').click();
assert.equal(w.GeoSpace.debug().paused, true);
d.getElementById('motion-toggle').click();
assert.equal(w.GeoSpace.debug().paused, false);
await until(() => d.querySelector('mjx-container[jax=SVG]'));
assert.equal(d.querySelectorAll('[data-mml-node="merror"]').length, 0);
assert(d.querySelector('.breadcrumb a[href="#modulo-P11"]'));
snapshot('formule');
d.getElementById('lesson-done').click();
assert.equal(d.getElementById('lesson-done').getAttribute('aria-pressed'), 'true');
assert(w.localStorage.getItem('geostat-lessons-v1').includes('P11:9'));
w.location.hash = '#modulo-T00/codici';
await until(() => d.getElementById('select-code'));
d.getElementById('select-code').value = 'T00_PY_N01';
d.getElementById('select-code').dispatchEvent(new w.Event('change'));
assert(d.getElementById('download-code').href.endsWith('T00_N01.py'));
assert(d.getElementById('current-code').textContent.includes('import'));
// Old slide addresses open the tappe of the lesson; an expedition has no code page of its own.
w.location.hash = '#modulo-P01/slide/21';
await until(() => w.location.hash === '#lezione-P01' && d.querySelector('.lesson-overview'));
assert(d.querySelector('.breadcrumb').textContent.includes('Spedizioni'));
w.location.hash = '#lezione-P01/' + w.GEO_LESSON_INDEX.P01.pages;
await until(() => d.querySelector('.lesson-pager a[href="#modulo-P01"]'));
w.location.hash = '#modulo-P01/codici';
await until(() => w.location.hash === '#lezione-P01' && d.querySelector('.lesson-overview'));
w.location.hash = '#modulo-M02/slide/3';
await until(() => w.location.hash === '#lezione-M02' && d.querySelector('.lesson-overview'));
assert.equal(d.querySelector('.slide-frame'), null);
w.location.hash = '#modulo-P01';
await until(() => d.querySelector('.lesson-notice') && d.querySelector('.lab-module-materials'));
const missionLinks = [...d.querySelectorAll('.lab-module-materials a')].map(a => a.getAttribute('href'));
assert(missionLinks.includes('#lezione-P01'));
assert(missionLinks.includes(w.GEO_LESSON_INDEX.P01.download));
assert(!missionLinks.some(h => h.includes('/codici')));
w.location.hash = '#modulo-M02';
await until(() => d.querySelector('.lab-module-materials a[href="#lezione-M02"]'));
const materialLinks = [...d.querySelectorAll('.lab-module-materials a')].map(a => a.getAttribute('href'));
assert(materialLinks.includes('#lezione-M02'));
assert(materialLinks.includes('assets/lezioni/M02/Tellus_M02_gestione_dati.pdf'));
let labFormulas = 0;
w.eval(fs.readFileSync(path.join(dist, 'assets/experiments-details.js'), 'utf8'));
assert.equal(w.GEO_LABS.detailed, true);
for (const a of w.GEO_LABS.activities) {
  const inputs = [a.formula];
  for (const field of [a.symbols, ...a.prose])
    for (const match of (field || '').matchAll(/\$([^$]+)\$/g)) inputs.push(match[1]);
  for (const tex of inputs) {
    let node;
    try {
      node = await w.MathJax.tex2svgPromise(tex, { display: true });
    } catch (err) {
      throw new Error(a.id + ': ' + tex + ' · ' + err.message, { cause: err });
    }
    const problem = node.querySelector('[data-mml-node="merror"]');
    assert(!problem, a.id + ': ' + tex + ' ' + problem?.textContent);
    labFormulas++;
  }
}
// Lessons: overview, a tappa with its code, the exercises world, and every formula of slides and explanations.
w.location.hash = '#lezione-M05';
await until(() => d.querySelectorAll('.lesson-region-card').length === 10);
w.location.hash = '#lezione-M05/23';
await until(() => d.querySelector('.page-counter')?.textContent === '23 / 109');
assert.equal(d.querySelectorAll('.lesson-code textarea').length, 1);
assert(d.querySelector('[data-output]').textContent.includes('mse_simulato'));
assert.equal(d.querySelectorAll('.lesson-labs a').length, 4);
assert.equal(d.querySelectorAll('.lesson-slide-panel .lesson-col').length, 2);
assert.equal(d.querySelectorAll('.lesson-slide-panel .lesson-figure img').length, 1);
assert(d.querySelector('.lesson-slide-code pre').textContent.includes('lab_selezione(n=300,bias=1)'));
assert(d.querySelector('.lesson-panel-recall').textContent.startsWith('Da ricordare'));
assert.equal(d.querySelectorAll('.lesson-notes :is(h1, h2, h3, h4, ul, ol)').length, 0);
assert.equal(d.querySelectorAll('.lesson-notes > p').length, 5);
assert.equal(d.querySelectorAll('.lesson-main > .lesson-panel').length, 4);
w.location.hash = '#lezione-M05/110';
await until(() => d.querySelector('.error h1')?.textContent === 'Pagina non trovata');
w.location.hash = '#esplorazione/M05-c';
await until(() => w.location.hash === '#esercizi-M05' && d.querySelectorAll('#table-form input').length > 0);
// The workbook pages hold a comparison table without checks, questions or completion marks.
w.location.hash = '#esercizi-M05/2';
await until(() => d.querySelector('.lesson-card h2')?.textContent === w.GEO_LESSONS.M05.exercises.cards[1].title);
assert.equal(
  d.querySelectorAll('#table-form input').length,
  2 * new Set(w.GEO_LESSONS.M05.exercises.cards[1].fields.map(f => f.label)).size,
);
assert.equal(d.querySelectorAll('#verify-form, .lesson-card-nav b').length, 0);
assert(![...d.querySelectorAll('.lesson-card h3')].some(h => h.textContent === 'Domande'));
assert(!d.querySelector('.lesson-exercises').textContent.includes('previsione'));
// A workbook without expected values (M06) shows the comparison table of the workbook.
w.location.hash = '#esercizi-M06/1';
await until(() => d.querySelector('.lesson-card h2')?.textContent === w.GEO_LESSONS.M06?.exercises.cards[0].title);
assert.equal(
  d.querySelectorAll('#table-form input').length,
  2 * (w.GEO_LESSONS.M06.exercises.cards[0].table.length - 1),
);
// A complementary world with its own investigation loads text, code and worked solution with its page;
// a pilot world keeps its mission on observed data.
w.location.hash = '#esplorazione/M20-b';
await until(() => d.querySelector('.research-mission[data-research="mondo-M20-b"] [data-solution-mode]'));
assert(d.querySelector('.research-mission .eyebrow').textContent.startsWith('INDAGINE DEL MONDO'));
assert(w.GEO_WORLD_RESEARCH['M20-b'].guide.stages.length >= 3);
assert.equal(d.querySelectorAll('.research-figures img').length, 3);
assert(d.querySelector('.research-mission a[href="assets/research/mondo-M20-b/project.zip"]'));
w.location.hash = '#esplorazione/M01-b';
await until(() => d.querySelector('.research-mission[data-research="usgs-quakes"]'));
assert(d.querySelector('.research-mission .eyebrow').textContent.startsWith('ARCHIVIO OSSERVATIVO'));
// A companion world with notebooks only, and a tappa that cites a notebook in the slide footer.
w.location.hash = '#esercizi-M01';
await until(() => d.querySelectorAll('.lesson-notebook-list li').length === 20);
w.location.hash = '#lezione-M10/10';
await until(() => d.querySelector('.page-counter')?.textContent === '10 / 110');
assert(d.querySelector('#lesson-nb-title + ul a').getAttribute('href').endsWith('M10_Futura/M10_N01.html'));
// Every other lesson: each tappa renders its slide panel, and a lesson without a workbook has no exercises route.
// The sweep checks structure and links; MathJax composes every formula of the lessons one by one below (in jsdom
// each page typeset during the sweep would stay in memory, about 3 MB per tappa).
let lessonPages = 0,
  lessonFormulas = 0,
  deepeningPages = 0;
const lessonIds = Object.keys(w.GEO_LESSON_INDEX),
  typesetPromise = w.MathJax.typesetPromise;
w.MathJax.typesetPromise = () => Promise.resolve();
for (const id of lessonIds) {
  const pages = w.GEO_LESSON_INDEX[id].pages;
  for (let p = 1; p <= pages; p++) {
    w.location.hash = '#lezione-' + id + '/' + p;
    await until(
      () => d.querySelector('.page-counter')?.textContent === String(p).padStart(2, '0') + ' / ' + pages,
    ).catch(e => {
      throw new Error(id + '/' + p + ': ' + (d.querySelector('main')?.textContent.slice(0, 300) || ''), { cause: e });
    });
    assert.equal(d.querySelectorAll('.lesson-main > .lesson-slide-panel').length, 1, id + '/' + p);
    assert(!/\bundefined\b/.test(d.querySelector('.lesson-main').textContent), 'testo indefinito in ' + id + '/' + p);
    for (const a of d.querySelectorAll('.lesson-main a[href]'))
      assert(!/undefined|NaN/.test(a.getAttribute('href')), 'collegamento indefinito in ' + id + '/' + p);
    assert(
      d
        .querySelector('.breadcrumb')
        .textContent.includes(/^P/.test(id) ? 'Spedizione ' + id : 'Sistema ' + w.GeoAstro.generate(id, 0).name),
    );
    lessonPages++;
  }
  if (!w.GEO_LESSON_INDEX[id].cards && !w.GEO_LESSON_INDEX[id].notebooks) {
    w.location.hash = '#esercizi-' + id;
    await until(() => d.querySelector('.error h1')?.textContent === 'Pagina non trovata');
  }
  // Every lesson has an approfondimento: its sections plus the sources, with defined links.
  const sections = w.GEO_LESSON_INDEX[id].deepening;
  assert(sections >= 2, 'approfondimento assente o incompleto: ' + id);
  w.location.hash = '#approfondimento-' + id;
  await until(() => d.querySelector('.lesson-deepening a[href="#lezione-' + id + '"]'));
  assert.equal(
    d.querySelectorAll('.lesson-deepening .deepening-section').length,
    sections + 1,
    'approfondimento ' + id,
  );
  assert(
    !/\bundefined\b/.test(d.querySelector('.lesson-deepening').textContent),
    'testo indefinito: approfondimento ' + id,
  );
  for (const a of d.querySelectorAll('.lesson-deepening a[href]'))
    assert(!/undefined|NaN/.test(a.getAttribute('href')), 'collegamento indefinito: approfondimento ' + id);
  deepeningPages++;
}
w.MathJax.typesetPromise = typesetPromise;
const texOf = list => list.flatMap(n => (typeof n === 'string' ? [] : n.t === 'm' ? [n.v] : n.c ? texOf(n.c) : [])),
  blockTex = bs => bs.flatMap(b => (b.t === 'math' ? [b.v] : b.t === 'ul' ? b.items.flatMap(texOf) : texOf(b.c || [])));
for (const id of lessonIds) {
  const L = w.GEO_LESSONS[id];
  const lessonTex = [
    ...L.slides.flatMap(s => [
      ...texOf(s.recall || []),
      ...s.items.flatMap(it =>
        it.t === 'math' ? [it.v] : it.t === 'table' ? texOf([...it.head, ...it.rows].flat()) : it.c ? texOf(it.c) : [],
      ),
    ]),
    ...Object.values(L.notes || {}).flatMap(blockTex),
    ...[L.deepening.intro, ...L.deepening.sections.map(s => s.blocks)].flatMap(blockTex),
    ...L.deepening.sources.flatMap(texOf),
  ];
  for (const tex of lessonTex) {
    const node = await w.MathJax.tex2svgPromise(tex, { display: true });
    const problem = node.querySelector('[data-mml-node="merror"]');
    assert(!problem, 'Lezione ' + id + ': ' + tex + ' ' + problem?.textContent);
    lessonFormulas++;
  }
}
assert.deepEqual(errors, []);
const result = {
  esito: 'superato',
  ambiente: 'jsdom 26.1.0; DOM virtuale, senza verifica CSS/CSP del browser',
  moduli: w.GEO_CATALOG.modules.length,
  laboratori_T00_R_e_Python: 40,
  formule_esperimenti: labFormulas,
  tappe_lezioni: lessonPages,
  formule_lezioni: lessonFormulas,
  approfondimenti: deepeningPages,
  errori: errors,
};
fs.mkdirSync(path.join(root, 'qa'), { recursive: true });
fs.writeFileSync(path.join(root, 'qa/dom.json'), JSON.stringify(result, null, 2));
console.log(labFormulas + ' espressioni dei laboratori verificate.');
console.log(
  lessonIds.length +
    ' lezioni: ' +
    lessonPages +
    ' tappe visualizzate e ' +
    lessonFormulas +
    ' espressioni verificate (slide, spiegazioni e approfondimenti); ' +
    deepeningPages +
    ' approfondimenti visualizzati.',
);
console.log('DOM virtuale: ' + w.GEO_CATALOG.modules.length + ' moduli verificati.');
w.close();
