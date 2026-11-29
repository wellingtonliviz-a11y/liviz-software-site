/* Liviz · planta 3D isométrica em SVG (modelo de site "Lançamento imobiliário").
   Cada tipologia é descrita em metros: cômodos (piso), móveis (caixas) e paredes geradas pelos cômodos.
   desenhar(svg, tipo, {rotulos, animar}) monta a maquete; as caixas sobem uma a uma quando animar=true. */
(function (global) {
  "use strict";
  var C = Math.cos(Math.PI / 6), S = 0.5;

  // ---------------------------------------------------------------- tipologias (metros)
  var M = { madeira: "#c79a6d", piso: "#ded6c8", azulejo: "#c9d4da", deck: "#9c7656", grama: "#7fa86b" };
  var TIPOS = {
    A: {
      nome: "Tipo A", resumo: "2 dormitórios · 1 suíte", area: 68, vagas: 1, preco: "R$ 520 mil",
      comodos: [
        ["Sala e jantar", 0, 0, 5.4, 4.8, M.madeira], ["Varanda gourmet", 0, 4.8, 5.4, 2.0, M.deck, "ext"],
        ["Cozinha", 5.4, 0, 4.6, 2.4, M.piso], ["Banho", 5.4, 2.4, 2.0, 1.6, M.azulejo], ["Lavanderia", 7.4, 2.4, 2.6, 1.6, M.piso],
        ["Suíte", 5.4, 4.0, 2.4, 2.8, M.madeira], ["Dormitório", 7.8, 4.0, 2.2, 2.8, M.madeira]],
      moveis: [
        [0.6, 1.5, 2.3, 1.0, 0.03, "#ece2d0"], [0.5, 0.25, 2.4, 0.4, 0.5, "#34343e"], [1.0, 0.3, 1.4, 0.1, 0.62, "#15151b", 0.5],
        [0.5, 2.7, 2.5, 0.9, 0.42, "#56678c"], [0.5, 3.35, 2.5, 0.25, 0.8, "#4b5b7d"], [3.5, 1.1, 1.4, 0.9, 0.75, "#8a5a3b"],
        [3.55, 0.6, 0.45, 0.4, 0.9, "#d9c7ae"], [4.4, 0.6, 0.45, 0.4, 0.9, "#d9c7ae"], [3.55, 2.1, 0.45, 0.4, 0.9, "#d9c7ae"], [4.4, 2.1, 0.45, 0.4, 0.9, "#d9c7ae"],
        [0.2, 5.0, 0.5, 0.5, 0.9, "#4f8a4a"], [1.3, 5.3, 1.2, 0.8, 0.72, "#7a5236"], [4.3, 5.0, 0.9, 0.55, 1.0, "#5d5d63"],
        [5.5, 0.1, 3.6, 0.6, 0.9, "#e9e6e1"], [9.2, 0.1, 0.7, 0.7, 1.8, "#c4c9cd"], [6.6, 1.3, 1.8, 0.7, 0.9, "#f1eee9"],
        [5.5, 2.5, 0.9, 0.9, 0.06, "#9fb6c2"], [6.6, 3.2, 0.4, 0.5, 0.45, "#ffffff"], [6.8, 2.5, 0.5, 0.45, 0.85, "#ffffff"],
        [9.3, 2.5, 0.6, 0.6, 0.85, "#f4f4f4"], [8.5, 2.5, 0.6, 0.5, 0.85, "#e8e8e8"],
        [5.65, 4.25, 1.6, 2.0, 0.5, "#f3eee6"], [5.65, 4.1, 1.6, 0.12, 1.0, "#7a5b45"], [7.2, 4.2, 0.5, 1.8, 1.7, "#a88b6f"],
        [8.0, 4.25, 0.95, 1.9, 0.5, "#f3eee6"], [8.0, 4.1, 0.95, 0.12, 0.9, "#7a5b45"], [9.05, 6.1, 0.85, 0.55, 0.75, "#8a5a3b"]]
    },
    B: {
      nome: "Tipo B", resumo: "3 suítes", area: 104, vagas: 2, preco: "R$ 890 mil",
      comodos: [
        ["Living", 0, 0, 6, 5.2, M.madeira], ["Varanda gourmet", 0, 5.2, 6, 3.2, M.deck, "ext"],
        ["Cozinha", 6, 0, 3.4, 2.6, M.piso], ["Lavanderia", 9.4, 0, 2.6, 2.6, M.piso],
        ["Suíte 1", 6, 2.6, 3.6, 3.0, M.madeira], ["Banho", 9.6, 2.6, 2.4, 1.5, M.azulejo], ["Banho", 9.6, 4.1, 2.4, 1.5, M.azulejo],
        ["Suíte 2", 6, 5.6, 3.0, 2.8, M.madeira], ["Suíte 3", 9, 5.6, 3.0, 2.8, M.madeira]],
      moveis: [
        [0.6, 1.6, 2.8, 1.2, 0.03, "#ece2d0"], [0.6, 0.25, 2.8, 0.4, 0.5, "#34343e"], [1.2, 0.3, 1.6, 0.1, 0.7, "#15151b", 0.5],
        [0.6, 3.1, 3.0, 0.95, 0.42, "#56678c"], [0.6, 3.8, 3.0, 0.25, 0.8, "#4b5b7d"], [3.7, 3.1, 0.95, 0.95, 0.42, "#56678c"],
        [4.0, 0.7, 1.6, 1.0, 0.75, "#8a5a3b"], [4.05, 0.25, 0.45, 0.4, 0.9, "#d9c7ae"], [5.05, 0.25, 0.45, 0.4, 0.9, "#d9c7ae"],
        [4.05, 1.75, 0.45, 0.4, 0.9, "#d9c7ae"], [5.05, 1.75, 0.45, 0.4, 0.9, "#d9c7ae"],
        [0.3, 5.5, 2.4, 0.6, 0.95, "#5d5d63"], [3.0, 6.0, 1.8, 1.0, 0.75, "#7a5236"], [0.2, 7.6, 0.6, 0.6, 0.9, "#4f8a4a"], [5.2, 7.6, 0.6, 0.6, 0.9, "#4f8a4a"],
        [6.1, 0.1, 3.2, 0.6, 0.9, "#e9e6e1"], [7.0, 1.4, 1.8, 0.7, 0.9, "#f1eee9"], [10.6, 0.1, 0.7, 0.7, 1.8, "#c4c9cd"], [9.6, 0.1, 0.6, 0.6, 0.85, "#f4f4f4"],
        [6.3, 2.85, 1.8, 2.0, 0.5, "#f3eee6"], [6.3, 2.7, 1.8, 0.12, 1.0, "#7a5b45"], [8.9, 2.8, 0.55, 2.3, 1.7, "#a88b6f"],
        [9.7, 2.7, 0.9, 0.9, 0.06, "#9fb6c2"], [11.2, 3.4, 0.4, 0.5, 0.45, "#ffffff"], [9.7, 4.2, 0.9, 0.9, 0.06, "#9fb6c2"], [11.2, 4.9, 0.4, 0.5, 0.45, "#ffffff"],
        [6.3, 5.85, 1.6, 2.0, 0.5, "#f3eee6"], [6.3, 5.7, 1.6, 0.12, 1.0, "#7a5b45"], [8.3, 5.8, 0.5, 2.0, 1.7, "#a88b6f"],
        [9.3, 5.85, 1.6, 2.0, 0.5, "#f3eee6"], [9.3, 5.7, 1.6, 0.12, 1.0, "#7a5b45"], [11.2, 7.6, 0.6, 0.6, 0.75, "#8a5a3b"]]
    },
    C: {
      nome: "Cobertura duplex", resumo: "4 suítes · piscina no terraço", area: 236, vagas: 4, preco: "R$ 2,1 mi",
      comodos: [
        ["Living", 0, 0, 7, 5.4, M.madeira], ["Cozinha gourmet", 7, 0, 3.6, 2.8, M.piso], ["Escada", 7, 2.8, 1.8, 2.6, M.piso],
        ["Lavabo", 8.8, 2.8, 1.8, 2.6, M.azulejo], ["Suíte master", 10.6, 0, 3.4, 5.4, M.madeira], ["Terraço com piscina", 0, 5.4, 14, 3.8, M.deck, "ext"]],
      moveis: [
        [0.7, 1.8, 3.2, 1.4, 0.03, "#ece2d0"], [0.7, 0.25, 3.4, 0.45, 0.5, "#34343e"], [1.4, 0.3, 2.0, 0.1, 0.8, "#15151b", 0.5],
        [0.7, 3.6, 3.4, 1.0, 0.42, "#56678c"], [0.7, 4.35, 3.4, 0.25, 0.8, "#4b5b7d"], [4.3, 1.8, 1.0, 1.0, 0.42, "#56678c"],
        [5.0, 3.4, 1.7, 1.0, 0.75, "#8a5a3b"], [7.1, 0.1, 3.4, 0.6, 0.9, "#e9e6e1"], [7.8, 1.5, 2.0, 0.8, 0.9, "#f1eee9"],
        [7.1, 3.0, 1.6, 0.4, 0.2], [7.1, 3.4, 1.6, 0.4, 0.45], [7.1, 3.8, 1.6, 0.4, 0.7], [7.1, 4.2, 1.6, 0.4, 0.95], [7.1, 4.6, 1.6, 0.4, 1.2],
        [9.0, 4.5, 0.4, 0.5, 0.45, "#ffffff"], [9.8, 2.9, 0.6, 0.45, 0.85, "#ffffff"],
        [11.0, 1.3, 2.0, 2.2, 0.5, "#f3eee6"], [11.0, 1.15, 2.0, 0.12, 1.0, "#7a5b45"], [13.3, 0.3, 0.55, 2.6, 1.7, "#a88b6f"],
        [5.6, 5.9, 5.6, 2.6, 0.12, "#4fc3e8"], [0.6, 6.0, 0.8, 1.9, 0.35, "#efe7db"], [1.8, 6.0, 0.8, 1.9, 0.35, "#efe7db"],
        [11.8, 5.8, 1.9, 1.1, 0.75, "#7a5236"], [12.2, 7.6, 1.6, 1.1, 0.95, "#5d5d63"], [3.6, 8.4, 0.6, 0.6, 1.0, "#4f8a4a"], [0.2, 8.5, 0.5, 0.5, 0.9, "#4f8a4a"]]
    }
  };

  // ---------------------------------------------------------------- geometria
  function p(x, y, z, s) { return [(x - y) * C * s, (x + y) * S * s - z * s]; }
  function escurece(hex, f) {
    var n = parseInt(hex.slice(1), 16), r = n >> 16, g = (n >> 8) & 255, b = n & 255;
    return "rgb(" + Math.round(r * f) + "," + Math.round(g * f) + "," + Math.round(b * f) + ")";
  }
  function pts(lista, s) { return lista.map(function (q) { var a = p(q[0], q[1], q[2], s); return a[0].toFixed(1) + "," + a[1].toFixed(1); }).join(" "); }

  function paredes(t) {
    var maxX = 0, maxY = 0, celulas = {}, out = [], st = 0.2;
    t.comodos.forEach(function (c) { maxX = Math.max(maxX, c[1] + c[3]); maxY = Math.max(maxY, c[2] + c[4]); });
    t.comodos.forEach(function (c) {
      if (c[6] === "ext") return;
      var x0 = c[1], y0 = c[2], x1 = c[1] + c[3], y1 = c[2] + c[4], v;
      for (v = x0; v < x1 - 1e-6; v += st) { celulas["h|" + y0.toFixed(1) + "|" + v.toFixed(1)] = 1; celulas["h|" + y1.toFixed(1) + "|" + v.toFixed(1)] = 1; }
      for (v = y0; v < y1 - 1e-6; v += st) { celulas["v|" + x0.toFixed(1) + "|" + v.toFixed(1)] = 1; celulas["v|" + x1.toFixed(1) + "|" + v.toFixed(1)] = 1; }
    });
    // junta células vizinhas em trechos de até 1,2 m (ajuda a ordem de desenho)
    var grupos = {};
    Object.keys(celulas).forEach(function (k) { var a = k.split("|"); (grupos[a[0] + "|" + a[1]] = grupos[a[0] + "|" + a[1]] || []).push(+a[2]); });
    Object.keys(grupos).forEach(function (g) {
      var a = g.split("|"), dir = a[0], fixo = +a[1], vs = grupos[g].sort(function (m, n) { return m - n; }), ini = vs[0], ult = vs[0];
      function fecha(fim) {
        var tras = (dir === "h" && fixo < 0.01) || (dir === "v" && fixo < 0.01);
        var frente = (dir === "h" && Math.abs(fixo - maxY) < 0.01) || (dir === "v" && Math.abs(fixo - maxX) < 0.01);
        var h = tras ? 1.25 : frente ? 0.28 : 1.0, e = 0.12;
        if (dir === "h") out.push([ini, fixo - e / 2, fim - ini, e, h, "#f2efe9"]);
        else out.push([fixo - e / 2, ini, e, fim - ini, h, "#f2efe9"]);
      }
      for (var i = 1; i < vs.length; i++) {
        if (vs[i] - ult > st + 1e-6 || vs[i] - ini >= 1.2) { fecha(ult + st); ini = vs[i]; }
        ult = vs[i];
      }
      fecha(ult + st);
    });
    return out;
  }

  function caixa(b, s) {
    var x = b[0], y = b[1], w = b[2], d = b[3], h = b[4], cor = b[5] || "#d8d2c8", z0 = b[6] || 0, z1 = z0 + h;
    var topo = [[x, y, z1], [x + w, y, z1], [x + w, y + d, z1], [x, y + d, z1]];
    var dir = [[x + w, y, z0], [x + w, y + d, z0], [x + w, y + d, z1], [x + w, y, z1]];
    var esq = [[x, y + d, z0], [x + w, y + d, z0], [x + w, y + d, z1], [x, y + d, z1]];
    return '<polygon points="' + pts(esq, s) + '" fill="' + escurece(cor, 0.72) + '"/>' +
           '<polygon points="' + pts(dir, s) + '" fill="' + escurece(cor, 0.86) + '"/>' +
           '<polygon points="' + pts(topo, s) + '" fill="' + cor + '"/>';
  }

  function desenhar(svg, chave, op) {
    op = op || {};
    var t = TIPOS[chave], s = op.escala || 40, partes = [], minX = 1e9, minY = 1e9, maxX = -1e9, maxY = -1e9;
    function inclui(x, y, z) { var a = p(x, y, z, s); minX = Math.min(minX, a[0]); maxX = Math.max(maxX, a[0]); minY = Math.min(minY, a[1]); maxY = Math.max(maxY, a[1]); }
    t.comodos.forEach(function (c) { inclui(c[1], c[2], 1.3); inclui(c[1] + c[3], c[2], 0); inclui(c[1], c[2] + c[4], 0); inclui(c[1] + c[3], c[2] + c[4], -0.2); });
    // laje
    var W = 0, D = 0; t.comodos.forEach(function (c) { W = Math.max(W, c[1] + c[3]); D = Math.max(D, c[2] + c[4]); });
    partes.push('<g class="pl-laje">' + caixa([-0.15, -0.15, W + 0.3, D + 0.3, 0.2, "#2a2d3e", -0.2], s) + "</g>");
    t.comodos.forEach(function (c) {
      partes.push('<polygon class="pl-piso" points="' + pts([[c[1], c[2], 0], [c[1] + c[3], c[2], 0], [c[1] + c[3], c[2] + c[4], 0], [c[1], c[2] + c[4], 0]], s) + '" fill="' + c[5] + '"/>');
    });
    var caixas = paredes(t).concat(t.moveis.map(function (m) { return m.length >= 6 ? m : m.concat(["#cfc6b8"]); }));
    caixas.sort(function (a, b) { return (a[0] + a[2] / 2 + a[1] + a[3] / 2) - (b[0] + b[2] / 2 + b[1] + b[3] / 2); });
    caixas.forEach(function (b, i) { partes.push('<g class="pl-bx" style="--d:' + Math.round(i * (op.passo || 14)) + 'ms">' + caixa(b, s) + "</g>"); });
    // guarda-corpo de vidro nas áreas externas
    t.comodos.forEach(function (c) {
      if (c[6] !== "ext") return;
      var y = c[2] + c[4], x = c[1], w = c[3], ladoX = c[1] + c[3];
      partes.push('<polygon class="pl-vidro" points="' + pts([[x, y, 0], [x + w, y, 0], [x + w, y, 1.0], [x, y, 1.0]], s) + '"/>');
      if (ladoX >= W - 0.01) partes.push('<polygon class="pl-vidro" points="' + pts([[ladoX, c[2], 0], [ladoX, y, 0], [ladoX, y, 1.0], [ladoX, c[2], 1.0]], s) + '"/>');
    });
    if (op.rotulos !== false) {
      t.comodos.forEach(function (c) {
        var a = p(c[1] + c[3] / 2, c[2] + c[4] / 2, 0, s);
        partes.push('<text class="pl-rot" x="' + a[0].toFixed(1) + '" y="' + a[1].toFixed(1) + '">' + c[0] + "</text>");
      });
    }
    var pad = 14;
    svg.setAttribute("viewBox", [minX - pad, minY - pad, maxX - minX + pad * 2, maxY - minY + pad * 2].map(function (v) { return v.toFixed(0); }).join(" "));
    svg.innerHTML = partes.join("");
    svg.classList.remove("pl-pronto");
    if (op.animar) { void svg.getBoundingClientRect(); requestAnimationFrame(function () { svg.classList.add("pl-pronto"); }); }
    else svg.classList.add("pl-pronto", "pl-sem-anim");
  }

  global.Planta3D = { TIPOS: TIPOS, desenhar: desenhar };
})(window);
