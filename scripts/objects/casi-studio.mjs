// Synthetic observations of the five notable objects, generated from the same physical models that draw the
// scenes (src/objects-model.js). Each case study writes assets/research/<id>/data.csv and provenance.json.
// Usage: node scripts/objects/casi-studio.mjs. Deterministic: fixed seeds and a fixed generation date.
import fs from 'node:fs';
import vm from 'node:vm';
import crypto from 'node:crypto';
const scope = {};
vm.runInNewContext(fs.readFileSync('src/objects-model.js', 'utf8'), scope);
const O = scope.GeoObjects;
const GENERATED = '2026-11-28T00:00:00Z';
const TAU = 2 * Math.PI;
// mulberry32 and Box-Muller: a reproducible stream for each case.
function rng(seed) {
  let a = seed >>> 0;
  const u = () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const normal = () => Math.sqrt(-2 * Math.log(1 - u())) * Math.cos(TAU * u());
  return { u, normal };
}
const fix = (v, d) => Number(v.toFixed(d));
function write(id, columns, rows, meta) {
  const dir = 'assets/research/' + id + '/';
  fs.mkdirSync(dir, { recursive: true });
  const csv = [columns.map(c => c[0]).join(','), ...rows.map(r => r.join(','))].join('\n') + '\n';
  fs.writeFileSync(dir + 'data.csv', csv);
  const provenance = {
    id,
    retrievedAt: GENERATED,
    synthetic: true,
    generator: 'scripts/objects/casi-studio.mjs',
    model: 'src/objects-model.js',
    dataFile: 'data.csv',
    dataSha256: crypto.createHash('sha256').update(csv).digest('hex'),
    rows: rows.length,
    columns: Object.fromEntries(columns.map(([k, v]) => [k, v])),
    ...meta,
  };
  fs.writeFileSync(dir + 'provenance.json', JSON.stringify(provenance, null, 2) + '\n');
  console.log(id, rows.length, 'righe');
}

// ------------------------------------------------------------------ Lapis: semimajor axes and distances
{
  const r = rng(20261101),
    model = O.belt(),
    lo = 1.9,
    hi = 4.3,
    step = 0.0005,
    grid = [],
    cum = [0];
  for (let a = lo; a <= hi + 1e-9; a += step) grid.push(a);
  for (let i = 1; i < grid.length; i++)
    cum.push(cum[i - 1] + 0.5 * (O.beltDensity(grid[i - 1], model) + O.beltDensity(grid[i], model)) * step);
  const total = cum.at(-1),
    rows = [];
  const draw = () => {
    const target = r.u() * total;
    let k = cum.findIndex(c => c >= target);
    k = Math.max(1, k);
    const f = (target - cum[k - 1]) / (cum[k] - cum[k - 1] || 1);
    return grid[k - 1] + f * step;
  };
  for (let i = 0; i < 3000; i++) {
    const a = draw(),
      e = Math.min(0.3, 0.08 * Math.sqrt(-2 * Math.log(1 - r.u()))),
      inc = Math.min(30, 6 * Math.sqrt(-2 * Math.log(1 - r.u()))),
      M = r.u() * TAU,
      E = O.keplerE(M - Math.PI, e) + Math.PI,
      dist = a * (1 - e * Math.cos(E));
    rows.push([fix(a, 4), fix(e, 3), fix(inc, 1), fix(dist, 4)]);
  }
  rows.sort((x, y) => x[0] - y[0]);
  write(
    'oggetto-lapis',
    [
      ['a_UA', 'semiasse maggiore dell’orbita, unità astronomiche'],
      ['e', 'eccentricità'],
      ['i_gradi', 'inclinazione sul piano dell’orbita del gigante, gradi'],
      ['r_UA', 'distanza dalla stella in un istante qualsiasi, unità astronomiche'],
    ],
    rows,
    {
      provider: 'GeoStat Lab · fascia di asteroidi di Lapis',
      dataset: 'Catalogo sintetico di 3000 asteroidi della fascia principale e del gruppo di Hilda (1,9-4,3 UA)',
      parameters: { gigante_UA: model.giant, stella_Msole: model.star, seme: 20261101 },
      processing: [
        'Semiasse estratto con il metodo della funzione di ripartizione inversa dalla densità beltDensity di src/objects-model.js, la stessa che disegna la scena.',
        'Eccentricità con distribuzione di Rayleigh di parametro 0,08 troncata a 0,3; inclinazione di Rayleigh di parametro 6 gradi troncata a 30.',
        'Distanza istantanea r = a(1 − e cos E) con anomalia media uniforme ed equazione di Keplero risolta con il metodo di Newton.',
        'Righe ordinate per semiasse; nessun errore di misura sugli elementi orbitali.',
      ],
      limits: [
        'Catalogo immaginario: le lacune sono quelle imposte dal modello della scena, con profondità e larghezze scelte per essere visibili.',
        'Mancano le famiglie collisionali e gli effetti di selezione osservativa dei cataloghi reali.',
      ],
    },
  );
}

