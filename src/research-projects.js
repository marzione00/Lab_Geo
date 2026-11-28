/* Five reproducible missions on frozen observations, one investigation for every other complementary world on
   synthetic data from its own scenario, and the statistical case studies of the notable objects. The full text of a
   world investigation is loaded with its page (assets/worlds/<id>.js); research-data.js keeps the index entry. */
(function (root) {
  'use strict';
  const { html } = root.GeoHTML;
  const all = root.GEO_RESEARCH || [],
    projects = all.filter(p => !p.object),
    missions = projects.filter(p => !p.synthetic),
    byWorld = Object.fromEntries(projects.map(p => [p.worldId, p])),
    byObject = Object.fromEntries(all.filter(p => p.object).map(p => [p.object, p]));
  const forObject = id => byObject[id] || null;
  let dispose = null;
  function forWorld(id) {
    if (byWorld[id]) return byWorld[id];
    const m = /^(T00|M(?:0[1-9]|1[0-9]|2[01]))-([b-f])$/.exec(id || '');
    if (!m) return null;
    const f = root.GeoFamilies.forWorld(m[1] === 'T00' ? 0 : Number(m[1].slice(1)), m[2].charCodeAt(0) - 98, id);
    return missions.find(p => p.level === f.level) || null;
  }
  function cleanup() {
    dispose?.();
    dispose = null;
  }
  function familyCard(p) {
    const f = root.GeoFamilies.byId[p.familyId];
    if (!f) return '';
    return html`<div class="family-card" data-level="${f.level}"><span>L${f.level} / ${root.GeoFamilies.levels[f.level]}</span><strong>${f.name}</strong><p>${root.GeoFamilies.hospitality[f.level]} · ${f.description}</p><details><summary>Come leggere il livello</summary><p>${root.GeoFamilies.criteria[f.level]}</p><p>${root.GeoFamilies.note}</p></details></div>`;
  }
  function index() {
    if (!missions.length) return '';
    return html`<details class="research-index"><summary><span>MISSIONI SU DATI REALI</span><strong>Cinque progetti · da L1 a L5</strong><small>USGS · NASA/JPL · NOAA/NSIDC · NASA</small></summary><p class="research-intro">Scegli il grado di autonomia con cui vuoi lavorare. Ogni missione si svolge su un mondo pilota del proprio livello e conserva il campione osservato, la sua provenienza e il programma R che produce le figure; gli altri mondi complementari propongono un’indagine propria su dati sintetici.</p><div class="research-cards">${missions.map(p => html`<a href="#esplorazione/${p.worldId}"><span>L${p.level} · ${root.GeoFamilies.levels[p.level]}</span><strong>${p.title}</strong><small>${p.question}</small><b>Apri la missione ↗</b></a>`)}</div><p class="instrument-note">${root.GeoFamilies.note}</p></details>`;
  }
  function script(p, params, body = p.code) {
    return (
      '# GeoStat Lab · ' +
      p.title +
      (p.synthetic
        ? '\n# Dati sintetici generati dal modello della scena: consultare provenance.json.'
        : '\n# Dati osservati: consultare provenance.json.') +
      '\n# Estrarre il pacchetto; impostare questa cartella come directory di lavoro.\n# install.packages("ggplot2")\n' +
      '# Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0\n' +
      '# Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)\n\n' +
      root.GEO_LABS.common +
      '\n' +
      root.GeoCodeGuide.parameterScript(p, params) +
      '\n\n# Legge la copia locale documentata, senza interrogare servizi esterni.\nobservations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)\n\n' +
      body +
      '\n\nprint(metrics, row.names=FALSE)\nfor (i in seq_along(plots)) {\n  print(plots[[i]])\n  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)\n}\nwrite.csv(data,"risultati.csv",row.names=FALSE)\n'
    );
  }
  function download(text, name, type) {
    const u = URL.createObjectURL(new Blob([text], { type })),
      a = document.createElement('a');
    a.href = u;
    a.download = name;
    a.click();
    setTimeout(() => URL.revokeObjectURL(u), 1500);
  }
  async function readDataset(p, signal) {
    const response = await fetch('assets/research/' + p.id + '/data.csv', { signal, credentials: 'same-origin' });
    if (!response.ok) throw Error('Il campione non è disponibile: scarica il pacchetto dell’indagine.');
    const bytes = await response.arrayBuffer();
    if (bytes.byteLength > 2000000) throw Error('Campione oltre il limite previsto.');
    const hash = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', bytes)), b =>
      b.toString(16).padStart(2, '0'),
    ).join('');
    if (hash !== p.dataSHA256)
      throw Error('Il campione non corrisponde alla versione documentata. Ricarica la pagina.');
    return new TextDecoder().decode(bytes);
  }
  // A world investigation in research-data.js carries only its index fields; the page loads the full entry.
  const full = p => (p.synthetic && !p.object && root.GEO_WORLD_RESEARCH?.[p.worldId]?.project) || p;
  const guide = p => root.GeoSolutions.guides().research[p.id] || root.GEO_WORLD_RESEARCH?.[p.worldId]?.guide || null;
  function mount(host, entry) {
    cleanup();
    const p = full(entry);
    let active = true,
      busy = false,
      urls = [],
      result = null,
      controller = null;
    let params = Object.fromEntries(p.controls.map(c => [c.key, c.value]));
    const path = 'assets/research/' + p.id + '/';
    host.innerHTML = html`<section class="research-mission" data-research="${p.id}"><p class="eyebrow">${p.object ? 'CASO DI STUDIO STATISTICO / OSSERVAZIONI SINTETICHE DAL MODELLO DELLA SCENA' : p.synthetic ? 'INDAGINE DEL MONDO / DATI SINTETICI DELLO SCENARIO · L' + p.level : 'ARCHIVIO OSSERVATIVO / MISSIONE L' + p.level}</p>${p.narrative.map(t => html`<p>${t}</p>`)}<div class="research-brief"><h2>Il problema da indagare</h2><p>${p.question}</p><ol>${p.steps.map(t => html`<li>${t}</li>`)}</ol></div><section class="research-formalism"><h2>Relazione statistica</h2><div class="math">\\[${p.formula}\\]</div><p>${p.formulaExplanation}</p></section><div class="research-provenance"><strong>Campione locale · ${p.rows} osservazioni</strong><span>${p.synthetic ? 'Generazione' : 'Acquisizione'}: ${p.retrievedAt || 'documentata nel manifesto'}</span><a href="${path}provenance.json" download>Provenienza e dizionario dei dati ↓</a></div><div class="research-workbench"><section class="research-controls" aria-labelledby="research-control-title"><h2 id="research-control-title">Configura l’indagine</h2><form id="research-form">${p.controls.map(c => html`<label for="research-${c.key}">${c.label}${c.type === 'select' ? html`<select id="research-${c.key}" name="${c.key}">${c.options.map(o => html`<option value="${o.value}"${o.value === c.value ? ' selected' : ''}>${o.label}</option>`)}</select>` : html`<input id="research-${c.key}" name="${c.key}" type="number" value="${c.value}" min="${c.min}" max="${c.max}" step="${c.step}">`}${c.help ? html`<small>${c.help}</small>` : ''}</label>`)}<button class="button" type="submit">Esegui l’analisi in R</button><button class="button secondary" type="button" id="research-stop" hidden>Interrompi il calcolo</button></form><p id="research-engine" role="status">R viene avviato al primo calcolo.</p><a class="research-download" href="${path}project.zip" download>Pacchetto R + dati + provenienza ↓</a><a class="research-download" href="${path}data.csv" download>Campione CSV ↓</a></section><div class="research-terminal-column"><p class="research-input-code">Il campione viene caricato nell’oggetto <code>observations</code>. Nel programma scaricabile: <code>observations &lt;- read.csv("data.csv")</code>.</p><div class="research-terminal"></div></div></div><section class="research-results" aria-labelledby="research-results-title"><h2 id="research-results-title">Risultati dell’indagine</h2><p class="research-result-state" role="status">Anteprima calcolata in R con i parametri iniziali. Il pulsante ricalcola figure e statistiche sul tuo dispositivo.</p><div class="research-figures">${Array.from({ length: p.plotCount || 1 }, (_, i) => html`<figure><a href="${path}figure-${i + 1}.svg" target="_blank" rel="noopener" aria-label="Ingrandisci figura ${i + 1}"><img src="${path}figure-${i + 1}.svg" alt="${p.title}: figura ${i + 1} prodotta dal codice R, parametri iniziali"></a><figcaption>Figura ${i + 1} · configurazione iniziale · seleziona per ingrandire</figcaption></figure>`)}</div><div class="research-metrics"></div><div class="research-table"></div><button class="button secondary" id="research-export" type="button" hidden>Scarica i risultati CSV</button></section><details class="research-limits" open><summary>Interpretazione e limiti</summary><ul>${p.limitations.map(t => html`<li>${t}</li>`)}</ul></details><section class="research-sources"><h2>${p.synthetic ? 'Fonti sul fenomeno e sui metodi' : 'Fonti dei dati'}</h2><ul>${p.sources.map(s => html`<li><a href="${s.url}" target="_blank" rel="noopener noreferrer">${s.label}</a></li>`)}</ul><p>${p.object ? 'Il campione è sintetico e proviene dal modello della scena; le fonti descrivono le osservazioni reali del fenomeno e i metodi con cui vengono analizzate.' : p.synthetic ? 'Il pianeta è una destinazione immaginaria e il campione è prodotto dal generatore dello scenario; le fonti descrivono il fenomeno sulla Terra o su altri corpi del Sistema solare e i metodi di analisi.' : 'Il pianeta è una destinazione immaginaria: le osservazioni riguardano gli oggetti reali descritti nelle fonti.'}</p></section></section>`;
    const $ = s => host.querySelector(s),
      form = $('#research-form'),
      status = $('#research-engine'),
      state = $('.research-result-state');
    const terminal = root.GeoSolutions.mount($('.research-terminal'), p, guide(p), {
      params,
      execute: execute,
      dirty: markDirty,
      download: () => download(script(p, params), p.id + '.R', 'text/plain;charset=utf-8'),
      downloadBody: body => download(script(p, params, body), p.id + '-variante.R', 'text/plain;charset=utf-8'),
    });
    function read() {
      const values = {};
      for (const c of p.controls)
        values[c.key] = c.type === 'select' ? form.elements[c.key].value : Number(form.elements[c.key].value);
      return root.GeoSecurity.parameters(p, values);
    }
    function markDirty(message) {
      state.textContent = message;
      terminal.invalidate(message);
      $('#research-export').disabled = true;
    }
    form.addEventListener('input', () => {
      try {
        params = read();
        terminal.update(params);
        markDirty(
          'Parametri modificati. I grafici mostrano l’ultima configurazione calcolata; esegui R per aggiornarli.',
        );
      } catch {
        markDirty('Controlla i valori: ogni parametro deve rispettare il proprio intervallo.');
      }
    });
    const unsubscribe = root.GeoREngine.subscribe(s => {
      if (active && busy) status.textContent = s.text;
    });
    $('#research-stop').addEventListener('click', () => {
      controller?.abort();
      root.GeoREngine.reset();
    });
    form.addEventListener('submit', event => {
      event.preventDefault();
      execute({ body: p.code, partial: false, custom: false, step: null });
    });
    async function execute(context) {
      if (busy) return;
      controller = new AbortController();
      const signal = controller.signal;
      try {
        params = read();
        terminal.update(params);
        busy = true;
        terminal.setBusy(true);
        markDirty('Calcolo in corso; i risultati precedenti restano distinti dalla nuova esecuzione.');
        form.querySelector('[type="submit"]').disabled = true;
        for (const input of form.querySelectorAll('input,select')) input.disabled = true;
        $('#research-stop').hidden = false;
        status.textContent = 'Verifica della copia locale del campione…';
        const csv = await readDataset(p, signal);
        if (!active) return;
        signal.throwIfAborted();
        const computed = await root.GeoREngine.run(
          context.partial ? { ...p, code: context.body } : p,
          params,
          context.body,
          csv,
          { partial: context.partial },
        );
        if (!active) return;
        signal.throwIfAborted();
        result = computed;
        for (const u of urls) URL.revokeObjectURL(u);
        urls = [];
        const figures = $('.research-figures');
        figures.replaceChildren();
        if (!result.figures.length) {
          const note = document.createElement('p');
          note.textContent =
            'Questo passaggio produce una tabella o statistiche intermedie; i grafici vengono costruiti nei passaggi successivi.';
          figures.append(note);
        }
        for (const [i, svg] of result.figures.entries()) {
          const figure = document.createElement('figure'),
            im = document.createElement('img'),
            caption = document.createElement('figcaption');
          const u = URL.createObjectURL(new Blob([root.GeoSecurity.svg(svg)], { type: 'image/svg+xml' }));
          urls.push(u);
          im.src = u;
          im.alt = p.title + ' · figura ' + (i + 1);
          caption.textContent = 'Figura ' + (i + 1) + ' · ricalcolata in R';
          const link = document.createElement('a');
          link.href = u;
          link.target = '_blank';
          link.rel = 'noopener';
          link.setAttribute('aria-label', 'Ingrandisci figura ' + (i + 1));
          link.append(im);
          caption.textContent += ' · seleziona per ingrandire';
          figure.append(link, caption);
          figures.append(figure);
        }
        $('.research-metrics').innerHTML = html`<dl>${result.metrics.map(
          row =>
            html`<div><dt>${row.grandezza ?? Object.values(row)[0]}</dt><dd>${row.valore ?? Object.values(row)[1]}</dd></div>`,
        )}</dl>`;
        const columns = Object.keys(result.data[0] || {}).slice(0, 8);
        $('.research-table').innerHTML =
          html`<details><summary>Osservazioni del risultato · prime ${result.data.length} righe, fino a 8 colonne</summary><div class="solution-table-scroll" tabindex="0" role="region" aria-label="Dati calcolati"><table><thead><tr>${columns.map(k => html`<th scope="col">${k}</th>`)}</tr></thead><tbody>${result.data.map(
            row => html`<tr>${columns.map(k => html`<td>${row[k]}</td>`)}</tr>`,
          )}</tbody></table></div></details>`;
        terminal.completed(result, context);
        state.textContent =
          (context.custom ? 'Variante ricalcolata' : context.partial ? 'Risultato intermedio' : 'Analisi ricalcolata') +
          ' · ' +
          result.rows +
          ' righe nel risultato · ' +
          result.R +
          ' · ggplot2 ' +
          result.ggplot2;
        status.textContent = 'Calcolo completato sul dispositivo.';
        $('#research-export').hidden = false;
        $('#research-export').disabled = false;
      } catch (error) {
        if (active) {
          status.textContent = signal.aborted
            ? 'Calcolo interrotto. Puoi avviare una nuova esecuzione.'
            : 'Analisi non completata: ' + error.message;
          markDirty(
            'Calcolo non completato. I risultati precedenti restano visibili e non corrispondono a una nuova esecuzione riuscita.',
          );
        }
      } finally {
        if (active) {
          busy = false;
          terminal.setBusy(false);
          form.querySelector('[type="submit"]').disabled = false;
          for (const input of form.querySelectorAll('input,select')) input.disabled = false;
          $('#research-stop').hidden = true;
        }
      }
    }
    $('#research-export').addEventListener('click', () => {
      if (result) download(root.GeoSecurity.csv(result.csv), p.id + '-risultati.csv', 'text/csv;charset=utf-8');
    });
    dispose = () => {
      active = false;
      controller?.abort();
      unsubscribe();
      terminal.destroy();
      for (const u of urls) URL.revokeObjectURL(u);
      if (busy) root.GeoREngine.reset();
    };
  }
  root.GeoResearch = Object.freeze({
    projects,
    forWorld,
    forObject,
    familyCard,
    index,
    mount,
    cleanup,
    script,
    readDataset,
  });
})(globalThis);
