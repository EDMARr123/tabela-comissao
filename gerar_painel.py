r"""
Gera a "Tabela Conta Corrente" (painel.html e index.html) a partir de dados_cc.json (extrair_precos.py).

Pedido do Edmar (05/12/2026): a antiga Tabela de Comissão vira uma tabela para o SUPERVISOR. Colunas: código,
produto, peso da caixa, preço do quilo (1ª faixa do Relatório de Preço por Produto/Região), margem ideal (o
supervisor digita) e conta corrente da caixa = preço do quilo x margem x peso da caixa. A margem fica salva só no
aparelho (localStorage). Sem comissão do vendedor.

Uso:  python extrair_precos.py  &&  python gerar_painel.py   (depois git push: GitHub Pages)
"""

import datetime
import json
import os

import categorias

PASTA_BASE = os.path.dirname(os.path.abspath(__file__))
CAMINHO_DADOS = os.path.join(PASTA_BASE, "dados_cc.json")
SAIDAS = [os.path.join(PASTA_BASE, "painel.html"), os.path.join(PASTA_BASE, "index.html")]


def gerar_html(d):
    gerado = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
    for p in d["produtos"]:  # margem estimada por categoria (o supervisor pode trocar)
        p["categoria"] = categorias.categoria(p["produto"])
        p["margem_padrao"] = categorias.margem(p["categoria"])
    dados_json = json.dumps(d["produtos"], ensure_ascii=False)
    fonte = f'Preço do quilo: 1ª faixa ({d["faixa"]}) do Relatório de Preço por Produto/Região · {d["regiao"]} · emitido em {d["emitido"]}'

    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Tabela Conta Corrente — Equipe GYN</title>
