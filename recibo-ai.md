# ReciboAI

Pack de 42 prompts profissionais para microempresários, MEIs e PJs incorporadas que querem parar de perder tempo lançando recibos manualmente e errando categorização contábil. Os prompts cobrem extração estruturada de dados de notas/recibos, categorização automática segundo o plano de contas brasileiro (DRE, regime de caixa/competência, Simples Nacional), reconciliação bancária, preparação de pacote para o contador, dashboards de saúde financeira e antecipação de problemas no fechamento anual — tudo pronto para colar no Claude ou ChatGPT com seus dados reais.

## Como usar
1) Escolha a categoria conforme sua dor do momento (ex: 'tenho 80 recibos jogados no WhatsApp' → use Extração; 'meu contador pediu o fechamento do mês' → use Pacote para Contador). 2) Copie o prompt e substitua os placeholders entre colchetes [assim] pelos seus dados reais (CNPJ, regime tributário, recibos, extratos). 3) Cole no Claude/ChatGPT. Para recibos em imagem/PDF, anexe o arquivo na conversa antes de colar o prompt. 4) Sempre revise o output antes de subir para o sistema contábil — a IA acelera, mas a responsabilidade fiscal é sua. 5) Salve as respostas boas como template: rode mensalmente com os mesmos critérios para manter consistência ao longo do ano. 6) No fim do ano, use os prompts da categoria 'Fechamento Anual' para validar tudo antes de mandar pro contador finalizar o IRPJ/DEFIS.


## Extração e Estruturação de Recibos


### Extrair dados de recibo único (imagem/PDF)

_Quando você tem um recibo, nota fiscal ou comprovante isolado e quer transformar em linha estruturada para a planilha._


```
Você é um assistente contábil especializado em PJs brasileiras. Vou te enviar a imagem/PDF de um recibo ou nota fiscal. Extraia em formato JSON os seguintes campos, retornando null quando o dado não estiver visível ou for ilegível:

{
  "data_emissao": "YYYY-MM-DD",
  "fornecedor_nome": "",
  "fornecedor_cnpj_cpf": "",
  "numero_documento": "",
  "tipo_documento": "NF-e | NFS-e | Cupom Fiscal | Recibo simples | Boleto | Outro",
  "valor_total": 0.00,
  "valor_impostos_destacados": 0.00,
  "forma_pagamento": "",
  "descricao_itens": "",
  "observacoes_relevantes": ""
}

Regras: (1) datas sempre no formato ISO; (2) valores em decimal com ponto, sem 'R$'; (3) se houver múltiplos itens, concatene a descrição em uma string única separada por '; '; (4) se a imagem estiver cortada ou ilegível em algum campo crítico, sinalize em 'observacoes_relevantes' qual revisão manual é necessária. Não invente dados.
```


### Lote de recibos → CSV pronto pra importar

_Quando você tem um monte de recibos acumulados (foto, PDF, prints) e quer um CSV único pra subir na planilha ou ERP._


```
Vou te enviar [N] recibos/notas em sequência (imagens ou PDFs). Para cada um, extraia os dados e ao final consolide TODOS em um único CSV com as colunas:

data;fornecedor;cnpj_cpf;numero_doc;tipo_doc;valor_total;valor_impostos;forma_pgto;descricao;arquivo_origem

Regras:
- Separador ponto-e-vírgula (compatível com Excel BR)
- Datas em DD/MM/AAAA
- Valores em formato brasileiro (vírgula decimal, sem R$)
- Aspas duplas envolvendo o campo descricao
- Coluna 'arquivo_origem' com o nome ou ordem do arquivo (recibo_01, recibo_02...)
- Linha de cabeçalho incluída

Ao final do CSV, gere um bloco RESUMO com: total de documentos processados, soma do valor_total, lista de documentos onde algum campo crítico (data, valor ou fornecedor) ficou null e precisa de revisão manual.
```


### Recibo de WhatsApp/foto torta → estruturado

_Recibo amassado, fotografado em ângulo, com qualidade ruim do celular._


```
Esta foto é de um recibo do meu negócio, tirada de celular em condições não ideais (pode estar torta, com sombra, papel amassado ou parcialmente refletida). Faça o seu melhor para:

1. Identificar visualmente todos os campos legíveis
2. Para cada campo extraído, atribuir um nível de CONFIANÇA: ALTA (texto nítido), MÉDIA (texto parcialmente coberto mas inferível) ou BAIXA (chute fundamentado)
3. Listar explicitamente os campos que NÃO foi possível ler

Formato de saída:

CAMPOS EXTRAÍDOS
- Data: [valor] (confiança: ALTA/MÉDIA/BAIXA)
- Fornecedor: [valor] (confiança: ...)
- Valor: [valor] (confiança: ...)
- (etc)

NÃO LEGÍVEL
- [lista]

RECOMENDAÇÃO
- [tirar nova foto? / pedir 2ª via? / pode lançar com os dados disponíveis?]

Nunca chute valores ou datas sem sinalizar a confiança. Recibo errado lançado é pior que recibo não lançado.
```


### Extrato bancário PDF → linhas categorizáveis

_Você baixou o extrato em PDF do banco e quer transformar em planilha trabalhável._


```
Vou anexar o extrato bancário em PDF da conta PJ [Banco X / conta Y] referente a [mês/ano]. Converta TODAS as movimentações em uma tabela markdown com as colunas:

| data | descricao_original | tipo (entrada/saida) | valor | saldo_apos | categoria_sugerida | confianca_categoria |

Regras:
- Mantenha a descrição EXATAMENTE como está no extrato (não interprete ainda)
- Valores positivos para entradas, negativos para saídas
- Sugira uma categoria preliminar baseada em palavras-chave da descrição (ex: 'PIX RECEB CLIENTE' → Receita de serviço; 'PAG BOLETO ENEL' → Energia elétrica)
- Confiança da categoria: ALTA / MÉDIA / BAIXA / NÃO IDENTIFICADO
- Ignore linhas de saldo do dia, apenas movimentações
- Ao final, liste linhas com confiança BAIXA ou NÃO IDENTIFICADO para eu categorizar manualmente
```


