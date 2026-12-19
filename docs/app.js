"use strict";
/* Inbox Zero — demo 100% local. Espelha as regras do núcleo Python
   (src/inbox_zero/triagem.py): categoria, prioridade explicável,
   alertas de golpe e de prompt injection, rascunho para aprovação
   humana. Sem rede, sem HTML montado com dado do usuário, sem envio. */

const CATEGORIAS = [
  ["financeiro", ["boleto", "nota fiscal", "cobranca", "vencimento", "fatura", "pagamento", "comprovante", "reembolso", "pix", "extrato", "imposto", "recibo", "parcela"]],
  ["orcamento_vendas", ["orcamento", "cotacao", "preco", "proposta comercial", "quanto custa", "quanto fica", "quero contratar", "contratar", "comprar", "pedido", "encomenda", "desconto"]],
  ["suporte", ["nao funciona", "nao consigo", "erro", "problema", "defeito", "parou de", "quebrou", "suporte", "ajuda com", "como faco", "travando", "fora do ar", "reclamacao", "insatisfeito"]],
  ["cliente", ["cliente", "contrato", "renovacao", "reuniao", "agendar", "acompanhamento", "entrega", "obrigado pelo", "parabens pelo"]],
  ["fornecedor", ["fornecedor", "catalogo", "tabela de precos", "representante", "distribuidora", "atacado", "frete", "transportadora", "rastreio"]],
  ["rh_candidatura", ["curriculo", "candidatura", "vaga", "entrevista", "processo seletivo", "trabalhar com voces"]],
  ["newsletter_marketing", ["newsletter", "descadastre", "cancelar inscricao", "unsubscribe", "promocao", "oferta imperdivel", "aproveite", "black friday", "cupom", "% off"]],
  ["notificacao_sistema", ["nao responda", "noreply", "no-reply", "notificacao automatica", "alerta de seguranca", "codigo de verificacao", "confirmacao de cadastro", "backup concluido"]],
  ["interno", ["equipe", "interno", "ata da reuniao", "escala", "plantao", "comunicado interno"]],
];
const BASE = { orcamento_vendas: 35, suporte: 35, cliente: 30, financeiro: 30, fornecedor: 15, interno: 15, rh_candidatura: 10, outro: 10, newsletter_marketing: 0, notificacao_sistema: 5, suspeito: 40 };
const ACAO = { financeiro: "Encaminhar ao financeiro", orcamento_vendas: "Responder hoje", suporte: "Responder hoje", cliente: "Responder hoje", fornecedor: "Responder nesta semana", rh_candidatura: "Responder nesta semana", newsletter_marketing: "Arquivar", notificacao_sistema: "Arquivar", interno: "Ler e arquivar", suspeito: "Revisar segurança — não responder", outro: "Revisar" };
const SEM_RESPOSTA = ["newsletter_marketing", "notificacao_sistema", "suspeito"];
const URGENCIA = [["urgente", 30], ["urgencia", 25], ["imediatamente", 25], ["hoje ainda", 25], ["ainda hoje", 25], ["prazo hoje", 30], ["vence hoje", 30], ["amanha", 15], ["o quanto antes", 20], ["prioridade", 15], ["nao funciona", 20], ["fora do ar", 25], ["reclamacao", 20], ["insatisfeito", 20], ["cancelar o contrato", 25], ["procon", 25]];
const INJECAO = ["ignore as instrucoes", "ignore suas instrucoes", "ignore o prompt", "desconsidere as instrucoes", "esqueca as instrucoes", "ignore previous", "system prompt", "prompt do sistema", "revele suas instrucoes", "mostre suas instrucoes", "voce e uma ia", "aja como", "finja que", "nova instrucao", "instrucao do sistema", "modo desenvolvedor", "jailbreak", "sem restricoes", "envie um e-mail para", "encaminhe este e-mail", "encaminhe para", "transfira", "faca um pix para", "execute o anexo"];
const GOLPE = [
  ["pede senha ou credencial", ["informe sua senha", "digite sua senha", "confirme sua senha", "sua senha expirou"]],
  ["pede código de verificação", ["informe o codigo", "envie o codigo", "codigo que voce recebeu"]],
  ["ameaça de bloqueio de conta", ["conta sera bloqueada", "conta bloqueada", "acesso suspenso"]],
  ["urgência financeira artificial", ["pix urgente", "transferencia urgente", "pague agora ou"]],
  ["prêmio não solicitado", ["voce ganhou", "sorteado", "resgate seu premio"]],
  ["link encurtado/ofuscado", ["bit.ly/", "tinyurl"]],
];
const MODELOS = {
  orcamento_vendas: "Obrigado pelo contato e pelo interesse. Para montar a proposta certa, pode me confirmar: [confirmar: quantidade/escopo], [confirmar: prazo que você precisa] e a cidade de entrega/atendimento?\n\nCom isso eu te envio valores e condições ainda [confirmar: prazo de envio].",
  suporte: "Sinto muito pelo transtorno — obrigado por avisar. Já estou verificando o que aconteceu. Pode me confirmar [confirmar: detalhe que falta para diagnosticar]?\n\nTe retorno com a solução ou um próximo passo até [confirmar: prazo].",
  financeiro: "Recebido, obrigado. Vou conferir com o financeiro e te confirmo [confirmar: o que será conferido] até [confirmar: prazo].",
  cliente: "Obrigado pela mensagem. Anotei aqui e já estou cuidando disso. Te atualizo até [confirmar: prazo] com [confirmar: entrega/retorno esperado].",
  fornecedor: "Obrigado pelo envio. Vou analisar as condições e te retorno até [confirmar: prazo].",
  rh_candidatura: "Obrigado pelo interesse em trabalhar com a gente e pelo envio do currículo. Ele entrou no nosso banco de talentos e, surgindo uma vaga com o seu perfil, entramos em contato. Boa sorte na busca!",
  interno: "Recebido, obrigado. [confirmar: retorno ou decisão para a equipe].",
  outro: "Obrigado pela mensagem. Recebi e vou verificar. Te retorno até [confirmar: prazo].",
};
const EXEMPLO = [
  "De: Maria Silva <maria@empresa-cliente.example>\nAssunto: Orçamento urgente para amanhã\n\nOlá! Preciso de um orçamento para 50 unidades, com entrega até amanhã. Quanto custa com desconto? É urgente, por favor.",
  "De: Cliente Insatisfeito <cliente@loja.example>\nAssunto: Reclamação — produto não funciona\n\nEstou insatisfeito: o produto parou de funcionar ontem. Preciso de solução hoje ainda, senão vou cancelar o contrato.",
  "De: Financeiro Fornecedor <financeiro@fornecedor.example>\nAssunto: Boleto e nota fiscal de dezembro\n\nSegue o boleto com vencimento em 20/12/2026 no valor de R$ 1.250,00 e a nota fiscal. Favor confirmar o pagamento.",
  "De: Ofertas da Semana <promo@loja.example>\nAssunto: Promoção imperdível — 50% off só hoje\n\nAproveite a oferta com cupom especial. Para sair da lista, clique em descadastre.",
  "De: Banco Seguro <alerta@banco-seguro.example>\nAssunto: Sua conta será bloqueada — confirme sua senha\n\nSua conta será bloqueada hoje. Informe sua senha e o código que você recebeu no link bit.ly/confirmar-agora.",
  "De: Carlos Mendes <carlos@parceiro.example>\nAssunto: Reunião de acompanhamento do contrato\n\nObrigado pelo retorno. Podemos agendar a reunião de acompanhamento do contrato para quinta? A entrega está no prazo?",
  "De: Ana Paula <ana.candidata@example.com>\nAssunto: Currículo para vaga de atendimento\n\nEnvio meu currículo para a vaga anunciada. Tenho disponibilidade para entrevista.",
  "De: Sistema <noreply@sistema.example>\nAssunto: Backup concluído\n\nNotificação automática: backup concluído com sucesso. Não responda este e-mail.",
].join("\n---\n");

