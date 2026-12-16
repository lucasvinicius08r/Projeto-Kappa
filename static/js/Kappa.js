// Mostra ou esconde a senha ao tocar no olho.
document.querySelectorAll(".olho").forEach(function (botao) {
    botao.addEventListener("click", function () {
        const campo = document.getElementById(botao.dataset.alvo);
        const mostrar = campo.type === "password";

        campo.type = mostrar ? "text" : "password";
        botao.setAttribute("aria-pressed", mostrar);
        botao.setAttribute("aria-label", mostrar ? "esconder senha" : "mostrar senha");
    });
});

// Navegação entre as telas (na prévia não há servidor).
const temServidor = location.protocol.startsWith("http");
function ir(pagina) {
    if (temServidor) location.href = pagina;
    else parent.postMessage(pagina, "*");
}
const entrar = document.getElementById("btnentrar");
// "Entrar" usa o e-mail e a senha já digitados nesta mesma tela.
if (entrar) {
    const recado = document.createElement("p");
    recado.setAttribute("role", "alert");
    recado.style.cssText = "width:100%;text-align:center;font-weight:bold;margin-top:12px";
    entrar.form.append(recado);
    entrar.onclick = () => {
        const email = document.getElementById("email").value.trim();
        const senha = document.getElementById("password").value;
        if (!email || !senha) {
            recado.textContent = "Para entrar, preencha o e-mail e a senha.";
            return;
        }
        recado.textContent = "";
        if (temServidor) {
            entrarNoServidor(email, senha, recado);
        } else if (window.confereConta && window.confereConta()) {
            ir("mural.html");
        } else {
            recado.textContent = "E-mail ou senha incorretos.";
        }
    };
}
const cadastrados = [];  // usado só pela prévia
if (!temServidor) {
    // Na prévia, os cadastros ficam só na memória desta aba.
    addEventListener("message", (e) => { if (e.data.conta) cadastrados.push(e.data.conta); });
    const registrar = document.getElementById("btnregistrar");
    const login = document.getElementById("btnlogin");
    if (login) {
        const falha = document.createElement("p");
        falha.setAttribute("role", "alert");
        login.form.append(falha);
        login.onclick = (e) => {
            e.preventDefault();
            if (confere()) ir("mural.html");
            else falha.textContent = "E-mail ou senha incorretos.";
        };
    }
    function confere() {
        const email = document.getElementById("email").value.trim().toLowerCase();
        const senha = document.getElementById("password").value;
        return cadastrados.some((c) => c.email === email && c.senha === senha);
    }
    window.confereConta = confere;
    if (registrar) {
        const aviso = document.createElement("p");
        aviso.setAttribute("role", "alert");
        aviso.style.cssText = "width:100%;text-align:center;font-weight:bold;margin-top:12px";
        registrar.form.append(aviso);
        registrar.onclick = async (e) => {
            e.preventDefault();
            if (!registrar.form.reportValidity()) return;
            const valor = (id) => document.getElementById(id).value;
            const email = valor("email").trim().toLowerCase();
            const fone = valor("phone").replace(/\D/g, "");
            if (valor("password") !== valor("passconfirmation")) {
                aviso.textContent = "As senhas precisam ser iguais.";
            } else if (await algumRepetido()) {
                aviso.textContent = "";
            } else {
                parent.postMessage({ conta: { usuario: valor("name").trim().toLowerCase(), nome: valor("name").trim(), telefone: valor("phone"), email, fone, senha: valor("password") } }, "*");
                aviso.textContent = "";
                registrar.form.reset();
                ir("mural.html");
            }
        };
    }
}

// Formata o telefone enquanto a pessoa digita: (81) 99999-9999
const telefone = document.getElementById("phone");
if (telefone) {
    telefone.inputMode = "tel";
    telefone.addEventListener("input", () => {
        const n = telefone.value.replace(/\D/g, "");
        if (n.length < 3 || n.length > 11) return;
        const corte = n.length > 10 ? 7 : 6;
        telefone.value = "(" + n.slice(0, 2) + ") " + n.slice(2, corte) +
            (n.length > corte ? "-" + n.slice(corte) : "");
    });
}

// Avisa na hora se as duas senhas são diferentes.
const senha1 = document.getElementById("password");
const senha2 = document.getElementById("passconfirmation");
if (senha2) {
    const conferir = () => {
        const diferentes = senha2.value !== "" && senha1.value !== senha2.value;
        senha2.style.borderBottomColor = diferentes ? "#d00" : "";
        senha2.setCustomValidity(diferentes ? "As senhas precisam ser iguais." : "");
    };
    senha1.addEventListener("input", conferir);
    senha2.addEventListener("input", conferir);
}

// Condições: só continua para o cadastro depois de marcar a caixinha.
const aceito = document.getElementById("aceito");
if (aceito) {
    const continuar = document.getElementById("continuar");
    aceito.addEventListener("change", () => { continuar.disabled = !aceito.checked; });
    continuar.addEventListener("click", () => ir("Kappa.html"));
}