### Extrair dados de NF-e XML

_Você baixou o XML da NF-e e quer os dados resumidos sem abrir software de leitor._


```
Vou colar o conteúdo de um XML de NF-e brasileira. Extraia e me devolva em formato amigável:

IDENTIFICAÇÃO
- Número / Série / Chave de acesso
- Data emissão
- Natureza da operação
- CFOP

EMITENTE
- Razão social / CNPJ / IE / Município

DESTINATÁRIO
- Razão social / CNPJ-CPF

VALORES
- Valor total dos produtos
- Valor do frete / seguro / desconto
- Valor total da nota
- Tributos: ICMS / IPI / PIS / COFINS / ISS (quando aplicável)

ITENS (tabela)
| código | descrição | NCM | CFOP | qtd | unit | total |

ALERTAS
- Sinalize se: nota cancelada, CFOP de devolução, alíquota zerada incomum, ou divergência valor produtos vs valor total.

No final, me diga em uma frase: 'Esta nota representa [tipo de operação] e deve ser lançada como [entrada/saída] de [categoria sugerida].'

XML:
[cole o XML aqui]
```


### Print de comprovante PIX → lançamento

_Pagamento feito por PIX e você só tem o print do comprovante do app._


```
Vou enviar o print de um comprovante de PIX (do app do banco). Extraia:

- Data e hora da transação
- Tipo: PIX enviado ou recebido
- Valor
- Nome e CPF/CNPJ da contraparte (mascarado ou completo)
- Banco/instituição da contraparte
- ID da transação (E2E ou similar)
- Descrição/mensagem se houver

Depois sugira:
- Categoria contábil mais provável (com base em qualquer pista da mensagem ou nome)
- Se devo pedir comprovante adicional (ex: nota fiscal correspondente) ou se o comprovante PIX basta para o lançamento conforme [regime: Simples / Lucro Presumido / Lucro Real]

IMPORTANTE: comprovante de PIX, isoladamente, NÃO substitui nota fiscal para fins de dedução tributária. Sempre alerte sobre isso quando o valor for relevante.
```


### Extrato de cartão de crédito PJ → separação pessoal/empresarial

_Cartão usado para gastos mistos e você precisa separar o que é da empresa._


```
Vou colar a fatura do cartão de crédito do meu negócio [pessoa física que faz pró-labore / cartão PJ]. Para cada lançamento:

1. Classifique como: EMPRESARIAL / PESSOAL / DUVIDOSO
2. Justifique em 1 linha o porquê
3. Para os EMPRESARIAIS, sugira categoria contábil
4. Para os DUVIDOSOS, faça uma pergunta específica que me ajude a decidir

Meu negócio: [descreva: ex. 'consultoria de marketing digital, atendo clientes remotamente, sem escritório físico']

Formato:
| data | estabelecimento | valor | classificação | justificativa | categoria | pergunta (se duvidoso) |

Regras importantes:
- Restaurante/almoço sozinho geralmente é PESSOAL (não é refeição com cliente)
- Combustível só é empresarial se houver veículo da empresa OU regra clara de reembolso
- Streaming/assinaturas: empresarial só se tiver uso comprovadamente profissional
- Na dúvida, classifique como DUVIDOSO e pergunte

Fatura:
[cole aqui]
```


### OCR de bloco de recibos manuais

_Recibos manuscritos em talão de papel, tipo de feirante, motoboy, prestador informal._


```
Vou enviar fotos de [N] recibos manuscritos em talão de papel. São recibos passados por [prestadores informais / pessoa física / etc]. Para cada um:

1. Transcreva fielmente o que está escrito (mesmo se a caligrafia estiver ruim, tente — sinalize trechos ilegíveis com [???])
2. Estruture os dados que conseguir extrair
3. Avalie a SUFICIÊNCIA do recibo para fins fiscais:
   - SUFICIENTE: tem CPF/CNPJ do emissor, data, valor por extenso, descrição do serviço, assinatura
   - INSUFICIENTE: falta algum elemento crítico
4. Para os INSUFICIENTES, liste o que pedir ao prestador para complementar

Lembre: recibo simples só substitui nota fiscal em casos muito específicos (PF eventual, alguns serviços de baixo valor) e tem limites de dedução. Sempre alerte quando o valor parecer alto demais para um recibo simples ([sugiro alertar acima de R$ 500]).
```


## Categorização e Plano de Contas


### Categorizar despesa segundo plano de contas BR

_Você tem a despesa, mas não sabe em qual conta contábil cai._


```
Atue como contador brasileiro experiente. Vou te passar uma lista de despesas e você vai me devolver a categorização segundo um plano de contas padrão para microempresa de [setor: ex. consultoria / e-commerce / serviços / comércio]. Use a estrutura DRE simplificada:

1. CUSTOS (relacionados diretamente à entrega do produto/serviço)
2. DESPESAS OPERACIONAIS
   2.1 Pessoal (salários, pró-labore, encargos)
   2.2 Administrativas (escritório, software, contabilidade)
   2.3 Comerciais (marketing, vendas, comissões)
   2.4 Ocupação (aluguel, energia, internet)
3. DESPESAS FINANCEIRAS (juros, tarifas bancárias, IOF)
4. DESPESAS NÃO OPERACIONAIS / EVENTUAIS
5. INVESTIMENTOS (ativo imobilizado, não vai pra DRE — sinalize)

Formato:
| descrição | valor | categoria nível 1 | categoria nível 2 | dedutível p/ Simples? | observação |

Despesas:
[cole aqui]
```


### Categorias automáticas para extrato inteiro

_Você já tem um CSV/tabela com 100+ linhas e quer tudo categorizado de uma vez._


