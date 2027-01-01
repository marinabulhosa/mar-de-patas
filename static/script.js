// Atalhos para os elementos da página
const form = document.getElementById("form");
const $ = id => document.getElementById(id);
const campo = nome => form.elements[nome];
const reais = v => Number(v).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });

// Mostra o preço conforme serviço e porte
// Lê o preço guardado na opção escolhida (data-p, data-m, data-g)
function atualizarValor() {
  const op = campo("servico").selectedOptions[0];
  const porte = campo("porte").value.toLowerCase();
  $("valor").textContent = op.value && porte
    ? `Valor: ${reais(op.dataset[porte])} (duração de ${op.dataset.duracao} min)`
    : "Escolha o serviço e o porte para ver o valor.";
}

// Busca no servidor os horários livres do serviço na data escolhida
async function carregarHorarios() {
  const servico = campo("servico").value, data = campo("data").value;
  const lista = campo("hora");
  lista.replaceChildren(new Option("Escolha serviço e data", ""));
  if (!servico || !data) return;
  const resposta = await fetch(`/api/horarios?servico=${servico}&data=${data}`);
  const horas = await resposta.json();
  // ignora resposta antiga se a pessoa já trocou a escolha
  if (servico !== campo("servico").value || data !== campo("data").value) return;
  if (!resposta.ok) return;
  lista.replaceChildren(new Option(horas.length ? "Escolha o horário" : "Sem horários nesse dia", ""));
  horas.forEach(h => lista.add(new Option(h, h)));
}

// Mostra os campos de acordo com a opção de idade escolhida
function trocarIdade() {
  const tipo = campo("tipo_idade").value;
  $("exata").hidden = tipo !== "exata";        // data + idade calculada
  $("estimada").hidden = tipo !== "estimada";  // anos e meses
  campo("nascimento").required = tipo === "exata";
  calcularIdade();
}

// Calcula anos e meses completos a partir da data de nascimento
function calcularIdade() {
  const texto = campo("nascimento").value;
  let resultado = "";
  if (texto) {
    const [ano, mes, dia] = texto.split("-").map(Number);
    const hoje = new Date();
    let meses = (hoje.getFullYear() - ano) * 12 + (hoje.getMonth() + 1 - mes);
    if (hoje.getDate() < dia) meses--;         // o mês atual ainda não completou
    if (meses >= 0) resultado = `${Math.floor(meses / 12)} ano(s) e ${meses % 12} mês(es)`;
  }
  $("idade_calculada").value = resultado;
}
campo("nascimento").addEventListener("input", calcularIdade);


// Liga cada campo à função que reage à mudança dele
campo("servico").addEventListener("change", () => { atualizarValor(); carregarHorarios(); });
campo("porte").addEventListener("change", atualizarValor);
campo("data").addEventListener("change", carregarHorarios);
campo("tipo_idade").addEventListener("change", trocarIdade);

// Ao enviar, primeiro mostra o resumo (nada é salvo ainda)
form.addEventListener("submit", e => {
  e.preventDefault();
  const op = campo("servico").selectedOptions[0];
  const data = campo("data").value.split("-").reverse().join("/");
  $("texto").textContent = [
    `Serviço: ${op.text}`, `Quando: ${data} às ${campo("hora").value}`,
    `Pet: ${campo("pet").value}`, `Dono: ${campo("tutor").value}`,
    `Valor: ${reais(op.dataset[campo("porte").value.toLowerCase()])}`
  ].join("\n");
  $("resumo").showModal();
});

// Fecha a janela sem gravar nada
$("voltar").addEventListener("click", () => $("resumo").close());

// Confirmação: envia os dados para o servidor gravar
$("confirmar").addEventListener("click", async () => {
  $("confirmar").disabled = true;  // evita clique duplo
  try {
    const resposta = await fetch("/api/agendar", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(Object.fromEntries(new FormData(form)))
    });
    const r = await resposta.json();
    $("aviso").textContent = resposta.ok
      ? `Agendamento nº ${r.codigo} confirmado. Valor: ${reais(r.valor)}.` : r.erro;
    if (resposta.ok) { form.reset(); trocarIdade(); atualizarValor(); }
    carregarHorarios();
  } catch {
    $("aviso").textContent = "Sem conexão com o servidor. Tente de novo.";
  } finally {
    $("resumo").close();
    $("confirmar").disabled = false;
  }
});

// ---------- Lista de raças conforme a espécie ----------
const RACAS = {
  Cachorro: ["Beagle", "Border Collie", "Boxer", "Buldogue Francês", "Buldogue Inglês", "Chihuahua",
    "Chow Chow", "Cocker Spaniel", "Dachshund (salsicha)", "Dálmata", "Doberman", "Golden Retriever",
    "Husky Siberiano", "Labrador", "Lhasa Apso", "Maltês", "Pastor Alemão", "Pinscher", "Pit Bull",
    "Poodle", "Pug", "Rottweiler", "Schnauzer", "Shih Tzu", "Spitz Alemão (Lulu)", "Yorkshire"],
  Gato: ["Angorá", "Bengal", "British Shorthair", "Maine Coon", "Persa", "Ragdoll",
    "Siamês", "Sphynx"],
  Outro: []
};

// Recria as opções: vazio, "Não sei" e SRD primeiro, depois as raças e "Outra raça"
function trocarRacas() {
  const especie = campo("especie").value;
  const lista = campo("raca");
  lista.replaceChildren(new Option("Escolha (opcional)", ""), new Option("Não sei", "Não sei"));
  if (especie !== "Outro") lista.add(new Option("SRD (sem raça definida / vira-lata)", "SRD"));
  RACAS[especie].forEach(raca => lista.add(new Option(raca, raca)));
  lista.add(new Option("Outra raça", "Outra"));
}

campo("especie").addEventListener("change", trocarRacas);
// Depois de um agendamento o formulário é limpo: espera o reset e refaz a lista
form.addEventListener("reset", () => setTimeout(trocarRacas));
trocarRacas();  // preenche a lista ao abrir a página
