
import os
import re
import secrets
from flask import Flask, request, jsonify

app = Flask(__name__)

# =====================================
# CONFIGURAÇÕES DO SISTEMA
# =====================================

DADOS_PERMITIDOS = {
    4, 6, 8, 10, 12, 16, 20, 24, 30, 100
}

LIMITE_DADOS = 20


# =====================================
# MOTOR DE ROLAGENS
# =====================================

def rolar(comando):

    comando = comando.strip().lower()

    # COMANDO DE AJUDA
    if comando in ("!ajuda", "!help"):

        return (
            "🎲 SISTEMA DE ROLAGEM RPG\n\n"
            "DADOS DISPONÍVEIS:\n"
            "D4 | D6 | D8 | D10 | D12\n"
            "D16 | D20 | D24 | D30 | D100\n\n"
            "COMANDOS:\n"
            "!d20 - Rolar D20\n"
            "!d20+5 - D20 com bônus\n"
            "!d20-2 - D20 com penalidade\n"
            "!2d6 - Dois D6\n"
            "!3d8+4 - Três D8 + 4\n"
            "!d100 - Rolar D100\n\n"
            "Limite: 20 dados por comando."
        )

    # IDENTIFICAR A ROLAGEM
    padrao = (
        r"^(\d*)d(100|30|24|20|16|12|10|8|6|4)"
        r"([+-]\d+)?$"
    )

    resultado = re.fullmatch(padrao, comando)

    if not resultado:
        return None

    quantidade = int(resultado.group(1) or 1)
    lados = int(resultado.group(2))
    modificador = int(resultado.group(3) or 0)

    # VALIDAR QUANTIDADE
    if quantidade < 1 or quantidade > LIMITE_DADOS:

        return (
            "⚠️ QUANTIDADE INVÁLIDA!\n\n"
            "Você pode rolar de 1 a 20 dados por comando."
        )

    # GERAR RESULTADOS ALEATÓRIOS
    dados = [
        secrets.randbelow(lados) + 1
        for _ in range(quantidade)
    ]

    subtotal = sum(dados)
    total = subtotal + modificador

    # MONTAR RESPOSTA
    mensagem = (
        "🎲 SISTEMA DE ROLAGEM\n\n"
        f"Rolagem: {quantidade}d{lados}"
    )

    if modificador > 0:
        mensagem += f"+{modificador}"

    elif modificador < 0:
        mensagem += str(modificador)

    mensagem += "\n\n"

    mensagem += (
        "Dados: "
        + " + ".join(map(str, dados))
    )

    mensagem += f"\nSubtotal: {subtotal}"

    if modificador != 0:

        mensagem += (
            f"\nModificador: {modificador:+d}"
        )

    mensagem += (
        f"\n\n🏆 RESULTADO FINAL: {total}"
    )

    # ACERTOS E FALHAS CRÍTICAS
    if lados == 20 and quantidade == 1:

        if dados[0] == 20:

            mensagem += (
                "\n\n⭐ ACERTO CRÍTICO!"
            )

        elif dados[0] == 1:

            mensagem += (
                "\n\n💀 FALHA CRÍTICA!"
            )

    return mensagem


# =====================================
# ROTAS DO SERVIDOR
# =====================================

@app.route("/", methods=["GET"])
def inicio():

    return (
        "🎲 SERVIDOR DE DADOS DO RPG "
        "FUNCIONANDO!"
    )


@app.route("/message", methods=["POST"])
def receber_mensagem():

    dados = request.get_json(silent=True) or {}

    comando = str(
        dados.get("message", "")
    )

    resposta = rolar(comando)

    return jsonify({
        "reply": resposta or ""
    })


# =====================================
# INICIALIZAÇÃO
# =====================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
