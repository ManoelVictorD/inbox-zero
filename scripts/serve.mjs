/**
 * serve.mjs — servidor estático mínimo (só para desenvolvimento local e
 * para o console-check). Serve SOMENTE docs/ (o que o Pages publica) em
 * 127.0.0.1. Auditoria 12/12 (passadas 3/4, gap 2.2): antes, sem docs/
 * ele servia a raiz do repo (GET /.git/config e /package.json respondiam
 * 200) e não validava o Host — um site com DNS rebinding para 127.0.0.1
 * lia as respostas. Agora: sem docs/ ele falha fechado pedindo o build;
 * Host fora de {127.0.0.1, localhost, [::1]} recebe 403; dotfiles são
 * negados (exceto .well-known/security.txt); o caminho resolvido tem que
 * ficar dentro de docs/ (inclusive após seguir symlink).
 */
import { createServer } from "node:http";
import { readFile, realpath } from "node:fs/promises";
import { join, extname, resolve, sep } from "node:path";
import { existsSync } from "node:fs";

const RAIZ = new URL("..", import.meta.url).pathname;
const BASE = join(RAIZ, "docs");
if (!existsSync(join(BASE, "index.html"))) {
  console.error("docs/index.html não existe.");
  process.exit(1);
}
const BASE_REAL = await realpath(BASE);
const TIPOS = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".txt": "text/plain; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
};
const HOSTS_OK = new Set(["127.0.0.1", "localhost", "[::1]"]);

function hostPermitido(host) {
  if (typeof host !== "string" || host === "") return false;
  // Remove a porta (mas preserva [::1] com porta: "[::1]:4173").
  const semPorta = host.startsWith("[")
    ? host.slice(0, host.indexOf("]") + 1)
    : host.split(":")[0];
  return HOSTS_OK.has(semPorta.toLowerCase());
}

const porta = Number(process.argv[2] || 4173);
const servidor = createServer(async (req, res) => {
  try {
    if (!hostPermitido(req.headers.host)) {
      res.writeHead(403);
      res.end("forbidden");
      return;
    }
    if (req.method !== "GET" && req.method !== "HEAD") {
      res.writeHead(405);
      res.end("method not allowed");
      return;
    }
    const caminho = decodeURIComponent(new URL(req.url, "http://127.0.0.1").pathname);
    const relativo = caminho === "/" ? "index.html" : caminho.replace(/^\/+/, "");
    const segmentos = relativo.split("/");
    const dotfile = segmentos.some(
      (s, i) => s.startsWith(".") && !(i === 0 && s === ".well-known"),
    );
    if (dotfile || segmentos.includes("..")) {
      res.writeHead(404);
      res.end("not found");
      return;
    }
    const arquivo = resolve(BASE, relativo);
    if (arquivo !== BASE && !arquivo.startsWith(BASE + sep)) {
      res.writeHead(404);
      res.end("not found");
      return;
    }
    const real = await realpath(arquivo);
    if (real !== BASE_REAL && !real.startsWith(BASE_REAL + sep)) {
      res.writeHead(404);
      res.end("not found");
      return;
    }
    const conteudo = await readFile(real);
    res.writeHead(200, { "content-type": TIPOS[extname(real)] ?? "application/octet-stream" });
    res.end(req.method === "HEAD" ? undefined : conteudo);
  } catch {
    res.writeHead(404);
    res.end("not found");
  }
});

servidor.listen(porta, "127.0.0.1", () => {
  console.log(`inbox-zero (docs/) em http://127.0.0.1:${porta}/`);
});