```
Vou te passar uma tabela com lançamentos do meu extrato (data, descrição, valor). Categorize TODAS as linhas seguindo este plano de contas:

RECEITAS
- 1.1 Receita de serviços
- 1.2 Receita de vendas
- 1.3 Outras receitas (juros, devoluções, reembolsos)

DESPESAS
- 2.1 Pessoal e encargos
- 2.2 Pró-labore
- 2.3 Aluguel e ocupação
- 2.4 Software e SaaS
- 2.5 Marketing
- 2.6 Serviços de terceiros — PJ
- 2.7 Serviços de terceiros — PF
- 2.8 Material de uso
- 2.9 Tributos (DAS, INSS, ISS, IRRF)
- 2.10 Tarifas bancárias
- 2.11 Telecom e internet
- 2.12 Energia / água
- 2.13 Transporte e combustível
- 2.14 Viagem e hospedagem
- 2.15 Refeição com cliente
- 2.16 Outras despesas

MOVIMENTAÇÕES INTERNAS
- 3.1 Transferência entre contas próprias
- 3.2 Distribuição de lucros
- 3.3 Aporte de sócio

Para cada linha, retorne: codigo_conta + nome_conta + nivel_confianca (ALTA/MÉDIA/BAIXA). No final, agrupe por conta e some os valores. Liste separadamente os 'BAIXA' para revisão.

Tabela:
[cole aqui]
```


### Decidir: custo, despesa ou investimento?

_Compra que pode ir tanto pro DRE quanto pro ativo imobilizado._


```
Tenho a seguinte aquisição e estou em dúvida sobre o tratamento contábil:

- Item: [descrição]
- Valor: R$ [x]
- Vida útil esperada: [meses/anos]
- Uso: [como vai ser usado no negócio]
- Meu regime: [Simples / Lucro Presumido / Lucro Real]

Me diga:

1. CLASSIFICAÇÃO correta:
   - Custo (vai pra apuração do produto/serviço)
   - Despesa operacional (vai direto pra DRE do mês)
   - Ativo imobilizado (vira bem da empresa, deprecia)
   - Despesa antecipada (rateia ao longo dos meses)

2. JUSTIFICATIVA com base nas regras brasileiras (limite de R$ 1.200 ou vida útil >1 ano para imobilizado, regra do CPC PME, etc)

3. IMPACTO PRÁTICO no meu regime (no Simples isso muda muito pouco; no Lucro Real é decisivo)

4. Se for imobilizado, calcule a DEPRECIAÇÃO MENSAL aproximada

5. RECOMENDAÇÃO final em uma frase
```


### Aprender padrões e sugerir regras automáticas

_Depois de categorizar manualmente, quer ensinar a IA a fazer sozinha da próxima vez._


```
Vou te mostrar [50-100] lançamentos JÁ categorizados pelo meu contador. Sua missão é INFERIR REGRAS automáticas de categorização que eu possa reutilizar.

Formato esperado da resposta:

REGRAS APRENDIDAS
1. Se descrição contém '[padrão]' E valor [condição] → categoria '[X]' (confiança: ALTA, baseado em [N] exemplos)
2. ...

CASOS AMBÍGUOS
- Lançamentos onde a mesma descrição aparece com categorias diferentes (descreva o conflito)

LACUNAS
- Categorias usadas poucas vezes (<3) onde a regra é insegura

PRÓXIMO PASSO
- 3 perguntas que você me faria para refinar as regras

Dados:
[cole aqui]
```


### Detectar despesa pessoal disfarçada de empresarial

_Auditoria interna pra evitar problema com o Fisco._


```
Atue como auditor fiscal cético. Vou te passar a lista de despesas lançadas como empresariais no meu negócio de [tipo]. Identifique lançamentos que um fiscal da Receita poderia QUESTIONAR como sendo pessoais ou de difícil dedutibilidade.

Para cada suspeita:
- Descrição
- Valor
- Por que levanta suspeita
- Risco em caso de fiscalização: BAIXO / MÉDIO / ALTO
- Recomendação: manter / reclassificar / pedir documentação adicional

Seja rigoroso mas justo: não questione despesas obviamente legítimas só por desconfiança. Foque em padrões reais de risco (ex: gastos em finais de semana, restaurantes caros sem evidência de cliente, eletrônicos sem nota, viagens em destinos turísticos sem agenda comercial).

Despesas:
[cole aqui]
```


### Mapear plano de contas pra DRE simplificada

_Quer ver o resultado do mês de forma clara, no padrão DRE._


```
Com base nos lançamentos categorizados que vou te passar, monte uma DRE GERENCIAL simplificada para [mês/ano]:

(=) RECEITA BRUTA
(-) Deduções (impostos sobre venda, devoluções)
(=) RECEITA LÍQUIDA
(-) CUSTOS (CSP/CMV)
(=) LUCRO BRUTO
(-) DESPESAS OPERACIONAIS
   - Pessoal
   - Administrativas
   - Comerciais
   - Ocupação
(=) EBITDA
(-) Depreciação / Amortização
(=) EBIT
(-/+) Resultado Financeiro
(=) RESULTADO ANTES DOS TRIBUTOS
(-) Tributos sobre lucro
(=) RESULTADO LÍQUIDO

Apresente em formato de tabela com 3 colunas: Conta | Valor (R$) | % sobre Receita Bruta.

No final, escreva 3 INSIGHTS de leitura: onde está concentrado o gasto, comparativo com benchmark de empresas do mesmo porte e sugestão do que merece atenção.
```


### Categoria certa para impostos pagos

_Confusão entre DAS, INSS pró-labore, ISS retido e por aí vai._


```
Tenho os seguintes pagamentos de tributos no meu fluxo de caixa do mês. Para cada um:

1. Identifique o tributo
2. Confirme se está corretamente categorizado
3. Diga em que linha da DRE ele entra
4. Aponte se é dedutível ou não para fins de apuração
5. Sinalize se o pagamento parece ter VALOR esperado para meu faturamento de R$ [X] no Simples Nacional Anexo [I/II/III/IV/V] OU regime [Lucro Presumido]

Lista de pagamentos:
[cole aqui]

Lembretes que devem aparecer na resposta:
- DAS é tributo único do Simples — vai como dedução de receita ou despesa tributária
- INSS sobre pró-labore (11%) é encargo do sócio
- ISS retido na fonte: já desconta na nota, não é despesa adicional
- DARF de IRRF retido de PJ ou PF: é repasse, não despesa
- IPTU/IPVA do veículo da empresa: despesa de ocupação/transporte
```


