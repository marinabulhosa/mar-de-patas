"""Servidor da agenda: entrega a página e responde às requisições."""
# Ferramentas para datas, flask para o servidor e o módulo do banco
from datetime import date, datetime, time, timedelta
from flask import Flask, jsonify, render_template, request
import banco

app = Flask(__name__)
banco.iniciar()  # garante que o banco existe

ABRE, FECHA = time(9), time(18)  # horário de funcionamento


def horarios_livres(con, servico, dia):
    """Lista os inícios possíveis, de 30 em 30 min, sem choque na mesma área."""
    if dia.weekday() == 6 or dia < date.today():  # domingo ou data passada
        return []
    inicio = datetime.combine(dia, ABRE)
    limite = datetime.combine(dia, FECHA)
    duracao = timedelta(minutes=servico["duracao"])
    livres = []
    while inicio + duracao <= limite:  # o serviço precisa terminar antes de fechar
        fim = inicio + duracao
        # Dois intervalos se cruzam quando um começa antes do outro terminar
        ocupado = con.execute(
            "SELECT 1 FROM agendamento WHERE area=? AND inicio<? AND fim>?",
            (servico["area"], fim.isoformat(), inicio.isoformat())).fetchone()
        if not ocupado and inicio > datetime.now():
            livres.append(inicio.strftime("%H:%M"))
        inicio += timedelta(minutes=30)
    return livres


def buscar_servico(con, servico_id):
    """Retorna o serviço escolhido ou gera erro."""
    s = con.execute("SELECT * FROM servico WHERE id=?", (servico_id,)).fetchone()
    if not s:
        raise ValueError("Escolha um serviço válido.")
    return s


# Página inicial: busca os serviços e monta o HTML
@app.get("/")
def pagina():
    con = banco.conectar()
    servicos = con.execute("SELECT * FROM servico ORDER BY id").fetchall()
    con.close()
    return render_template("index.html", servicos=servicos, hoje=date.today().isoformat())


# Rota consultada pelo navegador para listar horários livres
@app.get("/api/horarios")
def api_horarios():
    con = banco.conectar()
    try:
        servico = buscar_servico(con, request.args.get("servico"))
        dia = date.fromisoformat(request.args.get("data", ""))
        return jsonify(horarios_livres(con, servico, dia))
    except ValueError:
        return jsonify(erro="Serviço ou data inválidos."), 400
    # Fecha a conexão mesmo se der erro
    finally:
        con.close()


# Rota que recebe o formulário, valida e grava o agendamento
@app.post("/api/agendar")
def api_agendar():
    d = request.get_json(silent=True) or {}
    txt = lambda campo: str(d.get(campo) or "").strip()  # limpa espaços
    con = banco.conectar()
    try:
        # 1) Validação no servidor (nunca confiar só no navegador)
        for campo in ("tutor", "telefone", "endereco", "pet", "especie"):
            if not txt(campo):
                raise ValueError("Preencha todos os campos obrigatórios.")
        if txt("porte") not in ("P", "M", "G"):
            raise ValueError("Escolha o porte do pet.")

        # 2) Idade: não sei, estimada ou data exata
        nascimento = anos = meses = None
        if txt("tipo_idade") == "exata":
            nasc = date.fromisoformat(txt("nascimento"))
            if nasc > date.today():
                raise ValueError("A data de nascimento não pode ser no futuro.")
            nascimento = nasc.isoformat()
        elif txt("tipo_idade") == "estimada":
            anos, meses = int(txt("anos") or 0), int(txt("meses") or 0)
            if not (0 <= anos <= 40 and 0 <= meses <= 11):
                raise ValueError("Confira a idade estimada.")
            if anos == 0 and meses == 0:  # precisa preencher pelo menos um
                raise ValueError("Informe a idade estimada em anos ou meses.")
        elif txt("tipo_idade") != "nao_sei":  # "não sei" deixa os campos vazios
            raise ValueError("Escolha uma opção de idade.")

        # 3) Transação: trava a escrita para duas pessoas não pegarem o mesmo horário
        con.execute("BEGIN IMMEDIATE")
        s = buscar_servico(con, d.get("servico"))
        dia = date.fromisoformat(txt("data"))
        if txt("hora") not in horarios_livres(con, s, dia):
            raise ValueError("Esse horário não está mais disponível. Escolha outro.")
        inicio = datetime.fromisoformat(f"{dia}T{txt('hora')}:00")
        fim = inicio + timedelta(minutes=s["duracao"])
        valor = s["preco_" + txt("porte").lower()]  # preço calculado no servidor

        # 4) Grava tutor, pet e agendamento
        tutor_id = con.execute(
            "INSERT INTO tutor (nome, telefone, email, endereco) VALUES (?,?,?,?)",
            (txt("tutor"), txt("telefone"), txt("email"), txt("endereco"))).lastrowid
        pet_id = con.execute(
            "INSERT INTO pet (tutor_id, nome, especie, raca, porte, nascimento, "
            "idade_anos, idade_meses) VALUES (?,?,?,?,?,?,?,?)",
            (tutor_id, txt("pet"), txt("especie"), txt("raca"), txt("porte"),
             nascimento, anos, meses)).lastrowid
        codigo = con.execute(
            "INSERT INTO agendamento (pet_id, servico_id, area, inicio, fim, valor) "
            "VALUES (?,?,?,?,?,?)",
            (pet_id, s["id"], s["area"], inicio.isoformat(), fim.isoformat(), valor)).lastrowid
        con.execute("COMMIT")
        return jsonify(codigo=codigo, valor=valor)
    except ValueError as e:
        if con.in_transaction:
            con.execute("ROLLBACK")  # desfaz tudo se algo falhar
        msg = str(e)
        if "isoformat" in msg or "int()" in msg:  # traduz erros do Python
            msg = "Confira a data e a idade informadas."
        return jsonify(erro=msg), 400
    finally:
        con.close()


if __name__ == "__main__":
    app.run(debug=True)  # debug só para desenvolvimento