// ------------------------------------------------------------------ Diade: photometric time series
{
  const r = rng(20261102),
    model = O.binary(),
    inc = (model.inclination * Math.PI) / 180,
    curve = O.eclipseCurve(model, inc, { samples: 720 }),
    P = model.hours,
    T0 = 0.37,
    rows = [];
  const at = phase => {
    const x = (((phase % 1) + 1) % 1) * curve.length,
      k = Math.floor(x),
      f = x - k;
    return curve[k % curve.length] * (1 - f) + curve[(k + 1) % curve.length] * f;
  };
  let flicker = 0;
  for (let night = 0; night < 4; night++) {
    const start = 24 * night + 20 + (r.u() - 0.5),
      length = 6.5 + r.u();
    for (let t = start; t < start + length; t += 0.05) {
      flicker = 0.9 * flicker + Math.sqrt(1 - 0.81) * 0.03 * r.normal();
      if (r.u() < 0.15) continue;
      const flux = at((t - T0) / P) * (1 + flicker) + 0.02 * r.normal();
      rows.push([fix(t - 20, 4), fix(flux, 4), night + 1]);
    }
  }
  const t0 = rows[0][0];
  write(
    'oggetto-diade',
    [
      ['tempo_h', 'ore dall’inizio della prima notte di osservazione'],
      ['flusso', 'flusso relativo; 1 corrisponde al massimo della curva senza fluttuazioni'],
      ['notte', 'notte di osservazione, da 1 a 4'],
    ],
    rows.map(x => [fix(x[0] - t0, 4), x[1], x[2]]),
    {
      provider: 'GeoStat Lab · binaria cataclismica Diade',
      dataset: 'Fotometria sintetica di quattro notti con cadenza di 3 minuti',
      parameters: {
        periodo_h: P,
        inclinazione_gradi: model.inclination,
        massa_nana_bianca: model.primary,
        massa_nana_rossa: model.donor,
        seme: 20261102,
      },
      processing: [
        'Curva di luce di eclipseCurve in src/objects-model.js (disco, punto caldo e nana bianca, eclissati dalla sfera del lobo della nana rossa), campionata in 720 fasi e interpolata linearmente.',
        'Notti di 6,5-7,5 ore che iniziano alle 20 ± 0,5 ore; il 15% dei punti manca per nuvole o problemi strumentali.',
        'Fluttuazione moltiplicativa AR(1) con coefficiente 0,9 per passo e deviazione standard 0,03, più rumore bianco di deviazione standard 0,02.',
      ],
      limits: [
        'Il modello della curva di luce approssima la nana rossa con una sfera e trascura il suo contributo luminoso.',
        'Il tempo è contato dall’inizio delle osservazioni; mancano le correzioni baricentriche e la conversione in magnitudini.',
      ],
    },
  );
}

