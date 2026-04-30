# ReciboAI

Foto do recibo entra, lançamento categorizado sai — pra PJ que odeia planilha.

## Como rodar

```bash
pip install -r requirements.txt
cp .env.example .env       # edite SECRET_KEY e ANTHROPIC_API_KEY
python app.py
```

Abra http://localhost:5000.

Sem `ANTHROPIC_API_KEY` o app continua funcionando — a extração cai num
stub determinístico, e você completa os campos manualmente. Útil pra dev.

## Features implementadas

- **auth** — cadastro/login com bcrypt (`werkzeug.security`) + sessão Flask, decorador `@login_required`.
- **upload_recibo** — drag-and-drop ou click, aceita JPG/PNG/WEBP/PDF até 16MB, salva em `uploads/<user_id>/`.
- **extracao_ia** — chama Claude Sonnet 4.6 Vision (`claude-sonnet-4-6`) com prompt em PT-BR pedindo JSON estrito; faz fallback se a chamada falhar.
- **categorizacao_auto** — heurística por palavras-chave (Uber, GitHub, posto…) + memória por fornecedor: ao corrigir a categoria de um recibo, o próximo do mesmo fornecedor já vem certo.
- **dashboard_export** — lista filtrável por mês e busca por fornecedor/CNPJ, totais por categoria, export CSV (`;` + BOM, abre direto no Excel BR).
- **billing stub** — `/billing/upgrade` ativa plano Pro e remove o limite de 10 recibos/mês do Free.

## Estrutura

```
app.py                  Flask em arquivo único (~500 linhas)
templates/
  base.html             layout escuro + Tailwind CDN + htmx
  index.html            landing logada/deslogada (login + signup)
  dashboard.html        upload + filtros + tabela + totais
  receipt_detail.html   edição manual e correção de categoria
landing.html            página estática pra Netlify/Vercel
recibo.db               SQLite (criado no startup)
uploads/                arquivos enviados (criado no startup)
```

## Próximos passos sugeridos

- **OCR de PDF** — hoje PDF passa pelo stub; integrar `pdf2image` + Vision ou Tesseract local.
- **Stripe real** — substituir o stub `/billing/upgrade` por checkout + webhook.
- **Reset de `recibos_mes`** — cron mensal (ou job no primeiro upload do mês) zerando o contador.
- **Relatório por contador** — botão "enviar por email" gerando ZIP com CSV + arquivos originais.
- **Multi-tenant** — empresas com múltiplos usuários compartilhando recibos.
- **Receitas além de despesas** — separar entrada/saída pra DRE simples.
- **Integração Banco** — importar OFX e casar com recibos.
