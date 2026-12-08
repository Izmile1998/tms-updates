/* 1.0.971 readability audit: measures what is on screen inside a root element.
   window.__a971(root, where) -> findings [{kind, where, text, sel, fg, bg, ratio, need, extra}]
   kinds: text (contrast below 4.5:1, or 3:1 for large text), icon (svg / single-symbol glyph below 3:1),
          close (close / X control below 3:1), looks-disabled (enabled control drawn faded),
          looks-enabled (disabled control drawn like an enabled one), wording ("(s)" plurals, raw MB / unformatted numbers) */
(function () {
  const P = s => { const m = String(s).match(/rgba?\(([^)]+)\)/); if (!m) return null; const a = m[1].split(/[ ,/]+/).filter(Boolean).map(Number); return [a[0], a[1], a[2], a.length > 3 ? a[3] : 1]; };
  const lin = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
  const L = c => 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]);
  const CR = (a, b) => { const x = L(a), y = L(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const over = (top, bot) => { const a = top[3]; return [top[0] * a + bot[0] * (1 - a), top[1] * a + bot[1] * (1 - a), top[2] * a + bot[2] * (1 - a), 1]; };
  const gradCols = s => (String(s).match(/rgba?\([^)]+\)/g) || []).map(P).filter(Boolean);
  const opa = el => { let o = 1; for (let e = el; e && e.nodeType === 1; e = e.parentElement) o *= Number(getComputedStyle(e).opacity); return o; };
  /* background candidates under an element: composite of the ancestor chain; gradients give several candidates */
  function bgs(el) {
    const chain = []; for (let e = el; e && e.nodeType === 1; e = e.parentElement) chain.push(e);
    let cands = [[255, 255, 255, 1]], img = false;
    for (let i = chain.length - 1; i >= 0; i--) {
      const cs = getComputedStyle(chain[i]); const c = P(cs.backgroundColor); const bi = cs.backgroundImage;
      if (c && c[3] > 0) cands = cands.map(b => over(c, b));
      if (bi && bi !== 'none') {
        if (/url\(/.test(bi)) img = true;
        const g = gradCols(bi); if (g.length) { const n = []; cands.forEach(b => g.forEach(gc => n.push(over(gc, b)))); cands = n.slice(0, 12); }
      }
    }
    return { cands, img };
  }
  const vis = el => { const r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2) return false; if (r.bottom < 0 || r.right < 0 || r.top > innerHeight || r.left > innerWidth) return false;
    const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.display === 'none') return false; if (opa(el) < 0.05) return false;
    const x = Math.min(Math.max(r.left + r.width / 2, 0), innerWidth - 1), y = Math.min(Math.max(r.top + r.height / 2, 0), innerHeight - 1);
    const h = document.elementFromPoint(x, y); return !!h && (h === el || el.contains(h) || h.contains(el)); };
  const sel = el => { const p = []; for (let e = el; e && e.nodeType === 1 && p.length < 4; e = e.parentElement) p.unshift(e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '')); return p.join(' > '); };
  const hx = c => '#' + c.slice(0, 3).map(v => Math.round(v).toString(16).padStart(2, '0')).join('');
  const isCtl = el => el.closest('button,a[href],[role=button],input[type=button],input[type=submit],.ribbon-item,[onclick]');
  const disabled = el => { const c = el.closest('button,input,select,textarea,[aria-disabled]'); return !!(c && (c.disabled || c.getAttribute('aria-disabled') === 'true')); };
  const closeLike = el => { const t = (el.getAttribute && ((el.getAttribute('title') || '') + ' ' + (el.getAttribute('aria-label') || ''))) || ''; const x = (el.textContent || '').trim();
    return /\bclose\b|\bcancel\b|\bdismiss\b/i.test(t) && /^[✕×✖xX]?$/.test(x) || /^[✕×✖]$/.test(x); };
  const part = e => { if (e.id && !/^(o|b|t)[a-z0-9]{1,7}$/.test(e.id) && !/\d{3,}/.test(e.id)) return '#' + CSS.escape(e.id); let p = e.tagName.toLowerCase(); if (typeof e.className === 'string') e.className.trim().split(/\s+/).filter(c => c && !/^(a971|dragging|hover|focus)/.test(c)).forEach(c => p += '.' + CSS.escape(c)); return p; };
  /* narrowest selector whose matches all look the same (same colour, same background) as this element */
  function stable(el, key) {
    const k0 = key(el); let s = part(el), e = el.parentElement, n = 0;
    while (n < 7) {
      let ok = false; try { const m = [...document.querySelectorAll(s)]; ok = m.length > 0 && m.every(x => key(x) === k0); } catch (x) { }
      if (ok) return s;
      while (e && e.nodeType === 1 && !(e.id || (typeof e.className === 'string' && e.className.trim()))) e = e.parentElement;
      if (!e || e === document.documentElement) break;
      s = part(e) + ' ' + s; if (e.id) { try { const m = [...document.querySelectorAll(s)]; if (m.every(x => key(x) === k0)) return s; } catch (x) { } }
      e = e.parentElement; n++;
    }
    return null;
  }
  const bgOwner = el => { for (let e = el; e && e.nodeType === 1; e = e.parentElement) { const cs = getComputedStyle(e); const c = P(cs.backgroundColor); if ((c && c[3] > 0.5) || (cs.backgroundImage && cs.backgroundImage !== 'none')) return e; } return document.body; };
  const ckey = x => getComputedStyle(x).color + '|' + (bgOwner(x) ? getComputedStyle(bgOwner(x)).backgroundColor + getComputedStyle(bgOwner(x)).backgroundImage : '');
  const bkey = x => { const cs = getComputedStyle(x); return cs.backgroundColor + '|' + cs.backgroundImage; };
  window.__a971 = function (root, where) {
    root = root || document.body; const out = []; const seen = new Set();
    let cur = null; const add = f => { const k = f.kind + '|' + f.sel + '|' + f.text; if (seen.has(k)) return; seen.add(k); const r = cur ? cur.getBoundingClientRect() : null; out.push(Object.assign({ where, box: r ? [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)] : null }, f)); };
    const all = [root, ...root.querySelectorAll('*')];
    for (const el of all) {
      cur = el;
      if (['SCRIPT', 'STYLE', 'TEMPLATE', 'NOSCRIPT', 'OPTION'].includes(el.tagName)) continue;
      let own = ''; for (const n of el.childNodes) if (n.nodeType === 3) own += n.nodeValue; own = own.replace(/\s+/g, ' ').trim();
      const isSvg = el.tagName === 'svg';
      const inp = (el.tagName === 'INPUT' && /^(text|number|search|email|tel|date|)$/.test(el.type || '')) || el.tagName === 'TEXTAREA' || el.tagName === 'SELECT';
      if (!own && !isSvg && !inp && !(isCtl(el) === el)) continue;
      if (!vis(el)) continue;
      const cs = getComputedStyle(el); const o = opa(el);
      const { cands, img } = bgs(el.parentElement && isSvg ? el.parentElement : el);
      if (img && !own) continue;
      const dis = disabled(el);
      if (own || inp) {
        const text = own || (inp ? (el.value || '') : ''); if (!text) { /* empty field */ } else {
          let fg = P(cs.color); fg = [fg[0], fg[1], fg[2], fg[3] * o];
          const worst = Math.min(...cands.map(b => CR(over(fg, b), b)));
          const fs = parseFloat(cs.fontSize), fw = Number(cs.fontWeight) || 400; const large = fs >= 24 || (fs >= 18.66 && fw >= 700);
          const glyph = text.length <= 2 && !/[A-Za-z0-9]/.test(text);
          const need = glyph ? 3 : (large ? 3 : 4.5);
          const kind = closeLike(el) || closeLike(el.parentElement || el) ? 'close' : glyph ? 'icon' : 'text';
          if (!dis && worst < need - 0.005 && !img) { const bo = bgOwner(el); const bcs = getComputedStyle(bo); add({ kind, text: text.slice(0, 70), sel: sel(el), fg: hx(over(fg, cands[0])), bg: hx(cands[0]), ratio: Math.round(worst * 100) / 100, need, css: stable(el, ckey), fgRaw: cs.color, bgCss: stable(bo, bkey), bgRaw: bcs.backgroundColor, bgImg: bcs.backgroundImage !== 'none' ? bcs.backgroundImage.slice(0, 120) : '', bgs: cands.map(hx) }); }
          /* wording */
          if (/\w\(s\)/.test(text)) add({ kind: 'wording', text: text.slice(0, 90), sel: sel(el), extra: '"(s)" plural' });
          if (/\b\d{4,}(\.\d+)?\s?MB\b/.test(text) || /\b\d{4,}\s?(KB|bytes)\b/.test(text)) add({ kind: 'wording', text: text.slice(0, 90), sel: sel(el), extra: 'storage not in GB/MB format' });
          if (/(\$\s?|\b)\d{5,}(\.\d\d)?\s?(mi|miles|items?|records?|rows?|files?|gallons|gal)\b/i.test(text) || /\$\s?\d{4,}(?![\d,])/.test(text)) add({ kind: 'wording', text: text.slice(0, 90), sel: sel(el), extra: 'number without thousands separator' });
        }
      }
      if (isSvg) {
        const r = el.getBoundingClientRect(); if (r.width < 8 || r.height < 8) continue;
        let col = null; for (const e of [el, ...el.querySelectorAll('path,use,circle,rect,polygon,line,polyline')].slice(0, 6)) { const s = getComputedStyle(e); const f = s.fill !== 'none' ? P(s.fill) : null, st = s.stroke !== 'none' ? P(s.stroke) : null; col = f && f[3] > 0 ? f : (st && st[3] > 0 ? st : col); if (col) break; }
        if (!col) continue; col = [col[0], col[1], col[2], col[3] * o];
        const worst = Math.min(...cands.map(b => CR(over(col, b), b)));
        const ctl = isCtl(el);
        if (ctl && !disabled(ctl) && worst < 3 && !img) add({ kind: closeLike(ctl) ? 'close' : 'icon', text: ((ctl.getAttribute('title') || ctl.getAttribute('aria-label') || ctl.textContent || '').trim() || '(icon)').slice(0, 60), sel: sel(el), fg: hx(over(col, cands[0])), bg: hx(cands[0]), ratio: Math.round(worst * 100) / 100, need: 3 });
      }
      const ctl = (el.matches && el.matches('button,input[type=button],input[type=submit],[role=button],.ribbon-item')) ? el : null;
      if (ctl) {
        const d = disabled(ctl); const t = ((ctl.textContent || ctl.value || ctl.getAttribute('title') || '').trim()).slice(0, 60) || '(button)';
        let fg = P(cs.color); const bf = getComputedStyle(ctl, '::before');
        if (fg[3] === 0 && bf.content !== 'none' && P(bf.backgroundColor) && P(bf.backgroundColor)[3] > 0) fg = P(bf.backgroundColor);   /* icon drawn by ::before (mask) */
        const worst = Math.min(...cands.map(b => CR(over([fg[0], fg[1], fg[2], fg[3] * o], b), b)));
        if (!d && (o < 0.6 || cs.cursor === "not-allowed" || worst < 3)) add({ kind: 'looks-disabled', text: t, sel: sel(ctl), extra: 'opacity ' + Math.round(o * 100) / 100 + ', cursor ' + cs.cursor });
        if (d && o >= 0.9 && cs.cursor === 'pointer' && worst >= 4.5) add({ kind: 'looks-enabled', text: t, sel: sel(ctl), extra: 'disabled but full colour, pointer cursor' });
      }
    }
    return out;
  };
})();
