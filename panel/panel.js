/* Panel StreamDeck — cliente. ES5 a proposito: Chrome 34 (Android 4.2.2) no
   tiene let/const, arrow functions ni fetch. Nada de dependencias. */

(function () {
  'use strict';

  var TOKEN_KEY = 'streamdeck.token';
  var state = {
    token: '',
    host: '',
    pages: [],
    pageIndex: 0,
    active: false,
    busy: false
  };

  function $(id) { return document.getElementById(id); }

  function tokenFromUrl() {
    var found = '';
    var query = window.location.search.replace(/^\?/, '').split('&');
    for (var i = 0; i < query.length; i++) {
      var pair = query[i].split('=');
      if (pair[0] === 't') { found = decodeURIComponent(pair[1] || ''); }
    }
    return found;
  }

  function api(method, path, body, done) {
    var xhr = new XMLHttpRequest();
    var url = path + (path.indexOf('?') === -1 ? '?' : '&') + 't=' + encodeURIComponent(state.token);
    xhr.open(method, url, true);
    xhr.timeout = 8000;
    xhr.setRequestHeader('X-StreamDeck-Token', state.token);
    if (body) { xhr.setRequestHeader('Content-Type', 'application/json'); }
    xhr.onreadystatechange = function () {
      if (xhr.readyState !== 4) { return; }
      var data = null;
      try { data = JSON.parse(xhr.responseText); } catch (e) { data = null; }
      done(xhr.status, data);
    };
    xhr.ontimeout = function () { done(0, null); };
    xhr.onerror = function () { done(0, null); };
    xhr.send(body ? JSON.stringify(body) : null);
  }

  function toast(text) {
    var box = $('toast');
    box.innerHTML = text;
    box.className = 'show';
    window.clearTimeout(toast.timer);
    toast.timer = window.setTimeout(function () { box.className = ''; }, 1800);
  }

  function setConn(active, reason) {
    var el = $('conn');
    state.active = active;
    el.className = active ? 'ok' : 'off';
    el.innerHTML = active ? 'conectado' : 'sin ordenador';
    el.title = reason || '';
  }

  function page() { return state.pages[state.pageIndex]; }

  function renderStatus() {
    $('host').innerHTML = state.host || 'desconocido';
    var p = page();
    $('page-title').innerHTML = p ? p.title : '';
  }

  function render() {
    var p = page();
    var grid = $('grid');
    grid.innerHTML = '';
    renderStatus();
    if (!p) { return; }

    var byslot = {};
    for (var i = 0; i < p.buttons.length; i++) { byslot[p.buttons[i].slot] = p.buttons[i]; }

    for (var slot = 1; slot <= 12; slot++) {
      var btn = byslot[slot] || { id: 'hueco-' + slot, label: '—', hint: 'sin definir', disabled: true };
      grid.appendChild(makeKey(slot, btn));
    }
    placeToast();
  }

  /* El aviso se coloca sobre el borde inferior de la rejilla: anclado al fondo
     de la pagina quedaba fuera de la zona visible en esta tablet. */
  function placeToast() {
    var grid = $('grid');
    var toast = $('toast');
    var alto = grid.offsetHeight || 0;
    var arriba = (grid.offsetTop || 0) + alto - 46;
    toast.style.top = (arriba > 40 ? arriba : 40) + 'px';
  }

  function makeKey(slot, btn) {
    var cell = document.createElement('div');
    cell.className = 'btn';
    /* Posicion absoluta: 4 columnas x 3 filas. No depende de flex ni de grid,
       que es lo que falla en los motores viejos. */
    var col = (slot - 1) % 4;
    var fila = Math.floor((slot - 1) / 4);
    cell.style.left = (col * 25) + '%';
    cell.style.top = (fila * 33.3333) + '%';

    var key = document.createElement('div');
    key.className = 'key' + (btn.disabled ? ' disabled' : '') + (btn.icon ? ' has-icon' : '');
    key.setAttribute('data-id', btn.id);
    key.setAttribute('data-slot', slot);

    if (btn.icon) {
      var ico = document.createElement('img');
      ico.className = 'ico';
      ico.src = 'icons/' + btn.icon + '.png';
      key.appendChild(ico);
    }

    var label = document.createElement('div');
    label.className = 'label';
    label.innerHTML = btn.label || '';
    key.appendChild(label);

    if (btn.hint && !btn.icon) {
      var hint = document.createElement('div');
      hint.className = 'hint';
      hint.innerHTML = btn.hint;
      key.appendChild(hint);
    }

    cell.appendChild(key);
    if (!btn.disabled) { attach(key, btn); }
    return cell;
  }

  function attach(key, btn) {
    var fired = false;
    var fire = function (ev) {
      if (ev) { ev.preventDefault(); }
      if (fired) { return; }
      fired = true;
      window.setTimeout(function () { fired = false; }, 800);
      onPress(key, btn);
    };
    /* Un solo camino de eventos: si hay pantalla tactil, touchstart; si no,
       click. Con los dos, un toque disparaba la accion dos veces. */
    if ('ontouchstart' in window) {
      key.addEventListener('touchstart', fire, false);
    } else {
      key.addEventListener('click', fire, false);
    }
  }

  function flash(key, cls) {
    key.className = key.className.replace(/ (pending|ok|error)/g, '');
    key.className += ' ' + cls;
    if (cls !== 'pending') {
      window.setTimeout(function () {
        key.className = key.className.replace(/ (pending|ok|error)/g, '');
      }, 700);
    }
  }

  function onPress(key, btn) {
    var action = btn.action || {};

    if (action.type === 'page.goto') { gotoPage(action.page); return; }
    if (action.type === 'page.back') { gotoPage('principal'); return; }

    if (state.busy) { return; }
    state.busy = true;
    flash(key, 'pending');

    api('POST', '/api/press', { id: btn.id }, function (code, data) {
      state.busy = false;
      if (code === 200 && data && data.result === 'ok') {
        flash(key, 'ok');
        toast((btn.label || btn.id) + ': ' + (data.detail || 'ok'));
      } else {
        flash(key, 'error');
        var why = (data && data.detail) ? data.detail : ('sin respuesta del agente (' + code + ')');
        toast('Error: ' + why);
      }
    });
  }

  function gotoPage(pageId) {
    for (var i = 0; i < state.pages.length; i++) {
      if (state.pages[i].id === pageId) { state.pageIndex = i; render(); return true; }
    }
    return false;
  }

  function poll() {
    api('GET', '/api/status', null, function (code, data) {
      if (code === 200 && data) {
        state.host = data.host;
        setConn(data.active, data.dock);
        renderStatus();
      } else {
        setConn(false, 'agente no responde (' + code + ')');
      }
      window.setTimeout(poll, 3000);
    });
  }

  function boot() {
    state.token = tokenFromUrl();
    if (state.token) {
      try { window.localStorage.setItem(TOKEN_KEY, state.token); } catch (e) { /* modo privado */ }
    } else {
      try { state.token = window.localStorage.getItem(TOKEN_KEY) || ''; } catch (e) { state.token = ''; }
    }
    if (!state.token) {
      setConn(false, 'falta el token');
      toast('Falta el token en la URL (?t=…)');
      return;
    }
    api('GET', '/api/config', null, function (code, data) {
      if (code !== 200 || !data) {
        setConn(false, 'no se pudo cargar la configuracion (' + code + ')');
        toast('No se pudo cargar la configuración (' + code + ')');
        return;
      }
      state.host = data.host || '';
      state.pages = data.pages || [];
      state.pageIndex = 0;
      render();
      poll();
    });
  }

  /* Chrome 34 en tablet: sin barra de direcciones oculta, pero al menos que no
     haya zoom por doble toque ni rebote de scroll. */
  document.addEventListener('touchmove', function (ev) { ev.preventDefault(); }, false);
  window.onload = boot;
})();
