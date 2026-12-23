# Calculadora de dobras cutâneas

Projeto local simples em Python, HTML, CSS e JavaScript. Utiliza apenas a biblioteca padrão do Python 3, sem Flask, banco de dados ou dependências externas.

## Como rodar
1. Extraia o ZIP.
2. Abra o terminal na pasta extraída.
3. Execute `python3 app.py` (ou `python app.py`, conforme o sistema).
4. Abra http://127.0.0.1:8000 no navegador.
5. Encerre com Ctrl+C.

## Arquivos
- app.py: servidor HTTP local, validação e cálculo.
- index.html: formulário e resultados.
- style.css: interface responsiva.
- script.js: atualização automática.
- test_app.py: testes de unidade e integração.

## Escopo e limitações
Protótipo de apoio à avaliação antropométrica profissional de adultos. A opção de sexo refere-se às duas equações originais publicadas. Limites de idade são os das amostras originais: 18–61 (masculino), 18–55 (feminino). O estudo feminino recomenda cautela adicional acima de 40 anos. Não extrapola para menores de idade. A adequação clínica à população e as medidas precisam ser verificadas pela nutricionista. A soma deve ser positiva e permanecer no trecho monotônico da regressão, mas passar pela validação numérica não garante validade clínica. A conversão usa Siri. Não apresenta categorias, metas nem recomendações para mudar a composição corporal. Não armazena dados e não pede nome ou outras informações identificadoras. O servidor local não é adequado para publicação ou uso clínico em produção sem revisão profissional, validação independente e adequação de segurança e privacidade.

## Referências
- Jackson & Pollock (1978): https://pubmed.ncbi.nlm.nih.gov/14748950/
- Jackson, Pollock & Ward (1980): https://pubmed.ncbi.nlm.nih.gov/7402053/
- CDC/NCHS, quadro 8: https://www.cdc.gov/nchs/data/misc/assessphacc.pdf#page=143
- Conversão de Siri e limitações da antropometria: https://doi.org/10.1186/s42358-022-00241-8

## Testes
`python3 -m unittest -v`
