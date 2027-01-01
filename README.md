# Mar de Patas: agenda de clínica veterinária

Sistema web (projeto de portfólio, clínica fictícia) em que o dono escolhe o serviço, vê horários livres e o valor, preenche os dados e confirma.

Acesse aqui: [https://mar-de-patas.onrender.com/] 
(https://mar-de-patas.onrender.com/)

## Como rodar
```bash
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py                # abra http://127.0.0.1:5000
```
O arquivo `clinica.db` é criado sozinho. Para zerar os dados, apague-o.

- A lista de raças muda conforme a espécie, com "Não sei", SRD e "Outra raça".

## Arquivos
| Arquivo | O que faz |
|---|---|
| `app.py` | rotas, validações, horários livres e gravação |
| `banco.py` | tabelas, serviços, preços e conexão SQLite |
| `templates/index.html` | formulário e janela de resumo |
| `static/script.js` | valor, horários, idade e envio |
| `static/style.css` | visual (verde água, laranja e preto) |
| `static/logo.svg` | logo com cão e gato |

## Regras
- Segunda a sábado, das 9h às 18h, com inícios de 30 em 30 minutos.
- Cada área (clínico geral, dermatologia, estética) atende um pet por vez.
- Raça é opcional; a idade pode ser exata ou estimada.
- O valor é calculado no servidor e salvo no agendamento.
- `BEGIN IMMEDIATE` impede duas reservas simultâneas no mesmo horário.

## Limitações e próximos passos
- Cada agendamento cria um novo cadastro de dono e pet.
- Falta painel da clínica com login, cancelamento e remarcação.
- Feriados não são considerados.
- Migrar para PostgreSQL com *exclusion constraint*.
- Use apenas dados fictícios: não há proteção para uso real (LGPD).