// ------------------------------------------------------------------ Faro: pulse times of arrival
{
  const r = rng(20261103),
    model = O.pulsar(),
    nu = 1 / model.period,
    nudot = -model.pdot / model.period ** 2,
    days = [];
  while (days.length < 90) {
    const d = Math.floor(r.u() * 731);
    if (!days.includes(d)) days.push(d);
  }
  days.sort((a, b) => a - b);
  // Timing noise: a random walk of the spin frequency, integrated into a phase wander.
  let dnu = 0,
    wander = 0,
    last = 0;
  const rows = [];
  for (const d of days) {
    const nominal = d * 86400 + r.u() * 3600;
    const span = nominal - last;
    for (let k = 0; k < 10; k++) {
      dnu += 1e-10 * Math.sqrt(span / 10 / 86400) * r.normal();
      wander += dnu * (span / 10);
    }
    last = nominal;
    const N = Math.round(nu * nominal + 0.5 * nudot * nominal ** 2 + wander);
    const exact = (2 * (N - wander)) / (nu + Math.sqrt(nu * nu + 2 * nudot * (N - wander)));
    const sigma = 10 + 30 * r.u(),
      toa = exact + sigma * 1e-6 * r.normal();
    rows.push([d, N, toa.toFixed(7), fix(sigma, 1)]);
  }
  write(
    'oggetto-faro',
    [
      ['giorno', 'giorno di osservazione dall’epoca di riferimento'],
      ['impulso', 'numero dell’impulso contato dall’epoca di riferimento'],
      ['toa_s', 'tempo di arrivo dell’impulso, secondi dall’epoca di riferimento'],
      ['errore_us', 'incertezza del tempo di arrivo, microsecondi'],
    ],
    rows,
    {
      provider: 'GeoStat Lab · pulsar Faro',
      dataset: 'Tempi di arrivo sintetici di 90 impulsi in due anni di osservazioni',
      parameters: { periodo_s: model.period, derivata_periodo: model.pdot, seme: 20261103 },
      processing: [
        'Fase di rotazione φ(t) = ν t + ν̇ t²/2 con ν = 1/P e ν̇ = −Ṗ/P², dai parametri della scena in src/objects-model.js.',
        'Per ogni epoca si sceglie l’impulso più vicino a un istante casuale e si risolve φ(t) = N in forma chiusa.',
        'Rumore di temporizzazione: passeggiata casuale della frequenza con passi di deviazione standard 10⁻¹⁰ Hz per giorno, integrata nella fase.',
        'Errore di misura gaussiano con deviazione standard fra 10 e 40 microsecondi, riportata nella colonna errore_us.',
      ],
      limits: [
        'Tempi già riportati al baricentro del sistema e privi di effetti di dispersione nel mezzo interstellare.',
        'Il numero dell’impulso è noto: la connessione di fase, il passaggio più delicato della temporizzazione reale, è già risolta.',
      ],
    },
  );
}

// ------------------------------------------------------------------ Clio: total magnitudes along the orbit
{
  const r = rng(20261104),
    model = O.comet(),
    rows = [],
    H = 6,
    Hn = 14,
    theta0 = 2.1;
  for (let k = 0; k < 400 && rows.length < 160; k++) {
    // Gli osservatori seguono la cometa soprattutto quando è attiva e luminosa.
    const years = r.u() < 0.6 ? -0.55 + 1.1 * r.u() : -1.3 + 2.8 * r.u(),
      s = O.cometState(model, years),
      earth = [Math.cos(theta0 + TAU * years), Math.sin(theta0 + TAU * years)],
      d = [s.x - earth[0], s.y - earth[1]],
      delta = Math.hypot(d[0], d[1]),
      elong = Math.acos((-earth[0] * d[0] - earth[1] * d[1]) / delta),
      phase = Math.acos((s.x * d[0] + s.y * d[1]) / (s.r * delta));
    if ((elong * 180) / Math.PI < 40) continue;
    const active = s.r <= model.active,
      mag = active
        ? H + 5 * Math.log10(delta) + 10 * Math.log10(s.r) + 0.3 * r.normal()
        : Hn + 5 * Math.log10(s.r * delta) + (0.035 * phase * 180) / Math.PI + 0.15 * r.normal();
    rows.push([fix(years * 365.25, 1), fix(s.r, 4), fix(delta, 4), fix((phase * 180) / Math.PI, 1), fix(mag, 2)]);
  }
  rows.sort((a, b) => a[0] - b[0]);
  write(
    'oggetto-clio',
    [
      ['giorni', 'giorni dal passaggio al perielio (negativi prima)'],
      ['r_UA', 'distanza dalla stella, unità astronomiche'],
      ['delta_UA', 'distanza dall’osservatore, unità astronomiche'],
      ['fase_gradi', 'angolo stella-cometa-osservatore, gradi'],
      ['magnitudine', 'magnitudine totale osservata'],
    ],
    rows,
    {
      provider: 'GeoStat Lab · cometa Clio',
      dataset: 'Stime sintetiche della magnitudine totale lungo un passaggio al perielio',
      parameters: {
        perielio_UA: model.perihelion,
        eccentricita: model.eccentricity,
        distanza_attivita_UA: model.active,
        H_attiva: H,
        n_attiva: 4,
        H_nucleo: Hn,
        coefficiente_fase_mag_grado: 0.035,
        seme: 20261104,
      },
      processing: [
        'Posizione della cometa da cometState in src/objects-model.js; osservatore su un’orbita circolare di 1 UA nello stesso piano.',
        'Istanti di osservazione: con probabilità 0,6 entro 0,55 anni dal perielio, dove la cometa è attiva, altrimenti fra −1,3 e +1,5 anni.',
        'Osservazioni scartate quando l’elongazione dalla stella è inferiore a 40 gradi.',
        'Entro 3 UA: m = H + 5 log Δ + 10 log r con H = 6, cioè n = 4, e rumore di deviazione standard 0,3 mag.',
        'Oltre 3 UA, nucleo inattivo: m = 14 + 5 log(rΔ) + 0,035 α, con rumore di deviazione standard 0,15 mag.',
      ],
      limits: [
        'Orbita della cometa e dell’osservatore complanari; nessuna dipendenza dall’apertura del fotometro.',
        'Attività simmetrica rispetto al perielio e accesa bruscamente a 3 UA, come nella scena.',
      ],
    },
  );
}