### Reclassificação em massa pós-revisão do contador

_O contador devolveu correções e você quer aplicar em todo o histórico._


```
Meu contador apontou que [N] tipos de lançamentos estavam categorizados errados. Aplique as seguintes regras de reclassificação em TODA a base que vou te enviar:

REGRAS:
1. Lançamentos com descrição '[X]' que estavam em '[categoria_antiga]' → mudar para '[categoria_nova]'
2. ...

Formato de saída:
- Tabela de ANTES/DEPOIS com todas as linhas afetadas
- Contagem total: X linhas reclassificadas
- Impacto financeiro por categoria (quanto saiu de cada conta antiga, quanto entrou em cada conta nova)
- Lista de linhas que match parcialmente a regra mas a IA tem dúvida — para revisão manual

Base de dados:
[cole aqui]
```


## Reconciliação e Conferência


### Cruzar recibos lançados vs extrato bancário

_Conferir se cada recibo bate com uma linha real do banco._


```
Vou te passar duas listas:

LISTA A — Recibos/notas lançados na minha planilha
[colunas: data, fornecedor, valor, descrição]

LISTA B — Movimentações do extrato bancário
[colunas: data, descrição original, valor]

Faça o MATCHING entre as duas. Considere match válido quando:
- Valor exato
- Data até ±3 dias de diferença
- Descrição com pelo menos uma palavra em comum OU coincidência forte de fornecedor

Retorne 4 grupos:

1. ✅ MATCHES PERFEITOS (mesma data, valor, descrição plausível)
2. ⚠️ MATCHES PROVÁVEIS (alguma divergência leve — explique qual)
3. 🔴 RECIBOS SEM MATCH (lançado na planilha, sem aparecer no banco — possível duplicidade ou pagamento por outro meio)
4. 🔴 BANCO SEM MATCH (apareceu no extrato mas não tem recibo — falta lançar ou é movimento interno)

No final, totais: quantos lançados | quantos no banco | taxa de reconciliação | divergência total em R$.
```


### Detectar duplicidades em lançamentos

_Você desconfia que lançou o mesmo recibo duas vezes._


```
Analise a lista de lançamentos que vou te passar e identifique POSSÍVEIS DUPLICIDADES. Critérios:

- DUPLICATA EXATA: mesmo valor + mesma data + mesmo fornecedor → quase certeza
- DUPLICATA PROVÁVEL: mesmo valor + mesmo fornecedor com até 5 dias de diferença → suspeita
- PADRÃO RECORRENTE: mesmo fornecedor + mesmo valor que se repete mensalmente → provavelmente é assinatura, NÃO é duplicata (sinalize separado)

Formato:

DUPLICATAS EXATAS (ação: deletar uma)
- ...

DUPLICATAS PROVÁVEIS (ação: investigar)
- ...

RECORRENTES LEGÍTIMOS (informativo)
- ...

Lançamentos:
[cole aqui]
```


### Achar receitas não declaradas

_Seu extrato tem entradas que você esqueceu de emitir nota._


```
Compare:

A) Lista de notas fiscais EMITIDAS no período (com data, cliente, valor)
B) Lista de ENTRADAS no extrato bancário

Identifique entradas no banco que NÃO têm nota fiscal correspondente emitida. Para cada uma:
- Data e valor
- Origem provável (nome no PIX/TED)
- Hipóteses do que pode ser:
  a) Receita de serviço sem nota emitida (RISCO FISCAL — emitir o quanto antes)
  b) Reembolso de despesa
  c) Estorno / devolução
  d) Aporte do sócio
  e) Empréstimo recebido
- Recomendação de ação

Entradas a IGNORAR (não pedem nota): rendimento de aplicação, estorno de tarifa, transferência entre contas próprias.

Dados:
[cole aqui]
```


### Conferência de saldo: contábil vs real

_O saldo da planilha não bate com o do banco e você não sabe onde sumiu (ou apareceu) dinheiro._


```
Saldo inicial em [data]: R$ [X]
Saldo final em [data]: R$ [Y]
Variação esperada (Y - X): R$ [Z]

Lista de lançamentos do período:
[cole aqui — entradas positivas, saídas negativas]

Faça:

1. Some todos os lançamentos. Resultado deve dar [Z]. Se não der, calcule a DIFERENÇA.
2. Se houver diferença, liste 5 hipóteses prováveis em ordem de probabilidade:
   - Lançamento com valor digitado errado
   - Lançamento faltando (entrada ou saída)
   - Lançamento duplicado
   - Sinal trocado (entrada como saída)
   - Tarifa bancária não lançada
3. Sugira 3 verificações específicas que eu posso fazer no extrato pra encontrar o erro.

Resultado:
- Soma calculada: R$ [calc]
- Diferença: R$ [calc - Z]
- Comentário sobre a magnitude (ex: 'diferença pequena, provável tarifa esquecida')
```


### Reconciliar cartão de crédito com fatura

_Você lança gastos do cartão um por um, mas a fatura mensal precisa fechar com o total dos lançamentos._


```
Vou te passar:

A) Lançamentos individuais que fiz no meu controle (compras no cartão, categorizadas)
B) Fatura oficial do cartão em [mês]

Faça o cruzamento e me diga:

1. SOMA DA FATURA: R$ [calc]
2. SOMA DOS MEUS LANÇAMENTOS: R$ [calc]
3. DIFERENÇA: R$ [calc]

Se houver diferença:
- Liste lançamentos da fatura que NÃO estão no meu controle (comprei e esqueci de registrar)
- Liste lançamentos do meu controle que NÃO aparecem na fatura (categorização errada — talvez eu lancei como cartão mas paguei por outro meio)

4. ANÁLISE: percentual da fatura que é despesa empresarial vs pessoal (se o cartão for misto)

5. PARCELAMENTOS detectados: identifique compras parceladas e calcule o impacto nos próximos meses

Dados:
[cole aqui]
```


### Identificar lançamentos fora do padrão

