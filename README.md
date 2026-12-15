# Repasse à Vista

Cruze transferências federais com projetos municipais e identifique registros que precisam de conferência. Este protótipo independente funciona localmente com Python 3.10 ou superior, sem dependências externas.

## Demonstração

Execute `python3 repasse.py` e abra `relatorio.html` no navegador. Use a opção de impressão para salvar em PDF. Cada execução substitui o relatório anterior.

Os exemplos são fictícios. Dois instrumentos coincidem e somam R$ 1.955.000,00 liberados. Um aparece apenas no SMAE e outro apenas no Transferegov.

## Dados próprios

Prepare uma pasta local `dados/` com arquivos UTF-8 separados por ponto e vírgula, seguindo os modelos em `exemplos/`. Execute `python3 repasse.py dados`.

| Arquivo | Colunas na ordem esperada |
|---|---|
| smae.csv | instrumento, projeto, pendencias |
| transferegov.csv | instrumento, liberado_centavos |

Use uma linha por instrumento em cada fonte, mantendo zeros à esquerda e ano. Consolide antes as tarefas em aberto e os valores liberados em centavos inteiros. O programa rejeita chaves duplicadas e valores negativos. A soma considera somente identificadores iguais após remover espaços externos. Confirme que ambas as fontes usam o mesmo identificador único antes de interpretar o resultado.

Este formato é intermediário. Ainda é necessário validar os campos de uma exportação autorizada do SMAE e a cobertura da API federal. A versão atual não consulta os portais nem importa as planilhas originais diretamente. Não publique dados internos ou credenciais no repositório público.

## Referências

- [Manual de Transferências Voluntárias do SMAE](https://smae.prefeitura.sp.gov.br/pdf/Manual-Tecnico-Transferencias-Voluntarias.pdf)
- [Dados abertos do Transferegov](https://www.gov.br/transferegov/pt-br/ferramentas-gestao/dados-abertos)
- [API pública federal](https://api-publica.transferegov.gestao.gov.br/)

Execute os testes com `python3 -m unittest`.