<style>
  :root {{
    --bg: #FFFFFF; --surface: #FFFFFF; --surface-2: #F2F3F5; --border: #D9DBE1;
    --ink: #000000; --ink-faint: #3A3D45; --accent: #2F6FEE; --good: #1D9A56; --warn: #B8790C; --bad: #C0392B;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--bg); color: var(--ink);
    font-family: ui-sans-serif, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; -webkit-font-smoothing: antialiased; }}
  .wrap {{ max-width: 1000px; margin: 0 auto; padding: 32px 20px 64px; }}
  header {{ margin-bottom: 20px; }}
  header h1 {{ margin: 0 0 6px; font-size: 26px; font-weight: 800; letter-spacing: -0.01em; }}
  header p {{ margin: 0; color: #D42B2B; font-size: 14px; font-weight: 700; }}
  .barra {{ display: flex; gap: 10px; align-items: center; margin-bottom: 16px; flex-wrap: wrap; }}
  .barra input {{ background: var(--surface); border: 1px solid var(--border); border-radius: 10px; color: var(--ink);
    font-size: 14px; padding: 10px 14px; }}
  .barra #busca {{ flex: 1; min-width: 220px; }}
  .barra input:focus, td input:focus {{ outline: none; border-color: var(--accent); }}
  .barra .contagem {{ color: var(--ink-faint); font-size: 13px; white-space: nowrap; }}
  .todos {{ display: flex; gap: 8px; align-items: center; font-size: 13px; font-weight: 700; color: var(--ink-faint); }}
  .todos input {{ width: 90px; text-align: right; }}
  .btn {{ font: inherit; font-size: 13px; font-weight: 700; border: 1px solid var(--border); border-radius: 10px;
    background: var(--surface-2); padding: 9px 12px; cursor: pointer; }}
  .tabela-wrap {{ background: var(--surface); border: 1px solid var(--border); border-radius: 14px; overflow: auto; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13.5px; min-width: 760px; }}
  thead th {{ position: sticky; top: 0; background: var(--surface-2); text-align: right; padding: 10px 12px;
    font-weight: 700; font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.04em; color: var(--ink-faint);
    border-bottom: 1px solid var(--border); cursor: pointer; white-space: nowrap; }}
  thead th:first-child, thead th:nth-child(2) {{ text-align: left; }}
  thead th:hover {{ color: var(--ink); }}
  thead th .seta {{ font-size: 10px; margin-left: 3px; color: var(--accent); }}
  tbody td {{ padding: 7px 12px; border-bottom: 1px solid var(--border); text-align: right; white-space: nowrap;
    font-weight: 700; color: var(--ink); font-variant-numeric: tabular-nums; }}
  tbody td:first-child, tbody td:nth-child(2) {{ text-align: left; }}
  tbody td:nth-child(2) {{ white-space: normal; min-width: 220px; }}
  tbody tr:hover {{ background: var(--surface-2); }}
  tbody tr:last-child td {{ border-bottom: none; }}
  td input {{ width: 84px; text-align: right; font: inherit; font-weight: 700; border: 1px solid var(--border);
    border-radius: 8px; padding: 6px 8px; background: #FFFBEA; }}
  .destaque {{ color: var(--ink); font-weight: 800; }}
  .destaque.top {{ color: var(--good); }}
  .destaque.bot {{ color: var(--bad); }}
  .vazio {{ color: var(--ink-faint); font-weight: 600; }}
  .barra select {{ background: var(--surface); border: 1px solid var(--border); border-radius: 10px; font-size: 14px; padding: 10px 12px; font-weight: 700; }}
  tr.grupo td {{ background: #17325C; color: #fff; text-align: left; font-size: 14px; font-weight: 800; padding: 10px 12px; }}
  tr.grupo td span {{ font-weight: 600; opacity: .85; margin-left: 8px; font-size: 12.5px; }}
  td input.mudou {{ background: #E8F0FF; border-color: var(--accent); }}
  .neg {{ color: var(--bad); }}
  footer {{ text-align: center; margin-top: 24px; font-size: 11.5px; color: var(--ink-faint); }}
  .aviso {{ background: #FFF6E5; border: 1px solid #F0C766; border-radius: 10px; padding: 12px 16px; margin-bottom: 16px;
    font-size: 13.5px; font-weight: 700; color: var(--warn); }}
  .combo {{ border: 1px solid var(--border); border-radius: 14px; padding: 14px 16px; margin-bottom: 18px; background: #F7F9FE; }}
  .combo h2 {{ margin: 0 0 10px; font-size: 17px; font-weight: 800; }}
  .chips {{ display: flex; flex-wrap: wrap; gap: 8px; }}
  .chip {{ font: inherit; font-size: 14px; font-weight: 700; border: 1.5px solid #17325C; color: #17325C; background: #fff;
    border-radius: 999px; padding: 8px 14px; cursor: pointer; }}
  .chip.on {{ background: #17325C; color: #fff; }}
  .combo-lista {{ margin-top: 12px; }}
  .item {{ display: flex; gap: 10px; align-items: center; background: #fff; border: 1px solid var(--border); border-radius: 10px;
    padding: 10px 12px; margin-bottom: 8px; }}
  .item .info {{ flex: 1; min-width: 0; }}
  .item .sec {{ font-size: 11.5px; font-weight: 700; text-transform: uppercase; color: var(--ink-faint); letter-spacing: .04em; }}
  .item .nome {{ font-size: 14px; font-weight: 700; }}
  .item .val {{ font-size: 15px; font-weight: 800; color: var(--good); white-space: nowrap; }}
  .cod-input {{ width: 118px; margin-left: 6px; font: inherit; font-size: 13px; font-weight: 700; text-transform: none;
    letter-spacing: 0; color: var(--ink); border: 1px solid var(--border); border-radius: 8px; padding: 4px 8px; background: #FFFBEA; }}
  .cod-input:focus {{ outline: none; border-color: var(--accent); }}
  .cod-input.erro {{ border-color: var(--bad); }}
  .cod-erro {{ color: var(--bad); font-size: 12px; font-weight: 700; margin-top: 2px; }}
  .lado {{ display: flex; flex-direction: column; align-items: flex-end; gap: 6px; }}
  .setas {{ display: flex; align-items: center; gap: 6px; }}
  .seta-btn {{ padding: 6px 12px; font-size: 15px; line-height: 1; }}
  .seta-btn:disabled {{ opacity: .35; cursor: default; }}
  .pos {{ font-size: 12px; font-weight: 700; color: var(--ink-faint); min-width: 34px; text-align: center; }}
  .total {{ display: flex; justify-content: space-between; align-items: center; background: #17325C; color: #fff; border-radius: 10px;
    padding: 12px 14px; font-weight: 800; font-size: 16px; }}
  .combo-acoes {{ display: flex; gap: 8px; margin-top: 10px; }}
  .dica {{ color: var(--ink-faint); font-size: 13px; font-weight: 600; margin-top: 10px; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>Tabela Conta Corrente</h1>
  </header>


  <section class="combo" id="combo">
    <h2>Montar combo</h2>
    <div class="chips" id="chips"></div>
    <div class="combo-lista" id="combo-lista"></div>
  </section>

  <div class="barra">
    <select id="depto" aria-label="Departamento"><option value="">Todos os departamentos</option></select>
    <input type="text" id="busca" placeholder="Buscar por código ou produto...">
    <span class="todos">Margem para os filtrados <input type="text" id="todos" inputmode="decimal" placeholder="ex.: 12"> %
      <button class="btn" id="aplicar" type="button">Aplicar</button></span>
    <button class="btn" id="limpar" type="button">Voltar às margens estimadas</button>
    <span class="contagem" id="contagem"></span>
  </div>

  <div class="tabela-wrap">
    <table>
      <thead>
        <tr>
          <th data-col="codigo">Código</th>
          <th data-col="produto">Produto</th>
          <th data-col="peso_caixa">Peso Caixa</th>
          <th data-col="preco_quilo">Preço Quilo</th>
          <th data-col="margem">Margem Ideal</th>
          <th data-col="cc_caixa">Conta Corrente</th>
        </tr>
      </thead>
      <tbody id="corpo"></tbody>
    </table>
  </div>

  <footer>{fonte} · gerado em {gerado}</footer>
</div>

<script>
const DADOS = {dados_json};
const CHAVE = "tabela-cc:margens:v2";  // só as margens que o supervisor trocou
let margens = {{}};
try {{ margens = JSON.parse(localStorage.getItem(CHAVE) || "{{}}") || {{}}; }} catch (e) {{ margens = {{}}; }}
/* 05/12 (Edmar): separado por departamento; dentro de cada um, da maior conta corrente para a menor */
const ORDEM_DEPTOS = ["Corte de frango", "Industrializado", "Suíno", "Bovino", "Batata", "Laticínios", "Vegetais e alho", "Pururuca", "Outros"];
let ordem = {{ col: "cc_caixa", dir: -1 }};  // dentro de cada departamento: maior conta corrente primeiro

function fmtNum(v, c) {{ return Number(v).toLocaleString("pt-BR", {{ minimumFractionDigits: c, maximumFractionDigits: c }}); }}
function fmtMoeda(v) {{ return (v < 0 ? "−" : "") + "R$ " + fmtNum(Math.abs(v), 2); }}
function lerPct(s) {{ s = String(s).replace(/[%\\s]/g, "").replace(",", "."); const v = parseFloat(s); return isFinite(v) ? v : null; }}
function normalizar(s) {{ return String(s).normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").toUpperCase(); }}
function salvar() {{ try {{ localStorage.setItem(CHAVE, JSON.stringify(margens)); }} catch (e) {{}} }}
function mudou(p) {{ return typeof margens[p.codigo] === "number"; }}
function margem(p) {{ if (mudou(p)) return margens[p.codigo]; return typeof p.margem_padrao === "number" ? p.margem_padrao : null; }}
function cc(p) {{ const m = margem(p); return m === null ? null : p.preco_quilo * (m / 100) * p.peso_caixa; }}
function valor(p, col) {{ if (col === "margem") return margem(p); if (col === "cc_caixa") return cc(p); return p[col]; }}
function textoCC(v) {{ return v === null ? "—" : fmtMoeda(v); }}
/* 05/12 (Edmar): em cada departamento, as 5 caixas que mais deixam conta corrente em verde e as 3 que menos deixam
   em vermelho; o resto em preto. Recalcula quando a margem muda. */
let RANK = {{}};
function calcularRank() {{
  RANK = {{}};
  const g = {{}};
  DADOS.forEach(p => {{ const v = cc(p); if (v !== null) (g[p.categoria] = g[p.categoria] || []).push([p.codigo, v]); }});
  Object.values(g).forEach(xs => {{
    xs.sort((a, b) => b[1] - a[1]);
    xs.slice(0, 5).forEach(([c]) => {{ RANK[c] = "top"; }});
    xs.slice(5).slice(-3).forEach(([c]) => {{ RANK[c] = "bot"; }});
  }});
}}
function classeCC(v, cod) {{ return v === null ? "vazio" : "destaque " + (RANK[cod] || ""); }}

function filtrados() {{
  const termo = normalizar(document.getElementById("busca").value.trim()), dep = document.getElementById("depto").value;
  return DADOS.filter(p => (!dep || p.categoria === dep) && ( !termo || normalizar(p.produto).includes(termo) || String(p.codigo).includes(termo) || normalizar(p.categoria).includes(termo)));
}}

function renderizar() {{
  calcularRank();
  if (typeof renderizarCombo === "function" && document.getElementById("chips").children.length) renderizarCombo();
  const linhas = filtrados();
  linhas.sort((a, b) => {{
    const va = valor(a, ordem.col), vb = valor(b, ordem.col);
    if (va === null && vb === null) return 0;
    if (va === null) return 1;            // sem margem vai para o fim
    if (vb === null) return -1;
    if (typeof va === "string") return va.localeCompare(vb) * ordem.dir;
    return (va - vb) * ordem.dir;
  }});
  document.getElementById("contagem").textContent = linhas.length + " produto(s)";
  const grupos = {{}};
  linhas.forEach(p => {{ (grupos[p.categoria] = grupos[p.categoria] || []).push(p); }});
  const pos = n => {{ const k = ORDEM_DEPTOS.indexOf(n); return k < 0 ? 99 : k; }};
  document.getElementById("corpo").innerHTML = Object.keys(grupos).sort((a, b) => pos(a) - pos(b)).map(n => {{
    const ps = grupos[n], mp = ps[0].margem_padrao;
    return `<tr class="grupo"><td colspan="6">${{n}}<span>${{ps.length}} produto(s)${{typeof mp === "number" ? " · margem estimada " + fmtNum(mp, 0) + "%" : ""}}</span></td></tr>` + ps.map(p => {{
      const m = margem(p), v = cc(p);
      return `<tr>
      <td>${{p.codigo}}</td>
      <td>${{p.produto}}</td>
      <td>${{fmtNum(p.peso_caixa, 2)}} kg</td>
      <td>${{fmtMoeda(p.preco_quilo)}}</td>
      <td><input class="${{mudou(p) ? "mudou" : ""}}" data-cod="${{p.codigo}}" inputmode="decimal" placeholder="%" value="${{m === null ? "" : fmtNum(m, 2)}}" aria-label="Margem ideal de ${{p.produto}}"> %</td>
      <td class="${{classeCC(v, p.codigo)}}" data-cc="${{p.codigo}}">${{textoCC(v)}}</td>
    </tr>`;
    }}).join("");
  }}).join("");
  document.querySelectorAll("thead th").forEach(th => {{
    const base = th.textContent.replace(/\\s*[▲▼]\\s*$/, "");
    th.innerHTML = base + (th.dataset.col === ordem.col ? `<span class="seta">${{ordem.dir === 1 ? "▲" : "▼"}}</span>` : "");
  }});
}}

// digitar a margem atualiza só a linha (não reordena enquanto digita)
document.getElementById("corpo").addEventListener("input", e => {{
  const inp = e.target.closest("input[data-cod]"); if (!inp) return;
  const cod = inp.dataset.cod, v = lerPct(inp.value);
  const p0 = DADOS.find(x => String(x.codigo) === cod);
  if (v === null || v === p0.margem_padrao) delete margens[cod]; else margens[cod] = v;
  salvar(); inp.classList.toggle("mudou", cod in margens);
  const p = DADOS.find(x => String(x.codigo) === cod), td = document.querySelector(`td[data-cc="${{cod}}"]`), val = cc(p);
  td.textContent = textoCC(val);
  calcularRank();  // o ranking do departamento pode mudar
  renderizarCombo();
  document.querySelectorAll("td[data-cc]").forEach(t => {{ const q = DADOS.find(x => String(x.codigo) === t.dataset.cc); t.className = classeCC(cc(q), q.codigo); }});
}});
document.getElementById("busca").addEventListener("input", renderizar);
(() => {{ const sel = document.getElementById("depto"), tem = new Set(DADOS.map(p => p.categoria));
  ORDEM_DEPTOS.filter(n => tem.has(n)).forEach(n => sel.append(new Option(n, n)));
  sel.addEventListener("change", renderizar); }})();
document.getElementById("aplicar").addEventListener("click", () => {{
  const v = lerPct(document.getElementById("todos").value); if (v === null) return;
  filtrados().forEach(p => {{ margens[p.codigo] = v; }}); salvar(); renderizar();
}});
document.getElementById("limpar").addEventListener("click", () => {{
  if (!confirm("Voltar todas as margens para a estimativa por categoria?")) return;
  margens = {{}}; salvar(); renderizar();
}});
document.querySelectorAll("thead th").forEach(th => {{
  th.addEventListener("click", () => {{
    const col = th.dataset.col;
    if (ordem.col === col) ordem.dir *= -1;
    else {{ ordem.col = col; ordem.dir = col === "produto" || col === "codigo" ? 1 : -1; }}
    renderizar();
  }});
}});
/* 13/12 (Edmar): combo. O supervisor toca nas seções e a página sugere, de cada uma, o produto que mais deixa conta
   corrente (com a margem atual). As setas ◀ ▶ andam pelos produtos da seção (do melhor para o pior). */
let combo = [];  // [{{ dep, idx }}] na ordem em que as seções foram escolhidas
function melhores(dep) {{
  return DADOS.filter(p => p.categoria === dep && cc(p) !== null).sort((a, b) => cc(b) - cc(a));
}}
function renderizarCombo() {{
  document.querySelectorAll(".chip").forEach(b => b.classList.toggle("on", combo.some(c => c.dep === b.dataset.dep)));
  const el = document.getElementById("combo-lista");
  if (!combo.length) {{ el.innerHTML = '<div class="dica">Toque nas seções para montar o combo.</div>'; return; }}
  let total = 0;
  const itens = combo.map((c, i) => {{
    const ps = melhores(c.dep); if (!ps.length) return "";
    c.idx = Math.min(Math.max(c.idx, 0), ps.length - 1);
    const p = ps[c.idx], v = cc(p); total += v;
    const setas = ps.length > 1 ? `<div class="setas">
        <button class="btn seta-btn" type="button" data-passo="-1" data-i="${{i}}" ${{c.idx === 0 ? "disabled" : ""}} aria-label="Produto anterior">◀</button>
        <span class="pos">${{c.idx + 1}}/${{ps.length}}</span>
        <button class="btn seta-btn" type="button" data-passo="1" data-i="${{i}}" ${{c.idx === ps.length - 1 ? "disabled" : ""}} aria-label="Próximo produto">▶</button></div>` : "";
    return `<div class="item"><div class="info"><div class="sec">${{c.dep}} <input class="cod-input${{c.erro ? " erro" : ""}}" data-cod-i="${{i}}" inputmode="numeric" placeholder="Digitar cód." value="${{c.digitado || ""}}" aria-label="Digitar código do produto de ${{c.dep}}"></div>${{c.erro ? `<div class="cod-erro">${{c.erro}}</div>` : ""}}<div class="nome">${{p.codigo}} · ${{p.produto}}</div></div>
      <div class="lado"><div class="val">${{fmtMoeda(v)}}</div>${{setas}}</div></div>`;
  }}).join("");
  el.innerHTML = itens + `<div class="total"><span>Conta corrente do combo</span><span>${{fmtMoeda(total)}}</span></div>
    <div class="combo-acoes"><button class="btn" type="button" id="limpar-combo">Limpar combo</button></div>`;
}}
(() => {{
  const tem = new Set(DADOS.filter(p => cc(p) !== null).map(p => p.categoria)), box = document.getElementById("chips");
  ORDEM_DEPTOS.filter(n => tem.has(n)).forEach(n => {{
    const b = document.createElement("button"); b.type = "button"; b.className = "chip"; b.dataset.dep = n; b.textContent = n;
    b.addEventListener("click", () => {{
      const k = combo.findIndex(c => c.dep === n);
      if (k >= 0) combo.splice(k, 1); else combo.push({{ dep: n, idx: 0 }});
      renderizarCombo();
    }});
    box.append(b);
  }});
  document.getElementById("combo-lista").addEventListener("click", e => {{
    const o = e.target.closest("[data-passo]");
    if (o) {{ const c = combo[+o.dataset.i]; c.idx += +o.dataset.passo; c.digitado = ""; c.erro = ""; c.idx0 = undefined; renderizarCombo(); return; }}
    if (e.target.id === "limpar-combo") {{ combo = []; renderizarCombo(); }}
  }});
  // 13/12 (Edmar): digitar o código do produto escolhe ele direto na seção
  function aplicarCodigo(e, final) {{
    const inp = e.target.closest("[data-cod-i]"); if (!inp) return;
    const i = +inp.dataset.codI, c = combo[i], cod = inp.value.replace(/\\D/g, "");
    if (!c.digitado && cod) c.idx0 = c.idx;      // guarda o produto de antes de digitar
    c.digitado = cod; c.erro = "";
    if (typeof c.idx0 === "number") c.idx = c.idx0;
    if (cod) {{
      const ps = melhores(c.dep), k = ps.findIndex(p => String(p.codigo) === cod);
      // enquanto digita, só pula se nenhum código maior começa com o que já foi digitado (ex.: 37 x 37544)
      const temMaior = DADOS.some(p => String(p.codigo).length > cod.length && String(p.codigo).startsWith(cod));
      if (k >= 0 && (final || !temMaior)) c.idx = k;
      else if (cod.length >= 4) {{
        const outro = DADOS.find(p => String(p.codigo) === cod);
        if (outro && outro.categoria !== c.dep) c.erro = `Código ${{cod}} é de ${{outro.categoria}}`;
        else if (!DADOS.some(p => String(p.codigo).startsWith(cod))) c.erro = `Código ${{cod}} não encontrado`;
      }}
    }}
    renderizarCombo();
    const novo = document.querySelector(`[data-cod-i="${{i}}"]`);
    if (novo && !final) {{ novo.focus(); novo.setSelectionRange(novo.value.length, novo.value.length); }}
  }}
  document.getElementById("combo-lista").addEventListener("input", e => aplicarCodigo(e, false));
  document.getElementById("combo-lista").addEventListener("keydown", e => {{ if (e.key === "Enter") {{ aplicarCodigo(e, true); e.target.blur && e.target.blur(); }} }});
}})();
renderizarCombo();
renderizar();
</script>
</body>
</html>
'''


def main():
    with open(CAMINHO_DADOS, "r", encoding="utf-8") as f:
        d = json.load(f)
    html = gerar_html(d)
    for caminho in SAIDAS:
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(html)
    print(f"Tabela Conta Corrente: {len(d['produtos'])} produtos -> {', '.join(SAIDAS)}")


if __name__ == "__main__":
    main()
