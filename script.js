const form = document.querySelector("#formulario");
const sexo = form.elements.sexo;
const idade = form.elements.idade;
const erro = document.querySelector("#erro");
const aviso = document.querySelector("#aviso");
const status = document.querySelector("#status");
const campos = ["percentual", "soma", "densidade"];
let timer;
let revisao = 0;
const format = (n, digits) => n.toLocaleString("pt-BR", {
  minimumFractionDigits: digits, maximumFractionDigits: digits
});

function limparResultado(mensagem = "Preencha todos os campos para calcular automaticamente.") {
  campos.forEach(id => document.getElementById(id).textContent = "—");
  erro.hidden = true;
  aviso.hidden = true;
  status.textContent = mensagem;
}

async function calcular() {
  const atual = ++revisao;
  limparResultado("Calculando...");
  try {
    const resposta = await fetch("/calcular", {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify(Object.fromEntries(new FormData(form)))
    });
    const dados = await resposta.json();
    if (atual !== revisao) return;
    if (!resposta.ok) throw new Error(dados.erro || "Não foi possível calcular.");
    document.querySelector("#percentual").textContent = format(dados.percentual, 1) + "%";
    document.querySelector("#soma").textContent = format(dados.soma, 2) + " mm";
    document.querySelector("#densidade").textContent = format(dados.densidade, 5) + " g/mL";
    status.textContent = "Estimativa calculada com o protocolo selecionado.";
    aviso.textContent = dados.aviso;
    aviso.hidden = !dados.aviso;
  } catch(e) {
    if (atual !== revisao) return;
    limparResultado("Confira os dados informados.");
    erro.textContent = e.message;
    erro.hidden = false;
  }
}

function programar() {
  ++revisao;
  clearTimeout(timer);
  idade.max = sexo.value === "feminino" ? "55" : "61";
  limparResultado();
  if (form.checkValidity()) timer = setTimeout(calcular, 350);
}

form.addEventListener("input", programar);
form.addEventListener("submit", e => {
  e.preventDefault();
  clearTimeout(timer);
  if (form.reportValidity()) calcular();
});
form.addEventListener("reset", () => {
  ++revisao;
  clearTimeout(timer);
  limparResultado();
  idade.max = "61";
});
