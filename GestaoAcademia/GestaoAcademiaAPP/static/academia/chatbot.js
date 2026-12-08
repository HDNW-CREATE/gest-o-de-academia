/* ===== Iron — mascote-assistente da IronFit =====
   Chat simples (sem IA): entende palavras-chave e leva a pessoa
   direto para a tela certa (cadastrar aluno, máquina, pagamento...). */
(function () {
  "use strict";

  var cfgEl = document.getElementById("iron-bot-config");
  var raiz = document.getElementById("iron-bot");
  if (!cfgEl || !raiz) return;
  var cfg = {};
  try { cfg = JSON.parse(cfgEl.textContent) || {}; } catch (e) { cfg = {}; }
  if (typeof cfg !== "object") cfg = {};
  cfg.acoes = Array.isArray(cfg.acoes) ? cfg.acoes : [];

  var botao = document.getElementById("iron-bot-botao");
  var janela = document.getElementById("iron-bot-janela");
  var msgs = document.getElementById("iron-bot-msgs");
  var form = document.getElementById("iron-bot-form");
  var campo = document.getElementById("iron-bot-texto");
  var balao = document.getElementById("iron-bot-balao");
  var rosto = raiz.getAttribute("data-rosto");

  var acoes = {};
  cfg.acoes.forEach(function (a) { acoes[a.id] = a; });
  var modoAluno = cfg.modo === "aluno";
  var FRASE_PENDENTES = modoAluno ? "Vou te mostrar seus pagamentos… 🔎" : "Separando quem está com pagamento em aberto… 🔎";
  function fraseAbrir(a) {
    if (modoAluno) return "Já te levo lá! Abrindo <b>" + a.rotulo.replace(/^Ver /, "") + "</b>… 💪";
    return "Bora! Abrindo <b>" + a.rotulo.toLowerCase() + "</b>… 💪";
  }

  // Palavras que o Iron reconhece para cada cadastro (sem acento, minúsculas)
  var PALAVRAS = {
    aluno: ["aluno", "alunos", "aluna", "cliente", "inscrever", "dados", "cpf", "perfil", "cadastro"],
    equipamento: ["maquina", "maquinas", "equipamento", "equipamentos", "aparelho", "aparelhos",
                  "esteira", "bike", "bicicleta", "haltere", "halteres", "anilha", "supino", "leg"],
    matricula: ["matricula", "matriculas", "matricular", "inscricao"],
    pagamento: ["pagamento", "pagamentos", "mensalidade", "mensalidades", "pagar", "pagou",
                "recebimento", "cobranca", "dinheiro", "receita"],
    aula: ["aula", "aulas", "agendar"],
    presenca: ["presenca", "presencas", "chamada", "falta", "faltas", "frequencia"],
    avaliacao: ["avaliacao", "avaliacoes", "imc", "peso", "medidas", "bioimpedancia"],
    turma: ["turma", "turmas"],
    instrutor: ["instrutor", "instrutores", "professor", "professora", "personal", "treinador"],
    funcionario: ["funcionario", "funcionarios", "colaborador", "equipe", "recepcionista"],
    plano: ["plano", "planos"],
    modalidade: ["modalidade", "modalidades", "pilates", "crossfit", "spinning", "musculacao", "yoga"],
    horario: ["horario", "horarios", "grade"],
    endereco: ["endereco", "enderecos", "rua", "bairro", "cidade"],
    cargo: ["cargo", "cargos", "funcao"]
  };
  var VER = /\b(ver|veja|listar|lista|mostrar|mostra|consultar|buscar|procurar|quais|quantos|quantas|abrir|todos|todas)\b/;
  var PENDENTE = /(pendente|atrasad|em aberto|devendo|inadimplen|nao pagou|cobrar)/;

  function semAcento(t) {
    return t.toLowerCase().normalize("NFD").replace(new RegExp("[" + String.fromCharCode(0x300) + "-" + String.fromCharCode(0x36f) + "]", "g"), "");
  }

  // ---------------- Mensagens ----------------
  function rolar() { msgs.scrollTop = msgs.scrollHeight; }

  function falaBot(html, opcoes) {
    var linha = document.createElement("div");
    linha.className = "iron-msg bot";
    linha.innerHTML = '<img src="' + rosto + '" alt="" width="28" height="28"><div class="iron-bolha"></div>';
    linha.querySelector(".iron-bolha").innerHTML = html;
    msgs.appendChild(linha);
    if (opcoes && opcoes.length) {
      var caixa = document.createElement("div");
      caixa.className = "iron-opcoes";
      opcoes.forEach(function (o) {
        var b = document.createElement("button");
        b.type = "button";
        b.className = "iron-chip" + (o.secundario ? " sec" : "");
        b.textContent = o.texto;
        b.addEventListener("click", function () { falaUsuario(o.texto); o.acao(); });
        caixa.appendChild(b);
      });
      msgs.appendChild(caixa);
    }
    rolar();
  }

  function falaUsuario(texto) {
    var linha = document.createElement("div");
    linha.className = "iron-msg eu";
    var bolha = document.createElement("div");
    bolha.className = "iron-bolha";
    bolha.textContent = texto;
    linha.appendChild(bolha);
    msgs.appendChild(linha);
    rolar();
  }

  function digitando(depois) {
    var d = document.createElement("div");
    d.className = "iron-msg bot";
    d.innerHTML = '<img src="' + rosto + '" alt="" width="28" height="28"><div class="iron-bolha iron-digitando"><i></i><i></i><i></i></div>';
    msgs.appendChild(d);
    rolar();
    setTimeout(function () { d.remove(); depois(); }, 450);
  }

  function ir(url, frase) {
    digitando(function () {
      falaBot(frase + ' <a href="' + url + '">Abrir agora →</a>');
      setTimeout(function () { window.location.href = url; }, 900);
    });
  }

  // ---------------- Menus ----------------
  function opcaoAcao(a) {
    return { texto: a.icone + " " + a.rotulo, acao: function () { ir(a.add, fraseAbrir(a)); } };
  }

  function menuPrincipal(saudacao) {
    var ops = cfg.acoes.filter(function (a) { return a.atalho && a.add; }).map(opcaoAcao);
    ops.push({ texto: modoAluno ? "⏳ Tenho algo em aberto?" : "⏳ Pagamentos em aberto", acao: function () { ir(cfg.pendentes, FRASE_PENDENTES); } });
    ops.push({ texto: "➕ Mais opções", secundario: true, acao: maisOpcoes });
    falaBot(saudacao || "O que vamos fazer agora?", ops);
  }

  function maisOpcoes() {
    digitando(function () {
      var ops = cfg.acoes.filter(function (a) { return !a.atalho && a.add; }).map(opcaoAcao);
      if (cfg.outro) ops.push({ texto: "🔀 " + cfg.outroRotulo, secundario: true, acao: function () { ir(cfg.outro, "Indo pra lá!"); } });
      if (cfg.inicio) ops.push({ texto: "🏠 Página inicial", secundario: true, acao: function () { ir(cfg.inicio, "Voltando para o início…"); } });
      falaBot("Também posso te ajudar com:", ops);
    });
  }

  // ---------------- Entender o que a pessoa escreveu ----------------
  function responder(texto) {
    var t = semAcento(texto);
    var palavras = t.split(/[^a-z0-9]+/);

    if (PENDENTE.test(t)) return ir(cfg.pendentes, FRASE_PENDENTES);
    if (/\b(obrigad|valeu|vlw|tmj)/.test(t)) return digitando(function () { falaBot("Tamo junto! Supere seus limites! 💪🦍"); });
    if (/^(oi|ola|eai|e ai|opa|bom dia|boa tarde|boa noite|hey|salve)\b/.test(t) && palavras.length <= 3) {
      return digitando(function () { menuPrincipal("Fala, campeão! 👊 O que vamos fazer?"); });
    }

    // descobre qual cadastro a pessoa citou
    var achado = null, melhor = 0;
    Object.keys(PALAVRAS).forEach(function (id) {
      if (!acoes[id]) return;
      var pontos = PALAVRAS[id].filter(function (p) { return palavras.indexOf(p) !== -1; }).length;
      if (pontos > melhor) { melhor = pontos; achado = acoes[id]; }
    });

    if (achado) {
      var nome = achado.rotulo.replace(/^(Adicionar|Novo|Nova|Registrar|Agendar|Lançar) /, "");
      if (VER.test(t) && achado.lista && !modoAluno) return ir(achado.lista, "Abrindo a lista de <b>" + nome + "</b>… 📋");
      return ir(achado.add, fraseAbrir(achado));
    }

    digitando(function () {
      menuPrincipal(cfg.naoEntendi || "Hmm, não entendi 🤔. Tenta algo como <i>“adicionar aluno”</i>, <i>“nova máquina”</i> ou <i>“ver pagamentos”</i>. Ou escolhe aqui:");
    });
  }

  // ---------------- Abrir / fechar ----------------
  var iniciado = false;
  function abrir() {
    janela.hidden = false;
    balao.hidden = true;
    botao.setAttribute("aria-expanded", "true");
    raiz.classList.add("aberto");
    guardar("iron-bot-balao", "1");
    if (!iniciado) {
      iniciado = true;
      falaBot("E aí! Eu sou o <b>Iron</b>, mascote da IronFit 🦍💪");
      digitando(function () {
        menuPrincipal(cfg.boasVindas || "Quer <b>adicionar um aluno</b>, <b>cadastrar uma máquina</b> ou outra coisa?");
      });
    }
    setTimeout(function () { campo.focus(); }, 50);
  }
  function fechar() {
    janela.hidden = true;
    botao.setAttribute("aria-expanded", "false");
    raiz.classList.remove("aberto");
    botao.focus();
  }

  function guardar(k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} }
  function lido(k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } }

  botao.addEventListener("click", function () { janela.hidden ? abrir() : fechar(); });
  janela.querySelector(".iron-bot-fechar").addEventListener("click", fechar);
  balao.addEventListener("click", function (e) {
    if (e.target.closest(".iron-bot-balao-fechar")) { balao.hidden = true; guardar("iron-bot-balao", "1"); return; }
    abrir();
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !janela.hidden) fechar(); });
  // qualquer botão da página com data-abrir-iron abre o chat
  document.addEventListener("click", function (e) {
    if (e.target.closest("[data-abrir-iron]")) { e.preventDefault(); abrir(); }
  });

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var texto = campo.value.trim();
    if (!texto) return;
    campo.value = "";
    falaUsuario(texto);
    responder(texto);
  });

  // Balão de convite: aparece uma vez por sessão
  if (!lido("iron-bot-balao")) {
    setTimeout(function () { if (janela.hidden) balao.hidden = false; }, 1200);
  }
})();