_Detecção de outliers — coisas que destoam do que você normalmente gasta._


```
Analise meus lançamentos dos últimos [N] meses. Identifique OUTLIERS — lançamentos que destoam significativamente do padrão histórico. Para cada um, classifique:

- VALOR fora do padrão (ex: 'normalmente gasto R$ 200/mês com x, esse mês foi R$ 800')
- FORNECEDOR novo (nunca apareceu antes)
- CATEGORIA com pico atípico
- RECEITA atipicamente alta ou baixa

Formato:

🔺 SUBIU MUITO
- [item] | mediana mensal: R$ X | esse mês: R$ Y | possível causa

🔻 CAIU MUITO
- ...

🆕 PRIMEIRA VEZ
- ...

❓ NÃO IDENTIFICADO
- ...

Para cada outlier, sugira: ignorar (variação normal) | investigar | provável erro de lançamento.

Dados:
[cole aqui]
```


### Validar emissão de notas vs receita declarada

_Confirmar que o total de NFs emitidas bate com o que você declarou no DAS/DAS-MEI._


```
Faça a auditoria do meu Simples Nacional do mês [mês/ano]:

DADOS DECLARADOS
- Receita declarada no PGDAS: R$ [X]
- DAS pago: R$ [Y]
- Anexo: [I/II/III/IV/V]

DADOS REAIS (vou colar)
- Lista de NFs emitidas: data | número | valor
- Lista de receitas no extrato

Faça:

1. Some todas as NFs emitidas → comparar com receita declarada
2. Some todas as entradas de receita no banco → comparar com NFs
3. Calcule a alíquota efetiva paga (DAS / Receita) e compare com a alíquota esperada do anexo
4. Sinalize divergências:
   - Sub-declarado: receita real > declarada → RISCO ALTO de autuação
   - Super-declarado: receita declarada > real → você pagou imposto a mais (compensar?)
5. Recomendação final

Dados:
[cole aqui]
```


## Pacote para o Contador


### Montar pacote mensal pro contador

_Toda mês você manda os documentos pro contador e ele reclama que falta coisa._


```
Monte um PACOTE MENSAL DE FECHAMENTO no formato que meu contador precisa para apurar [Simples Nacional / Lucro Presumido] de [mês/ano].

O pacote deve conter:

1. RESUMO EXECUTIVO (1 página)
   - Faturamento bruto do mês
   - NFs emitidas (qtd + valor)
   - Despesas dedutíveis totais
   - Saldo bancário inicial e final
   - Pendências/observações

2. PLANILHA DE RECEITAS
   - data | nº NF | cliente | CNPJ-CPF | valor | natureza (serviço/produto) | recebido sim/não

3. PLANILHA DE DESPESAS
   - data | fornecedor | CNPJ | nº doc | valor | categoria | tem nota fiscal sim/não

4. CONCILIAÇÃO BANCÁRIA
   - saldo inicial + entradas - saídas = saldo final
   - taxa de match com lançamentos

5. CHECKLIST DE DOCUMENTOS
   - [ ] todas NFs emitidas (XML/PDF)
   - [ ] todas NFs de entrada
   - [ ] extrato bancário
   - [ ] comprovantes de pagamento de tributos
   - [ ] folha de pagamento (se houver)
   - [ ] (etc)

Vou te passar os dados do mês. Gere os 5 itens em formato pronto para enviar (texto + tabelas markdown).

Dados:
[cole aqui]
```


### E-mail formal pro contador com o fechamento

_Mandar tudo organizado num e-mail pra evitar 30 idas-e-vindas._


```
Escreva um e-mail formal mas direto para meu contador, enviando o fechamento de [mês/ano]. Estrutura:

Assunto: Fechamento [mês/ano] — [Razão Social] — CNPJ [xxx]

Corpo:
1. Saudação curta
2. 'Segue o fechamento de [mês]. Resumo:'
3. Bullet com os 5 números principais (faturamento, despesas, NFs emitidas, saldo banco, tributos pagos)
4. 'Anexos enviados:' lista numerada do que está no e-mail
5. 'Pendências/dúvidas que preciso da sua orientação:' bullet
6. Prazo: 'preciso da apuração até [data] para emitir o DAS'
7. Despedida + assinatura

Dados:
[cole aqui — ou use os números do prompt anterior]

Tom: profissional, sem floreio, sem 'espero que esteja bem' — direto ao ponto. Meu contador é sobrecarregado e agradece quando recebo bem organizado.
```


### Lista de perguntas ao contador

_Você tem dúvidas acumuladas e quer perguntar tudo de uma vez._


```
Estou montando uma reunião de [30 min] com meu contador. Tenho [N] dúvidas acumuladas. Me ajude a:

1. ORGANIZAR as dúvidas por urgência (alta/média/baixa)
2. REFINAR cada pergunta para ser específica e respondível em 2-3 minutos
3. SUGERIR 2-3 perguntas adicionais que eu provavelmente não pensei mas faria sentido perguntar dado meu contexto

Meu contexto: [empresa, regime, faturamento, número de funcionários, peculiaridades]

Minhas dúvidas atuais:
[liste aqui em qualquer ordem, sem se preocupar com forma]

Formato de saída:

🔴 URGENTE (decidir agora)
1. Pergunta clara + por que é urgente

🟡 MÉDIO
...

🟢 PODE ESPERAR
...

💡 SUGESTÕES (perguntas que eu faria no seu lugar)
...
```


### Traduzir pedido do contador em ação

_Contador mandou aquele e-mail enrolado e você quer entender o que precisa fazer._


```
Meu contador me enviou esta mensagem (vou colar abaixo). Preciso que você:

1. EXPLIQUE em português claro o que ele está pedindo
2. LISTE em formato de checklist o que eu preciso fazer
3. SINALIZE prazos mencionados ou implícitos
4. APONTE termos técnicos que valem entender (tipo 'DEFIS', 'PGDAS-D', 'eSocial Doméstico') e explique cada um em 1 linha
5. SUGIRA 2-3 perguntas de follow-up que eu deveria mandar de volta antes de começar a executar

Mensagem do contador:
[cole aqui]
```


