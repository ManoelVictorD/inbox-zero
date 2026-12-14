/**
 * console-check.mjs — verificação A39 (console totalmente silencioso).
 *
 * Abre o site no Chromium headless via CDP (Chrome DevTools Protocol),
 * com o WebSocket embutido do Node, e captura TODA mensagem do console
 * (log, info, warning, error), exceção não tratada e falha de rede —
 * no carregamento E na interação básica: carregar a caixa fictícia e triar (fila de decisão renderizada).
 * Sai com código 1 e a contagem se houver qualquer mensagem; os detalhes
 * vão para o log em claro, numa única linha por achado e com as quebras de
 * linha removidas no registrar() — o texto vem da página, fora do controle
 * do script, e imprimi-lo sem sanitizar permitiria forjar linhas de log
 * (CWE-117 / CodeQL js/log-injection). NADA vai para arquivo: escrever o
 * texto da página em console-findings.json gerava CodeQL
 * js/http-to-file-access #7 (11/12/2026) — o arquivo foi removido.
 *
 * Uso:
 *   node scripts/console-check.mjs [url] [timeoutMs]
 *   CHROMIUM_EXECUTABLE=/caminho/do/chrome node scripts/console-check.mjs <url>
 *
 * Sem dependência externa: usa o binário do sistema ou o
 * chromium_headless_shell do cache do Playwright.
 */