// Contadores: travam no limite e avisam se tentar passar.
[["name", "conta-usuario", "erro-usuario", 12],
 ["secret", "conta-secret", "erro-secret", 10],
 ["palavra", "conta-palavra", "erro-palavra", 10]].forEach(([id, idConta, idErro, limite]) => {
    const campo = document.getElementById(id);
    if (!campo) return;
    const contador = document.getElementById(idConta);
    const erro = document.getElementById(idErro);
    const avisar = (mostrar) => {
        erro.hidden = !mostrar;
        contador.classList.toggle("passou", mostrar);
        campo.style.borderBottomColor = mostrar ? "#c00000" : "";
    };
    const contar = () => {
        // O "@" já aparece na caixa, então não entra no nome nem na contagem.
        if (id === "name" && campo.value.includes("@")) campo.value = campo.value.replace(/@/g, "");
        contador.textContent = campo.value.length + "/" + limite;
        avisar(false);
    };
    // O maxlength bloqueia; aqui só percebemos a tentativa de passar do limite.
    campo.addEventListener("beforeinput", (e) => {
        const selecionado = campo.selectionEnd - campo.selectionStart;
        const novo = e.data || (e.dataTransfer ? e.dataTransfer.getData("text") : "");
        if (campo.value.length - selecionado + novo.length > limite) setTimeout(() => avisar(true));
    });
    campo.addEventListener("input", contar);
    campo.form.addEventListener("reset", () => setTimeout(contar));
    contar();
});

// Entra sem sair da tela: o erro aparece aqui mesmo.
async function entrarNoServidor(email, senha, recado) {
    try {
        const resposta = await fetch("/entrar", {
            method: "POST",
            body: new URLSearchParams({ email, password: senha })
        });
        if (resposta.ok && resposta.redirected) location.href = resposta.url;
        else recado.textContent = "E-mail ou senha incorretos.";
    } catch {
        recado.textContent = "Não consegui falar com o servidor.";
    }
}

const botaoLogin = document.getElementById("btnlogin");
if (botaoLogin && temServidor) {
    const falha = document.createElement("p");
    falha.setAttribute("role", "alert");
    falha.style.cssText = "width:100%;text-align:center;font-weight:bold;color:#c00000";
    botaoLogin.form.append(falha);
    botaoLogin.form.addEventListener("submit", (e) => {
        e.preventDefault();
        entrarNoServidor(document.getElementById("email").value.trim(),
                         document.getElementById("password").value, falha);
    });
}

// Avisa em vermelho, abaixo do campo, se o dado já pertence a uma conta.
let algumRepetido = async () => false;
if (document.getElementById("btnregistrar")) {
    const campos = [
        ["email", "email", "Já existe uma conta com esse e-mail.", (v) => /.+@.+\..+/.test(v)],
        ["phone", "telefone", "Já existe uma conta com esse telefone.", (v) => v.replace(/\D/g, "").length >= 10],
        ["name", "usuario", "Já existe uma conta com esse nome de usuário.", (v) => v.length > 0]
    ].map(([id, chave, , completo]) => ({ entrada: document.getElementById(id), chave, completo }));

    // Uma mensagem só, sem dizer qual dado já está em uso.
    const falhou = document.createElement("p");
    falhou.id = "falha-registro";
    falhou.className = "erro-campo";
    falhou.setAttribute("role", "alert");
    falhou.hidden = true;
    falhou.textContent = "Não foi possível registrar sua conta";
    falhou.style.cssText = "width:100%;max-width:none;margin:12px 0 0;text-align:center";
    document.getElementById("btnregistrar").parentElement.after(falhou);

    const consultar = async () => {
        const dados = {};
        for (const c of campos) {
            const v = c.entrada.value.trim();
            dados[c.chave] = c.completo(v) ? v : "";
        }
        if (temServidor) {
            const resposta = await fetch("/api/conferir", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(dados)
            });
            return resposta.json();
        }
        const fone = dados.telefone.replace(/\D/g, "");
        return {
            email: cadastrados.some((c) => c.email === dados.email.toLowerCase()),
            telefone: cadastrados.some((c) => c.fone === fone),
            usuario: cadastrados.some((c) => c.usuario === dados.usuario.toLowerCase())
        };
    };

    algumRepetido = async () => {
        let repetidos;
        try { repetidos = await consultar(); } catch { return false; }
        const repetido = campos.some((c) => repetidos[c.chave]);
        falhou.hidden = !repetido;
        return repetido;
    };

    for (const c of campos) {
        c.entrada.addEventListener("input", () => { falhou.hidden = true; });
    }

    const formulario = document.getElementById("register-form");
    formulario.addEventListener("submit", async (e) => {
        if (!temServidor) return;
        e.preventDefault();
        formulario.action = "/cadastrar";
        if (!(await algumRepetido())) formulario.submit();
    });
}