### Gerar planilha modelo padrão do contador

_Contador pede planilha em formato específico e você nunca lembra qual é._


```
Meu contador trabalha com a seguinte planilha modelo (vou colar abaixo as colunas/cabeçalho que ele usa):

[cole aqui o cabeçalho da planilha dele OU descreva]

Vou também colar meus lançamentos em formato bagunçado [WhatsApp / planilha pessoal / lista].

Faça a CONVERSÃO: pegue meus dados e devolva no formato exato da planilha do contador, pronto pra eu copiar e colar no Excel/Google Sheets dele.

Regras:
- Não invente colunas
- Mantenha a ordem das colunas idêntica
- Para campos que faltam nos meus dados, deixe vazio (não preencha com 'N/A' ou similar — deixe em branco)
- Datas no formato BR (DD/MM/AAAA)
- Valores em formato BR (vírgula decimal)
- No final, liste linhas onde algum campo crítico ficou vazio e que ele provavelmente vai questionar.
```


### Briefing de mudança de regime tributário

_Pensando em sair do MEI, do Simples ou virar Lucro Presumido._


```
Estou avaliando mudança de regime tributário. Monte um briefing técnico para discutir com meu contador.

MINHA SITUAÇÃO
- Regime atual: [MEI / Simples / Presumido / Real]
- Faturamento últimos 12 meses: R$ [X]
- Projeção próximos 12 meses: R$ [Y]
- Atividade principal (CNAE): [xxx]
- Anexo Simples atual: [I/II/III/IV/V]
- Funcionários CLT: [n]
- Pró-labore atual: R$ [x]
- Margem líquida média: [%]

QUERO AVALIAR
[Mudar para X / continuar onde está mas confirmar]

RESPONDA:

1. SIMULAÇÃO COMPARATIVA da carga tributária nos cenários: atual vs alternativas viáveis (mostrar % efetivo sobre receita)
2. PRÓS E CONTRAS de cada cenário (não só tributário — também burocracia, exigências contábeis, limites de faturamento)
3. PONTO DE INFLEXÃO: a partir de qual faturamento a mudança passa a compensar?
4. RISCOS de não mudar (passar do limite e cair na malha) ou de mudar (ficar num regime mais caro à toa)
5. PERGUNTAS para levar pro contador

Deixe claro que isso é uma simulação aproximada e a decisão final precisa ser do contador com base nos dados completos.
```


### Gerar histórico anual condensado

_Contador precisa do ano inteiro pra fazer DEFIS/IRPJ e você só tem dados soltos._


```
Preciso consolidar [ano] inteiro num único documento para meu contador fechar [DEFIS / IRPJ / DIRPF].

Entrada: vou te passar dados de cada mês (pode ser bagunçado).

Saída:

1. RESUMO ANUAL
   - Faturamento bruto total
   - Faturamento por mês (tabela 12 linhas)
   - Receita por cliente (top 10 clientes do ano)
   - Receita por tipo de serviço/produto

2. DESPESAS ANUAIS POR CATEGORIA (top 15)

3. TRIBUTOS PAGOS NO ANO (mês a mês: DAS, INSS, IRRF, ISS retido, etc)

4. EVOLUÇÃO DO SALDO BANCÁRIO (saldo no último dia de cada mês)

5. DESTAQUES DO ANO
   - Mês de maior faturamento
   - Mês de pior resultado
   - Maior despesa única
   - Cliente que mais cresceu
   - Cliente que sumiu

6. PENDÊNCIAS/INCONSISTÊNCIAS detectadas que merecem atenção antes do fechamento

Dados (mês a mês):
[cole aqui]
```


## Saúde Financeira e Decisões Rápidas


### Diagnóstico rápido de saúde financeira

_Olhar pro mês e entender se a empresa tá indo bem ou não._


```
Faça um DIAGNÓSTICO de saúde financeira do meu negócio com base nos dados de [mês/ano] que vou te passar. Estrutura:

💚 PONTOS FORTES (3 itens)
💛 ATENÇÃO (3 itens)
🔴 ALERTAS CRÍTICOS (até 3 itens — só os realmente sérios)

Indicadores que devem aparecer no diagnóstico:
- Margem operacional (lucro / receita)
- Concentração de clientes (% do maior cliente sobre o total)
- Liquidez (saldo / despesas mensais médias = quantos meses de caixa)
- Inadimplência (recebíveis em atraso / faturamento)
- Crescimento receita mês vs mês anterior
- Crescimento despesas mês vs mês anterior
- Pró-labore como % da receita (sinal de sustentabilidade do dono)

No final, dê 1 RECOMENDAÇÃO DE ALTO IMPACTO para os próximos 30 dias. Seja específico — não fale 'reduza despesas', fale qual despesa e quanto.

Dados:
[cole aqui]
```


### Pode comprar isso ou não?

_Decisão rápida de compra dentro do bom senso financeiro._


```
Estou pensando em comprar [item] por R$ [valor]. Pagamento: [à vista / parcelado em X vezes].

MINHA SITUAÇÃO HOJE
- Saldo em conta: R$ [x]
- Despesas fixas mensais: R$ [y]
- Receita média mensal: R$ [z]
- Recebíveis a vencer próximos 30d: R$ [w]
- Compromissos a pagar próximos 30d: R$ [v]

IMPACTO ESPERADO
[descreva como esse item ajuda o negócio — substitui custo? aumenta receita? necessidade urgente? quero/desejo?]

ME DIGA
1. SE eu posso comprar (semáforo verde/amarelo/vermelho)
2. POR QUE (com números, não conversa fiada)
3. SE NÃO, em quanto tempo eu deveria conseguir comprar mantendo o ritmo atual
4. ALTERNATIVAS: pagar à vista vs parcelar vs adiar vs alugar/assinar
5. UMA pergunta crítica que devo me fazer antes de finalizar a compra
```


### Projeção de fluxo de caixa 90 dias

_Antecipar aperto antes que aconteça._