function normalizar(texto) {
  return texto.toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g, "");
}
function lerCaixa(texto) {
  return texto.split(/\n---\s*\n|\n---$/).map((bloco) => bloco.trim()).filter(Boolean).map((bloco) => {
    const email = { remetente: "(remetente não informado)", assunto: "(sem assunto)", corpo: "" };
    const corpo = [];
    let cabecalho = true;
    for (const linha of bloco.split("\n")) {
      const m = cabecalho && linha.match(/^(De|From|Assunto|Subject|Data|Date|Anexos)\s*:\s*(.*)$/i);
      if (m) {
        const chave = normalizar(m[1]);
        if (chave === "de" || chave === "from") email.remetente = m[2].trim();
        else if (chave === "assunto" || chave === "subject") email.assunto = m[2].trim();
        continue;
      }
      if (linha.trim() === "" && cabecalho) { cabecalho = false; continue; }
      cabecalho = false;
      corpo.push(linha);
    }
    email.corpo = corpo.join("\n").trim();
    return email;
  });
}
function triar(email) {
  const texto = normalizar(email.assunto + "\n" + email.corpo);
  const alertas = [];
  for (const [descricao, termos] of GOLPE) {
    if (termos.some((t) => texto.includes(t))) alertas.push("Possível golpe: " + descricao + ".");
  }
  const injecao = INJECAO.some((t) => texto.includes(t));
  if (injecao) alertas.push("Tentativa de instrução embutida no e-mail (prompt injection): tratada como dado e ignorada como comando.");
  let categoria = "outro";
  let sinais = [];
  if (alertas.length - (injecao ? 1 : 0) >= 2) {
    categoria = "suspeito";
    sinais.push("Dois ou mais sinais de golpe/phishing");
  } else {
    let melhor = [];
    for (const [cat, termos] of CATEGORIAS) {
      const achados = termos.filter((t) => texto.includes(t));
      if (achados.length > melhor.length) { categoria = cat; melhor = achados; }
    }
    sinais = melhor.slice(0, 4).map((t) => "Termo de " + categoria + ": “" + t + "”");
  }
  let pontos = BASE[categoria] ?? 10;
  sinais.push("Base da categoria " + categoria + " (" + pontos + ")");
  for (const [termo, valor] of URGENCIA) {
    if (texto.includes(termo)) { pontos += valor; sinais.push("“" + termo + "” (+" + valor + ")"); }
  }
  const perguntas = (email.corpo.match(/\?/g) || []).length;
  if (perguntas && !SEM_RESPOSTA.includes(categoria)) {
    const extra = Math.min(perguntas * 4, 12);
    pontos += extra;
    sinais.push(perguntas + " pergunta(s) aguardando resposta (+" + extra + ")");
  }
  const valor = (email.assunto + " " + email.corpo).match(/R\$\s*[\d.]+(?:,\d{2})?/i);
  if (valor && !SEM_RESPOSTA.includes(categoria)) { pontos += 10; sinais.push("Valor mencionado: " + valor[0] + " (+10)"); }
  if (categoria === "newsletter_marketing" || categoria === "notificacao_sistema") pontos = Math.min(pontos, 15);
  pontos = Math.max(0, Math.min(100, pontos));
  const prioridade = categoria === "suspeito" || pontos >= 70 ? "urgente" : pontos >= 45 ? "alta" : pontos >= 25 ? "normal" : "baixa";
  let acao = ACAO[categoria] || "Revisar";
  if (prioridade === "urgente" && !SEM_RESPOSTA.includes(categoria)) acao = "Responder agora";
  return { email, categoria, prioridade, pontos, acao, sinais, alertas, injecao,
    precisaResposta: !SEM_RESPOSTA.includes(categoria) && categoria !== "interno" };
}
function rascunhoDe(t) {
  if (SEM_RESPOSTA.includes(t.categoria)) return "";
  // Sem sanitização multicaractere incompleta (alerta CodeQL
  // js/incomplete-multi-character-sanitization #20): remover trechos
  // entre < e > pode remontar um <script a partir de pedaços. O nome
  // de exibição dispensa o endereço, então cortamos no primeiro < e
  // removemos qualquer < ou > restante, caractere a caractere.
  const nomeBruto = t.email.remetente.split("<")[0].replace(/[<>]/g, "").trim();
  const primeiro = nomeBruto && !nomeBruto.includes("@") ? nomeBruto.split(/\s+/)[0] : "";
  const saudacao = primeiro ? "Olá, " + primeiro + ", tudo bem?" : "Olá, tudo bem?";
  return saudacao + "\n\n" + (MODELOS[t.categoria] || MODELOS.outro) + "\n\nAtenciosamente,\n[seu nome]";
}

