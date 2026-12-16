// Painel do perfil: abre ao tocar na foto e deixa trocar o nome de usuário uma vez.
// Os dados (nome, e-mail, telefone...) já chegam preenchidos pela página.
(function () {
    const $ = (id) => document.getElementById(id);
    const avatar = $("avatar");
    const painel = $("perfil");
    if (!avatar || !painel) return;

    function mostrarPainel(mostrar) {
        painel.hidden = !mostrar;
        avatar.setAttribute("aria-expanded", String(mostrar));
    }

    avatar.onclick = () => mostrarPainel(painel.hidden);

    // Esc fecha o painel (a não ser que uma história esteja aberta por cima).
    document.addEventListener("keydown", (e) => {
        const historiaAberta = $("folha-fundo") && !$("folha-fundo").hidden;
        if (e.key === "Escape" && !painel.hidden && !historiaAberta) {
            mostrarPainel(false);
            avatar.focus();
        }
    });

    const recado = $("p-recado");
    const botao = $("trocar-usuario");
    const campo = $("novo-usuario");
    const JA_TROCOU = "Você já trocou seu nome de usuário.";

    function nomeTrocado(nome) {
        $("p-nome").textContent = nome;
        $("arroba-nome").textContent = "@" + nome;
        $("form-usuario").hidden = true;
        recado.textContent = JA_TROCOU;
        $("p-nome").tabIndex = -1;
        $("p-nome").focus();
    }

    async function trocar() {
        const nome = campo.value.replace(/@/g, "").trim();
        if (!nome) return;
        // Só dá para trocar uma vez, então pede um segundo toque.
        if (botao.textContent !== "Confirmar?") {
            botao.textContent = "Confirmar?";
            return;
        }
        botao.textContent = "Trocar";
        let resposta;
        try {
            resposta = await fetch("/api/usuario", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ nome })
            });
        } catch {
            recado.textContent = "Não foi possível trocar.";
            return;
        }
        if (resposta.status === 401) {          // a sessão acabou: volta para o login
            location.href = "login.html";
            return;
        }
        if (!resposta.ok) {
            const { resultado } = await resposta.json().catch(() => ({}));
            if (resultado === "ja_trocou") {
                $("form-usuario").hidden = true;
                recado.textContent = JA_TROCOU;
                return;
            }
            recado.textContent = resultado === "repetido"
                ? "Já existe uma conta com esse nome de usuário."
                : resultado === "igual"
                    ? "Esse já é o seu nome de usuário."
                    : "Não foi possível trocar.";
            return;
        }
        nomeTrocado(nome);
    }

    botao.onclick = trocar;
    $("form-usuario").onsubmit = (e) => { e.preventDefault(); trocar(); };
    campo.oninput = () => { botao.textContent = "Trocar"; };
})();