```
Monte uma projeção de fluxo de caixa para os próximos 90 dias.

ENTRADAS PREVISÍVEIS
- [liste recebimentos confirmados ou recorrentes com datas]

SAÍDAS PREVISÍVEIS
- [liste despesas fixas, parcelas, tributos, etc]

SALDO INICIAL: R$ [x] em [data]

FAÇA:

1. Tabela semana a semana (13 semanas) com: entradas | saídas | saldo final da semana
2. Identifique semanas com SALDO NEGATIVO (vermelho) ou abaixo do mínimo de segurança que eu defini: R$ [y]
3. Sugira 3 ações concretas para evitar os apertos identificados (ex: antecipar recebível, parcelar tributo, adiar compra)
4. Apresente o pior cenário: e se 1 cliente importante atrasar 30 dias?
5. Apresente o melhor cenário: e se eu fechar 1 venda extra de R$ [z]?
```


### Quanto eu posso retirar como pró-labore/lucro?

_Decidir quanto sacar pra você sem quebrar a empresa._


```
Quero decidir quanto retirar este mês como [pró-labore / distribuição de lucros / mix dos dois].

DADOS DO MÊS
- Receita: R$ [x]
- Despesas operacionais (excluindo retirada do sócio): R$ [y]
- Tributos do mês: R$ [z]
- Saldo em conta: R$ [w]
- Reserva de segurança alvo: [N] meses de despesa fixa
- Pró-labore atual: R$ [a]

ME AJUDE A DECIDIR

1. RESULTADO LÍQUIDO real do mês: receita - despesas - tributos - pró-labore atual
2. Quanto disso posso DISTRIBUIR como lucros (isento de IR pro sócio se contabilidade regular) sem comprometer reserva
3. Sugestão de SPLIT: pró-labore (sujeito a INSS 11%) vs distribuição (isento) — qual a proporção mais eficiente?
4. Por que NÃO retirar tudo que sobrou (capital de giro, sazonalidade, futuros tributos a pagar)
5. Recomendação final em R$

Não me diga só 'retire X'. Me explique o raciocínio para eu decidir conscientemente.
```


### Análise de lucratividade por cliente

_Descobrir quem é cliente bom e quem dá prejuízo._


```
Vou te passar a relação de receita e custos atribuíveis por cliente nos últimos [N] meses. Quero saber a LUCRATIVIDADE REAL de cada um.

Dados por cliente: receita total | custos diretos (horas/insumos/comissão) | despesas indiretas alocadas

FAÇA:

1. Tabela com: Cliente | Receita | Custo direto | Margem bruta R$ | Margem bruta % | Margem líquida estimada %
2. RANKING dos clientes mais e menos rentáveis
3. CLIENTES DEFICITÁRIOS (margem negativa ou abaixo de 15%) — sinalize claramente
4. Análise de CONCENTRAÇÃO: % da receita nos top 3, top 5
5. RECOMENDAÇÕES:
   - Quais clientes vale negociar reajuste?
   - Quais talvez vale demitir (sim, demitir cliente é estratégia legítima)?
   - Quais investir mais (upsell)?

Dados:
[cole aqui]
```


### Comparar mês atual com média histórica

_Perceber tendências antes que virem problema._


```
Compare o mês [atual] com a MÉDIA dos últimos [6 ou 12] meses.

Dados do mês atual: [cole]
Dados históricos (mês a mês): [cole]

FAÇA:

1. Tabela comparativa em 4 colunas: Indicador | Mês atual | Média histórica | Variação % | Sinal (🔺/🔻/➡️)

Indicadores: receita, despesa total, despesa por categoria principal, margem, número de clientes ativos, ticket médio, prazo médio de recebimento

2. DESTAQUES: 3 variações mais significativas com hipóteses do porquê
3. TENDÊNCIA dos últimos 3 meses (acelerando? desacelerando?)
4. PREVISÃO realista para o próximo mês com base na tendência
5. ALERTAS: indicadores que pioraram 3 meses seguidos = atenção redobrada
```


## Fechamento Anual e Antecipação


### Pré-fechamento: validar o ano antes do contador

_Outubro/novembro — pegar erros antes de virar o ano._


```
Faça um PRÉ-FECHAMENTO ANUAL do meu negócio. Objetivo: encontrar erros, lacunas e oportunidades AGORA, com tempo de corrigir antes do contador fechar oficialmente em janeiro/fevereiro.

Dados do ano até [mês]: [cole aqui consolidado]

CHECKLIST DE VALIDAÇÃO

1. INTEGRIDADE
   [ ] Todos os meses têm extrato bancário?
   [ ] Todos os meses têm pelo menos 1 lançamento? (mês vazio = suspeito)
   [ ] Saldo final de cada mês = saldo inicial do seguinte?
   [ ] Total de NFs emitidas bate com receita declarada nos PGDAS?

2. CATEGORIZAÇÃO
   [ ] Categorias principais são consistentes ao longo do ano?
   [ ] Existe categoria 'NÃO IDENTIFICADO' ou 'OUTROS' acima de 5%? (sinal de bagunça)

3. TRIBUTOS
   [ ] DAS pago todos os meses?
   [ ] Pró-labore pago e INSS recolhido?
   [ ] Limite do Simples (R$ 4,8 mi) respeitado?
   [ ] Limite do MEI (R$ 81 mil) respeitado se for o caso?

4. OPORTUNIDADES
   [ ] Fator R favorável para anexo do Simples?
   [ ] Existe possibilidade de adiantar despesas/investimentos para reduzir tributo?
   [ ] Distribuição de lucros pendente?

Me entregue cada item respondido com base nos dados, sinalizando ✅ ok / ⚠️ verificar / 🔴 corrigir.
```


### Simulação tributária do ano e estratégias de fim de ano

_Decidir entre adiantar/postergar movimentos antes de 31/12._