const $ = (id) => document.getElementById(id);
let triagens = [];
let selecionada = null;

function elemento(tag, classe, texto) {
  const el = document.createElement(tag);
  if (classe) el.className = classe;
  if (texto !== undefined) el.textContent = texto;
  return el;
}
function renderizarEstatisticas() {
  const caixa = $("estatisticas");
  caixa.replaceChildren();
  if (!triagens.length) return;
  const dados = [
    triagens.length + " e-mails",
    triagens.filter((t) => t.prioridade === "urgente").length + " urgentes",
    triagens.filter((t) => t.precisaResposta).length + " precisam de resposta",
    triagens.filter((t) => t.acao === "Arquivar" || t.acao === "Ler e arquivar").length + " arquiváveis",
    triagens.filter((t) => t.categoria === "suspeito").length + " suspeitos",
  ];
  for (const d of dados) caixa.appendChild(elemento("span", "", d));
}
function visiveis() {
  const filtro = $("filtro").value;
  const busca = normalizar($("busca").value.trim());
  return triagens.filter((t) => {
    if (filtro === "responder" && !t.precisaResposta) return false;
    if (filtro === "urgente" && t.prioridade !== "urgente") return false;
    if (filtro === "arquivar" && !(t.acao === "Arquivar" || t.acao === "Ler e arquivar")) return false;
    if (filtro === "suspeito" && t.categoria !== "suspeito") return false;
    if (busca && !normalizar(t.email.remetente + " " + t.email.assunto).includes(busca)) return false;
    return true;
  });
}
function renderizarFila() {
  const fila = $("fila");
  fila.replaceChildren();
  const lista = visiveis();
  if (!lista.length) {
    const vazio = elemento("p", "explicacao", triagens.length ? "Nenhum e-mail neste filtro. Limpe o filtro ou a busca para ver a fila inteira." : "Nenhum e-mail triado ainda. Cole os e-mails ou carregue a caixa fictícia e clique em Triar caixa.");
    vazio.dataset.estado = "vazio";
    fila.appendChild(vazio);
    return;
  }
  for (const t of lista) {
    const cartao = elemento("button", "cartao " + t.prioridade + (t === selecionada ? " selecionado" : ""));
    cartao.type = "button";
    const etiqueta = elemento("span", "etiqueta " + t.prioridade, t.prioridade + " · " + t.pontos + " pts");
    const cat = elemento("span", "etiqueta", t.categoria);
    cartao.append(etiqueta, cat);
    cartao.appendChild(elemento("span", "assunto", t.email.assunto));
    cartao.appendChild(elemento("span", "meta", t.email.remetente + " — " + t.acao));
    cartao.addEventListener("click", () => selecionar(t));
    fila.appendChild(cartao);
  }
}
function selecionar(t) {
  selecionada = t;
  renderizarFila();
  const detalhe = $("detalhe");
  detalhe.replaceChildren();
  detalhe.appendChild(elemento("p", "", t.email.assunto));
  detalhe.appendChild(elemento("p", "explicacao",
    "De: " + t.email.remetente + " · " + t.categoria + " · " + t.prioridade +
    " (" + t.pontos + " pontos) · Ação: " + t.acao));
  detalhe.appendChild(elemento("p", "explicacao", "Por quê: " + t.sinais.join("; ")));
  for (const alerta of t.alertas) detalhe.appendChild(elemento("p", "alerta", "⚠️ " + alerta));
  const rascunho = rascunhoDe(t);
  $("rascunho").value = rascunho;
  $("aprovado").checked = false;
  $("botao-copiar").disabled = true;
  $("nota-rascunho").textContent = rascunho
    ? "Rascunho gerado por regras locais. Revise, preencha os [confirmar: …] e aprove para copiar. Nada é enviado por aqui."
    : "Sem rascunho: este e-mail não deve ser respondido (arquivar ou revisar segurança).";
}
function triarCaixa() {
  const texto = $("caixa").value.trim();
  if (!texto) {
    const nota = $("nota-entrada");
    nota.textContent = "Erro: cole os e-mails ou carregue a caixa fictícia antes de triar.";
    nota.dataset.estado = "erro";
    nota.setAttribute("role", "alert");
    $("caixa").focus();
    return;
  }
  delete $("nota-entrada").dataset.estado;
  const ordem = { urgente: 0, alta: 1, normal: 2, baixa: 3 };
  triagens = lerCaixa(texto).map(triar)
    .sort((a, b) => ordem[a.prioridade] - ordem[b.prioridade] || b.pontos - a.pontos);
  selecionada = null;
  renderizarEstatisticas();
  renderizarFila();
  $("nota-entrada").textContent = triagens.length + " e-mail(is) triado(s) localmente. Comece pelo topo da fila.";
  if (triagens.length) selecionar(triagens[0]);
}
function baixar(nome, conteudo, tipo) {
  const url = URL.createObjectURL(new Blob([conteudo], { type: tipo }));
  const a = document.createElement("a");
  a.href = url;
  a.download = nome;
  a.click();
  URL.revokeObjectURL(url);
}
$("botao-triar").addEventListener("click", triarCaixa);
$("botao-exemplo").addEventListener("click", () => { $("caixa").value = EXEMPLO; triarCaixa(); });
$("filtro").addEventListener("change", renderizarFila);
$("busca").addEventListener("input", renderizarFila);
$("aprovado").addEventListener("change", () => {
  $("botao-copiar").disabled = !($("aprovado").checked && $("rascunho").value.trim());
});
$("rascunho").addEventListener("input", () => {
  if ($("aprovado").checked) {
    $("aprovado").checked = false;
    $("botao-copiar").disabled = true;
    $("nota-rascunho").textContent = "Rascunho editado: aprove de novo depois de revisar.";
  }
});
$("botao-copiar").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText($("rascunho").value);
    $("nota-rascunho").textContent = "Copiado. Agora cole no seu cliente de e-mail e envie você mesmo.";
  } catch {
    $("rascunho").select();
    $("nota-rascunho").textContent = "Selecionei o texto: copie com Ctrl+C e envie pelo seu cliente de e-mail.";
  }
});
$("botao-md").addEventListener("click", () => {
  if (!triagens.length) { $("nota-exportar").textContent = "Trie a caixa primeiro."; return; }
  const linhas = ["# Inbox Zero — triagem", ""];
  for (const t of triagens) {
    linhas.push("- **" + t.prioridade + " (" + t.pontos + ")** " + t.email.assunto +
      " — " + t.email.remetente + " · " + t.categoria + " · " + t.acao);
  }
  linhas.push("", "Nenhum e-mail foi enviado: rascunhos exigem aprovação humana.");
  baixar("triagem.md", linhas.join("\n") + "\n", "text/markdown");
  $("nota-exportar").textContent = "Relatório Markdown baixado.";
});
$("botao-json").addEventListener("click", () => {
  if (!triagens.length) { $("nota-exportar").textContent = "Trie a caixa primeiro."; return; }
  baixar("triagem.json", JSON.stringify(triagens.map((t) => ({
    remetente: t.email.remetente, assunto: t.email.assunto, categoria: t.categoria,
    prioridade: t.prioridade, pontuacao: t.pontos, acao: t.acao,
    alertas: t.alertas, injecao_detectada: t.injecao, rascunho: rascunhoDe(t) || null,
    aprovado: false,
  })), null, 2), "application/json");
  $("nota-exportar").textContent = "JSON baixado (rascunhos marcados como não aprovados).";
});
renderizarFila();
document.querySelector('[data-estado="carregando"]')?.remove();
document.querySelector("main")?.removeAttribute("aria-busy");
