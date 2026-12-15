"""Gera um relatório local a partir de dois arquivos normalizados."""
import argparse
import csv
from html import escape
from pathlib import Path


def ler(arquivo, campos, numero):
    registros = {}
    with arquivo.open(encoding="utf-8-sig", newline="") as origem:
        linhas = csv.DictReader(origem, delimiter=";", strict=True)
        if linhas.fieldnames != campos:
            raise ValueError(f"{arquivo}: cabeçalho esperado {';'.join(campos)}")
        for linha in linhas:
            if None in linha or not all((v or "").strip() for v in linha.values()):
                raise ValueError(f"{arquivo}, linha {linhas.line_num}: campos inválidos")
            chave = linha["instrumento"].strip()
            if chave in registros or not linha[numero].isdecimal():
                raise ValueError(f"{arquivo}, linha {linhas.line_num}: ID repetido ou número inválido")
            linha[numero] = int(linha[numero])
            registros[chave] = linha
    return registros


def moeda(centavos):
    reais, resto = divmod(centavos, 100)
    inteiro = f"{reais:,}".replace(",", ".")
    return f"R$ {inteiro},{resto:02}"


def relatorio(smae, federal, demonstracao=False):
    comuns = smae.keys() & federal.keys()
    total = sum(federal[k]["liberado_centavos"] for k in comuns)
    linhas = []
    for chave in sorted(smae.keys() | federal.keys()):
        projeto = smae.get(chave)
        recurso = federal.get(chave)
        situacao = "Vinculado" if chave in comuns else ("Só SMAE" if projeto else "Só Transferegov")
        valores = [chave, projeto["projeto"] if projeto else "—",
                   moeda(recurso["liberado_centavos"]) if recurso else "—",
                   str(projeto["pendencias"]) if projeto else "—", situacao]
        linhas.append("<tr>" + "".join(f"<td>{escape(v)}</td>" for v in valores) + "</tr>")
    return f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Repasse à Vista</title>
<style>
body{{font:16px system-ui;color:#153449;background:#f4f8f7;margin:6% auto;padding:0 5%;max-width:1050px}}
header{{border-top:5px solid #087b68;padding:24px 0;color:#08705f;font-weight:700}}
h1{{font-size:clamp(28px,5vw,48px);margin:0}}section{{overflow:auto;margin:32px 0}}
table{{width:100%;border-collapse:collapse;background:white}}td,th{{padding:16px;text-align:left;border-bottom:1px solid #dae4e1}}
th{{background:#153449;color:white}}td:nth-child(3){{white-space:nowrap}}small{{line-height:1.6}}
</style><header>REPASSE À VISTA · {"DEMONSTRAÇÃO COM DADOS FICTÍCIOS" if demonstracao else "CONCILIAÇÃO"}</header>
<h1>{moeda(total)} liberados</h1>
<p>Valor dos {len(comuns)} instrumentos presentes nas duas bases. Outros {len(linhas)-len(comuns)} aguardam conferência.</p>
<section><table><thead><tr><th>Instrumento</th><th>Projeto</th><th>Liberado</th><th>Pendências</th><th>Vínculo</th></tr></thead>
<tbody>{''.join(linhas)}</tbody></table></section>
<small>Fontes declaradas · SMAE e Transferegov. Vínculo pelo identificador exato do instrumento.<br>
O traço indica ausência de registro. Pendências são tarefas em aberto e podem estar dentro do prazo.</small></html>"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pasta", nargs="?", type=Path)
    args = parser.parse_args()
    pasta = args.pasta or Path(__file__).parent / "exemplos"
    try:
        municipal = ler(pasta / "smae.csv", ["instrumento", "projeto", "pendencias"], "pendencias")
        uniao = ler(pasta / "transferegov.csv", ["instrumento", "liberado_centavos"], "liberado_centavos")
        saida = Path("relatorio.html")
        saida.write_text(relatorio(municipal, uniao, pasta.resolve() == (Path(__file__).parent / "exemplos").resolve()), encoding="utf-8")
        print(saida.resolve())
    except (OSError, ValueError, csv.Error) as erro:
        parser.error(str(erro))