// ------------------------------------------------------------------ Erebo: astrometry of a star on a close orbit
{
  const r = rng(20261105),
    bh = O.blackHole(),
    P = 16.05,
    e = 0.885,
    D = 8200,
    aAU = Math.cbrt(bh.mass * P * P),
    aMas = (aAU / D) * 1000,
    inc = (134 * Math.PI) / 180,
    node = (228 * Math.PI) / 180,
    peri = (66 * Math.PI) / 180,
    tp = 2018.4;
  const A = Math.cos(peri) * Math.cos(node) - Math.sin(peri) * Math.sin(node) * Math.cos(inc),
    B = Math.cos(peri) * Math.sin(node) + Math.sin(peri) * Math.cos(node) * Math.cos(inc),
    F = -Math.sin(peri) * Math.cos(node) - Math.cos(peri) * Math.sin(node) * Math.cos(inc),
    G = -Math.sin(peri) * Math.sin(node) + Math.cos(peri) * Math.cos(node) * Math.cos(inc);
  const rows = [];
  for (let year = 1995; year <= 2025; year++) {
    const epochs = year >= 2017 ? 2 : 1;
    for (let k = 0; k < epochs; k++) {
      const t = year + 0.3 + 0.4 * r.u(),
        M = (TAU * (t - tp)) / P,
        E = O.keplerE((((M % TAU) + TAU + Math.PI) % TAU) - Math.PI, e),
        X = Math.cos(E) - e,
        Y = Math.sqrt(1 - e * e) * Math.sin(E),
        sigma = t < 2002 ? 3 : t < 2017 ? 0.8 : 0.1;
      const north = aMas * (A * X + F * Y) + sigma * r.normal(),
        east = aMas * (B * X + G * Y) + sigma * r.normal();
      rows.push([fix(t, 3), fix(east, 3), fix(north, 3), sigma]);
    }
  }
  write(
    'oggetto-erebo',
    [
      ['anno', 'epoca dell’osservazione, anni'],
      ['est_mas', 'spostamento verso est rispetto a Erebo, millisecondi d’arco'],
      ['nord_mas', 'spostamento verso nord rispetto a Erebo, millisecondi d’arco'],
      ['errore_mas', 'incertezza di ciascuna coordinata, millisecondi d’arco'],
    ],
    rows,
    {
      provider: 'GeoStat Lab · buco nero Erebo',
      dataset: 'Astrometria sintetica di una stella in orbita attorno a Erebo, 1995-2025',
      parameters: {
        massa_Msole: bh.mass,
        distanza_pc: D,
        periodo_anni: P,
        eccentricita: e,
        semiasse_UA: fix(aAU, 1),
        semiasse_mas: fix(aMas, 2),
        inclinazione_gradi: 134,
        nodo_gradi: 228,
        argomento_pericentro_gradi: 66,
        pericentro_anno: tp,
        seme: 20261105,
      },
      processing: [
        'Orbita kepleriana con la massa di Erebo di src/objects-model.js e semiasse dalla terza legge di Keplero, a³ = M P² in UA, anni e masse solari.',
        'Posizioni proiettate sul cielo con le costanti di Thiele-Innes; equazione di Keplero risolta con il metodo di Newton.',
        'Errore gaussiano su ciascuna coordinata: 3 mas prima del 2002, 0,8 mas fra 2002 e 2016, 0,1 mas dal 2017, con due epoche all’anno.',
      ],
      limits: [
        'Orbita puramente kepleriana: mancano precessione relativistica, moto proprio del buco nero e velocità radiali.',
        'La distanza è fissata a 8200 pc; nella realtà è stimata insieme all’orbita.',
      ],
    },
  );
}