```
Estamos em [mês/ano]. Faltam [N] meses para fechar o exercício. Quero AVALIAR ações de fim de ano para otimizar carga tributária [legalmente].

MINHA SITUAÇÃO
- Regime: [Simples / Presumido / Real]
- Faturamento acumulado YTD: R$ [x]
- Projeção do faturamento até 31/12: R$ [y]
- Anexo Simples atual: [I/II/III/IV/V]
- Limite que estou monitorando: [Simples R$ 4,8mi / MEI R$ 81k / sublimite ICMS R$ 3,6mi]

ME APRESENTE

1. RISCOS de ultrapassar limite e o que acontece se ultrapassar
2. AÇÕES LEGAIS de adiamento de receita (postergar emissão de NF para janeiro próximo, se contratualmente possível)
3. AÇÕES de antecipação de despesas dedutíveis (compras de insumos, pagamento adiantado de fornecedores) — relevante pra Lucro Real / Presumido
4. DISTRIBUIÇÃO DE LUCROS antes de virar o ano: vale a pena? quanto?
5. PRÓ-LABORE: ajustar antes de 31/12?
6. INVESTIMENTOS em imobilizado para gerar depreciação (se Lucro Real)

Deixe explícito: cada sugestão deve respeitar substância econômica e norma — nada de simulação ou planejamento abusivo.
```


### Achar despesas perdidas que podiam ser deduzidas

_Recuperar deduções que ficaram esquecidas no ano._


```
Vou te passar a lista completa de despesas pessoais (cartão pessoal, conta corrente PF, PIX da PF) do ano. Atue como se fosse meu olhar de detetive: identifique despesas que provavelmente são EMPRESARIAIS e foram pagas pelo bolso pessoal por engano ou conveniência, e portanto deveriam ter sido reembolsadas pela empresa OU lançadas como pró-labore in natura.

MEU NEGÓCIO: [descreva atividade]

FAÇA
1. Liste despesas suspeitas de serem empresariais
2. Justifique cada uma
3. Calcule o total potencial 'perdido' que poderia ter virado dedução
4. Avalie se ainda dá pra recuperar (transferindo da PJ pra PF como reembolso retroativo) ou se já passou o ponto
5. Recomende processo daqui pra frente para não perder mais

IMPORTANTE: seja conservador. Reembolso retroativo de despesa pessoal é zona cinzenta. Sinalize claramente quando a operação envolve risco fiscal vs quando é claramente legítima (ex: viagem 100% comercial paga no cartão pessoal por imprevisto).

Despesas:
[cole aqui]
```


### Calendário tributário personalizado do próximo ano

_Planejar pagamentos de tributos do ano que vem com antecedência._


```
Monte meu CALENDÁRIO TRIBUTÁRIO E CONTÁBIL para [próximo ano].

MINHA EMPRESA
- Regime: [Simples / Presumido / Real]
- Tem funcionário CLT? [sim/não]
- Pró-labore mensal? [sim — R$ x / não]
- Atividade tem ISS retido? [sim/não]
- Tem ICMS-ST ou DIFAL? [sim/não]

MONTE

Tabela mês a mês (12 meses) com:
| Data | Obrigação | Descrição rápida | Penalidade se atrasar |

Incluir:
- DAS Simples (todo dia 20)
- INSS sobre pró-labore (dia 20)
- DARF IRRF retido (último dia útil)
- DIRF / DEFIS / DIRPF (anuais)
- ECF / ECD se aplicável
- DCTFWeb / eSocial se aplicável
- ICMS / ISS se aplicável
- 13º salário (nov/dez)
- Férias coletivas / individuais
- Renovação de alvará / inscrição municipal

No final, inclua:
- 5 'lembretes ANTES do prazo' que poupam dor de cabeça (ex: 'no dia 15 já tenha o cálculo feito pro DAS dia 20')
- Lista de obrigações que dependem de movimentação (só preciso enviar SE tiver ato societário, etc)
```


### Identificar receita ou despesa de competência errada

_Receita/despesa lançada no mês errado distorce a DRE._


```
Atue como contador rigoroso. Analise meus lançamentos do ano e identifique CASOS DE COMPETÊNCIA ERRADA — quando a receita ou despesa foi lançada num mês diferente do que aconteceu economicamente.

EXEMPLOS típicos:
- NF emitida em dezembro, paga em janeiro — pertence a dezembro (regime competência) mas foi lançada como receita em janeiro
- Aluguel de janeiro pago em 28/12 — despesa é de janeiro, não de dezembro
- Serviço prestado em outubro, faturado em dezembro — competência outubro
- Software anual pago em janeiro — deveria ser rateado nos 12 meses

FAÇA
1. Liste lançamentos com possível erro de competência
2. Para cada um, indique: data lançada, data correta de competência, valor, justificativa
3. Mostre o impacto de corrigir: como ficaria a DRE de cada mês afetado antes/depois
4. Sinalize quais correções são RELEVANTES (mexem em mais de R$ X) e quais são imateriais
5. Avalie se vale a pena corrigir ou conviver com a distorção (depende do regime e do uso da informação)

Regime atual: [Simples — caixa | Presumido — caixa ou competência | Real — competência]

Dados:
[cole aqui]
```


### Lições aprendidas do ano + 3 metas pro próximo

_Reflexão estratégica baseada em dados pra começar o ano novo melhor._


```
Encerramos [ano]. Com base nos dados que vou te passar (DRE consolidada, evolução mensal, top clientes, top despesas, fluxo de caixa do ano), faça uma análise no formato:

📈 O QUE FUNCIONOU
- 3 coisas com evidência numérica (não ache, prove)

📉 O QUE NÃO FUNCIONOU
- 3 coisas com evidência numérica

🎯 3 METAS NUMÉRICAS PARA [próximo ano]
Para cada meta:
- Métrica
- Baseline atual
- Meta
- Por que ela importa
- 1 hábito mensal que ajuda a alcançá-la

⚠️ 3 RISCOS A MONITORAR
- Riscos baseados em padrões observados (ex: concentração crescente em 1 cliente, despesa fixa subindo mais rápido que receita)

💡 1 INSIGHT NÃO ÓBVIO
- Algo que provavelmente o dono não percebeu olhando o dia-a-dia

Seja específico, baseado em dados, e evite generalidades de coach motivacional.

Dados do ano:
[cole aqui]
```