import { spawn } from "node:child_process";
import { existsSync, readdirSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";

function encontrarChromium() {
  const candidatos = [];
  if (process.env.CHROMIUM_EXECUTABLE) candidatos.push(process.env.CHROMIUM_EXECUTABLE);
  try {
    const cache = join(homedir(), ".cache", "ms-playwright");
    for (const entrada of readdirSync(cache)) {
      if (entrada.startsWith("chromium_headless_shell-")) {
        candidatos.push(join(cache, entrada, "chrome-headless-shell-linux64", "chrome-headless-shell"));
      }
      if (entrada.startsWith("chromium-")) {
        candidatos.push(join(cache, entrada, "chrome-linux", "chrome"));
      }
    }
  } catch {
    // sem cache — tenta os binários do sistema
  }
  for (const p of ["/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"]) {
    candidatos.push(p);
  }
  return candidatos.find((p) => p && existsSync(p)) ?? null;
}

const url = process.argv[2] ?? "http://127.0.0.1:43211/";
const timeoutMs = Number(process.argv[3] || 45000);
const ehLocal = (() => {
  try {
    const h = new URL(url).hostname;
    return h === "127.0.0.1" || h === "localhost";
  } catch {
    return false;
  }
})();
// Portas únicas por execução: nunca colidir com outro builder nem com
// um resto de execução anterior. Só valem para URL local.
const portaServidor = String(43200 + Math.floor(Math.random() * 90));
const portaDebug = 9400 + Math.floor(Math.random() * 90);
const urlEfetiva = new URL(url);
if (ehLocal) urlEfetiva.port = portaServidor;
const urlFinal = urlEfetiva.toString();
const executavel = encontrarChromium();
if (!executavel) {
  console.error("FALHOU: nenhum binário Chromium/Chrome encontrado. Defina CHROMIUM_EXECUTABLE.");
  process.exit(2);
}

const esperar = (ms) => new Promise((r) => setTimeout(r, ms));

let servidor = null;
async function garantirServidor() {
  if (!ehLocal) return; // URL remota: nada a subir localmente
  // O servidor sempre sobe nesta execução, na porta única — nunca reusa
  // um servidor alheio que esteja ouvindo na porta padrão.
  servidor = spawn(process.execPath, ["scripts/serve.mjs", portaServidor], {
    cwd: new URL("..", import.meta.url).pathname,
    stdio: "ignore",
  });
  for (let i = 0; i < 30; i++) {
    try {
      const resposta = await fetch(urlFinal, { signal: AbortSignal.timeout(1000) });
      if (resposta.ok) return;
    } catch {
      await esperar(500);
    }
  }
  throw new Error("servidor local não subiu");
}

const achados = [];
const vistos = new Set();
// CWE-117 (CodeQL js/log-injection #6/#8/#9): o texto vem do console da página
// (conteúdo do site, fora do controle do script) — quebras de linha são
// removidas antes de ir para o log, para ninguém forjar linhas de log.
// Os achados são guardados como OBJETOS {origem, texto} (nunca string solta
// em array) e o log lê a propriedade — o padrão dos console-checks da
// agua-justa e da brecha-72h, que o CodeQL aceita. A tentativa anterior
// (string em array + segundo replace junto ao sink, #9) não foi aceita:
// o CodeQL não carrega a sanitização através do array de strings.
function registrar(origem, texto) {
  // Slice ANTES do replace: o CodeQL só reconhece o sanitizador quando o
  // replace é a última operação sobre a string (#10, 12/12/2026 — com
  // .slice() depois do replace o alerta reabriu). Origem também sanitizada:
  // ela carrega tipo/level vindos da página.
  const origemSegura = String(origem).slice(0, 80).replace(/[\r\n]/g, " ");
  const textoSeguro = String(texto).slice(0, 500).replace(/[\r\n]/g, " ");
  const chave = `${origemSegura}|${textoSeguro}`;
  if (vistos.has(chave)) return;
  vistos.add(chave);
  achados.push({ origem: origemSegura, texto: textoSeguro });
}

let chrome = null;
let ws = null;
let codigoSaida = 0;
try {
  await garantirServidor();
  chrome = spawn(executavel, [
    "--headless",
    "--disable-gpu",
    "--no-sandbox",
    `--remote-debugging-port=${portaDebug}`,
    "--remote-debugging-address=127.0.0.1",
    urlFinal,
  ], { stdio: "ignore" });

  let alvo = null;
  for (let i = 0; i < 60; i++) {
    try {
      const lista = await (await fetch(`http://127.0.0.1:${portaDebug}/json/list`, { signal: AbortSignal.timeout(1000) })).json();
      alvo = lista.find((t) => t.type === "page");
      if (alvo) break;
    } catch {
      await esperar(500);
    }
  }
  if (!alvo) throw new Error("não foi possível obter o alvo CDP do Chromium");
  if (!alvo.url.startsWith(urlFinal.replace(/\/$/, ""))) {
    throw new Error(`alvo CDP inesperado: ${alvo.url} (esperado ${urlFinal})`);
  }

  ws = new WebSocket(alvo.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    ws.onopen = resolve;
    ws.onerror = () => reject(new Error("WebSocket CDP falhou"));
    setTimeout(() => reject(new Error("timeout ao conectar no CDP")), 10000);
  });

  let proximoId = 1;
  const pendentes = new Map();
  ws.onmessage = (evento) => {
    const msg = JSON.parse(evento.data);
    if (msg.id && pendentes.has(msg.id)) {
      pendentes.get(msg.id)(msg);
      pendentes.delete(msg.id);
      return;
    }
    if (msg.method === "Runtime.consoleAPICalled") {
      const texto = msg.params.args.map((a) => a.value ?? a.description ?? a.type).join(" ");
      registrar(`console.${msg.params.type}`, texto);
    }
    if (msg.method === "Runtime.exceptionThrown") {
      registrar("exception", msg.params.exceptionDetails?.text ?? JSON.stringify(msg.params.exceptionDetails?.exception?.description ?? msg.params));
    }
    if (msg.method === "Log.entryAdded") {
      const entrada = msg.params.entry;
      if (entrada.level === "error" || entrada.level === "warning") {
        registrar(`log.${entrada.level}`, `${entrada.source}: ${entrada.text} ${entrada.url ?? ""}`);
      }
    }
    if (msg.method === "Network.loadingFailed") {
      registrar("network", `falha ao carregar: ${msg.params.errorText}`);
    }
  };

  function enviar(metodo, params = {}) {
    const id = proximoId++;
    return new Promise((resolve, reject) => {
      pendentes.set(id, (msg) => (msg.error ? reject(new Error(msg.error.message)) : resolve(msg.result)));
      ws.send(JSON.stringify({ id, method: metodo, params }));
      setTimeout(() => reject(new Error(`timeout CDP em ${metodo}`)), 15000);
    });
  }
  async function avaliar(expressao) {
    const r = await enviar("Runtime.evaluate", { expression: expressao, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error(`exceção ao avaliar: ${JSON.stringify(r.exceptionDetails)}`);
    return r.result?.value;
  }

  await enviar("Runtime.enable");
  await enviar("Page.enable");
  await enviar("Log.enable");
  await enviar("Network.enable");

  // O app renderizou? (h1 + botão de exemplo presentes)
  let pronto = false;
  for (let i = 0; i < Math.max(1, Math.floor(timeoutMs / 500)); i++) {
    pronto = await avaliar("!!document.querySelector('h1') && !!document.getElementById('botao-exemplo')");
    if (pronto) break;
    await esperar(500);
  }
  if (!pronto) throw new Error("demo não renderizou (h1/botao-exemplo ausentes)");
  const titulo = await avaliar("document.querySelector('h1').textContent");
  if (!titulo.includes("Inbox")) throw new Error("h1 inesperado");
  // Interação básica: caixa fictícia -> triagem -> fila renderizada.
  await avaliar("document.getElementById('botao-exemplo').click(); 'exemplo ok'");
  await esperar(300);
  const fila = await avaliar("document.getElementById('fila').children.length");
  if (!(fila > 0)) throw new Error("fila vazia após triar caixa fictícia");
  await esperar(500);
} catch (erro) {
  console.error(`console-check: ${erro.message}`);
  if (achados.length === 0) codigoSaida = 2;
} finally {
  try {
    if (ws) ws.close();
  } catch {
    // fechar o socket é melhor esforço
  }
  if (chrome) chrome.kill();
  if (servidor) servidor.kill();
}

if (achados.length > 0) {
  // CWE-117 (CodeQL js/log-injection #6/#8/#9): os achados contêm texto do
  // console da página, mas o registrar() já removeu as quebras de linha e
  // truncou a 500 caracteres; o log lê a propriedade do objeto, sem nova
  // manipulação da string junto ao sink (padrão agua-justa/brecha-72h).
  // NADA vai para arquivo: escrever o texto da página em
  // console-findings.json gerava CodeQL js/http-to-file-access #7 (11/12/2026).
  for (const a of achados.slice(0, 20)) {
    console.error("ACHADO:", JSON.stringify({ origem: String(a.origem).slice(0, 80), texto: String(a.texto).slice(0, 500) }));
  }
  if (achados.length > 20) {
    console.error(`... e mais ${achados.length - 20} achado(s)`);
  }
  console.error(`CONSOLE NÃO SILENCIOSO (${achados.length} ${achados.length === 1 ? "mensagem" : "mensagens"})`);
  codigoSaida = 1;
} else if (codigoSaida === 0) {
  console.log(`console silencioso: 0 mensagens em ${urlFinal} (carregamento + caixa fictícia + triagem)`);
}
process.exit(codigoSaida);
