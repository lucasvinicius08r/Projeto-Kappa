// Criar, editar, apagar e enviar histórias.
const comServidor = location.protocol.startsWith("http");
const $ = (id) => document.getElementById(id);
let historias = [];
let editando = null;

async function api(metodo, caminho, dados) {
    const resposta = await fetch(caminho, {
        method: metodo,
        headers: { "Content-Type": "application/json" },
        body: dados ? JSON.stringify(dados) : undefined
    });
    if (resposta.status === 401) location.href = "login.html";
    if (!resposta.ok) throw new Error();
    return resposta.json();
}

function botao(nome, acao) {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = nome;
    b.onclick = () => acao(b);
    return b;
}

// Este arquivo serve às duas telas: o mural e a de escrever.
const noMural = $("lista") !== null;

function ir(pagina) {
    if (comServidor) location.href = pagina;
    else parent.postMessage(pagina, "*");
}

function falar(texto) { $("recado").textContent = texto; }

if (noMural) {

    function el(tipo, texto) {
        const e = document.createElement(tipo);
        e.textContent = texto;
        return e;
    }

    // Mostra só o começo do texto, com reticências no final.
    function resumo(texto, limite) {
        const letras = Array.from(texto || "");
        return letras.length > limite ? letras.slice(0, limite).join("").trimEnd() + "..." : texto;
    }

    let quemAbriu = null;
    function abrir(h, cartao) {
        quemAbriu = cartao;
        $("folha-titulo").textContent = h.titulo || "Sem título";
        $("folha-data").textContent = h.criada ? h.criada.split("-").reverse().join("/") : "";
        $("folha-texto").textContent = h.texto;
        $("folha-fundo").hidden = false;
        $("folha").scrollTop = 0;
        $("folha").focus();
    }
    function fechar() {
        $("folha-fundo").hidden = true;
        if (quemAbriu) quemAbriu.focus();
    }
    $("folha-fechar").onclick = fechar;
    $("folha-fundo").onclick = (e) => { if (e.target === $("folha-fundo")) fechar(); };
    addEventListener("keydown", (e) => {
        if ($("folha-fundo").hidden) return;
        if (e.key === "Escape") fechar();
        // Com a folha aberta, o foco fica nela (não vai para o mural por trás).
        else if (e.key === "Tab") { e.preventDefault(); $("folha-fechar").focus(); }
    });

    function mostrar() {
        const busca = $("busca").value.trim().toLowerCase();
        const origem = [...historias].sort((a, b) => (b.fixada || 0) - (a.fixada || 0));
        $("lista").replaceChildren(...origem
            .filter((h) => (h.titulo + " " + h.texto).toLowerCase().includes(busca))
            .map((h) => {
                const nota = el("article", "");
                nota.className = "nota" + (h.cor ? " c-" + h.cor : "");
                const abrirBotao = document.createElement("button");
                abrirBotao.type = "button";
                abrirBotao.className = "abrir";
                abrirBotao.setAttribute("aria-haspopup", "dialog");
                abrirBotao.textContent = (h.fixada ? "📌 " : "") + (resumo(h.titulo, 60) || "Sem título");
                abrirBotao.onclick = () => abrir(h, abrirBotao);
                const titulo = document.createElement("h2");
                titulo.append(abrirBotao);
                nota.append(titulo, el("p", resumo(h.texto, 140)));
                const data = h.criada ? h.criada.split("-").reverse().join("/") : "";
                nota.append(el("small", data));
                const acoes = el("div", "");
                acoes.append(
                    botao("Editar", () => editar(h)),
                    botao(h.fixada ? "Desafixar" : "Fixar", () => marcar(h, "fixada")),
                    botao("Apagar", (b) => apagar(h, b)));
                nota.append(acoes);
                // Com o mouse, tocar no cartão também abre; pelo teclado, use o título.
                nota.onclick = (e) => { if (!e.target.closest("button")) abrir(h, abrirBotao); };
                return nota;
            }));
    }

    async function carregar() {
        if (!comServidor) return mostrar();
        // O controller já entrega as histórias dentro da página.
        const inicial = $("dados-historias");
        if (inicial) {
            historias = JSON.parse(inicial.textContent);
            return mostrar();
        }
        try {
            historias = await api("GET", "/api/historias");
            mostrar();
        } catch {
            falar("Não consegui carregar as histórias.");
        }
    }

    function editar(h) {
        if (comServidor) return ir("historias.html#" + h.id);
        parent.postMessage({ para: "historias.html", editar: h }, "*");
        ir("historias.html");
    }

    async function marcar(h, marca) {
        const valor = !h[marca];
        try {
            if (comServidor) await api("PUT", "/api/historias/" + h.id + "/marca", { marca, valor });
            h[marca] = valor;
            mostrar();
        } catch {
            falar("Não consegui alterar.");
        }
    }

    async function apagar(h, b) {
        if (b.textContent !== "Confirmar?") {
            b.textContent = "Confirmar?";
            return;
        }
        try {
            if (comServidor) await api("DELETE", "/api/historias/" + h.id);
            historias = historias.filter((x) => x.id !== h.id);
            falar("");
            mostrar();
        } catch {
            falar("Não consegui apagar.");
        }
    }

    $("busca").oninput = mostrar;
    $("nova").onclick = () => {
        if (!comServidor) parent.postMessage({ para: "historias.html", editar: null }, "*");
        ir("historias.html");
    };
    $("sair").onclick = async () => {
        if (comServidor) await api("POST", "/api/sair", {});
        ir("login.html");
    };

    if (comServidor) {
        carregar();
    } else {
        addEventListener("message", (e) => {
            const h = e.data.salvar;
            if (!h) return;
            const antiga = historias.find((x) => x.id === h.id);
            if (antiga) Object.assign(antiga, h);
            else historias.unshift({ ...h, criada: new Date().toLocaleDateString("en-CA") });
            mostrar();
        });
    }
} else {
    function contar() {
        $("letras").textContent = $("texto").value.length + " / 5000";
        $("letras-titulo").textContent = $("titulo").value.length + " / 500";
    }

    function preencher(h) {
        $("form-historia").reset();
        editando = h ? h.id : null;
        if (h) {
            $("titulo").value = h.titulo;
            $("texto").value = h.texto;
            $("cor").value = h.cor || "";
        }
        $("criar").textContent = h ? "Salvar" : "Criar";
        falar("");
        contar();
    }

    async function salvar() {
        const dados = {
            titulo: $("titulo").value.trim(),
            texto: $("texto").value.trim(),
            cor: $("cor").value
        };
        if (!dados.texto) return falar("Escreva sua história primeiro.");
        try {
            if (!comServidor) {
                const historia = { ...dados, id: editando ?? Date.now() };
                parent.postMessage({ para: "mural.html", salvar: historia }, "*");
            } else if (editando === null) {
                await api("POST", "/api/historias", dados);
            } else {
                await api("PUT", "/api/historias/" + editando, dados);
            }
            preencher(null);
            ir("mural.html");
        } catch {
            falar("Não consegui salvar.");
        }
    }

    $("texto").oninput = contar;
    $("titulo").oninput = contar;
    $("voltar").onclick = () => ir("mural.html");
    $("form-historia").onsubmit = (e) => { e.preventDefault(); salvar(); };

    if (!comServidor) {
        $("criar").type = "button";
        $("criar").onclick = salvar;
        addEventListener("message", (e) => {
            if ("editar" in e.data) preencher(e.data.editar);
        });
    } else if (location.hash) {
        const id = Number(location.hash.slice(1));
        api("GET", "/api/historias")
            .then((lista) => preencher(lista.find((h) => h.id === id) || null))
            .catch(() => falar("Não consegui abrir a história."));
    }
}

// A caixa cresce junto com o texto e Ctrl + Enter salva.
const caixa = $("texto");
if (caixa) {
    caixa.addEventListener("input", () => {
        if (caixa.scrollHeight > caixa.clientHeight) caixa.style.height = caixa.scrollHeight + 4 + "px";
    });
    caixa.addEventListener("keydown", (e) => {
        if ((e.ctrlKey || e.metaKey) && e.key === "Enter") $("criar").click();
    });
}
