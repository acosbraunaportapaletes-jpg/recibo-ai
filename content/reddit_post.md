**Title** (84 chars):
I built a receipt-to-bookkeeping app for my dad after he lost $3k in deductions

**Body** (~2,100 chars):

My dad runs a small electrical contracting business. Solo operator, maybe 40 jobs a month. Last March he sat down with his accountant for the annual close and got the news: about $3k in deductible expenses got tossed because the receipts were either lost, faded, or shoved in a drawer with no idea what category they belonged to.

His "system" was a shoebox. Literally. And when I pushed him to use a spreadsheet, he tried for two weeks and gave up. His exact words: "I'm an electrician, not an accountant. I want to fix wires, not type."

I started looking around at what existed. The big accounting suites assume you already speak the language — chart of accounts, debits/credits, expense categories with weird names. The receipt-scanning apps mostly do OCR and dump the text on you, leaving the categorization manual. And every single one wants a monthly subscription that costs more than my dad's actual bookkeeping time is worth to him.

So I started hacking on a stupidly simple flow:
1. Take a photo of the receipt with your phone
2. Done

The app extracts the merchant, amount, date, and tax info, then auto-categorizes it based on the merchant + line items + the user's business type. If it's not 90%+ confident, it asks one yes/no question instead of dumping a form. Each correction trains it for that specific user, so by month two it's basically silent.

I called it ReciboAI (recibo = receipt in Portuguese, since I started with Brazilian small businesses where the bookkeeping pain is even worse — but it works in English too now).

What surprised me building this:
- The OCR part is the easy part. Categorization is where everyone gets it wrong, because the same merchant means different things for different businesses (Home Depot is "supplies" for an electrician but "office" for a dentist).
- Users don't want reports. My dad has never once opened a dashboard. He just wants the year-end export to hand his accountant.
- The killer feature ended up being the WhatsApp integration — he just forwards the photo and gets a thumbs-up reply.

It's been running for about 6 months with ~80 paying users (mostly Brazilian sole proprietors), and the retention is wild compared to anything else I've built. People don't churn from a tool that replaces a shoebox.

My question for the group: for those of you building for non-technical SMBs, **how are you handling onboarding without scaring them off?** I'm finding that even a 3-step setup wizard loses 40% of signups. Curious if anyone's cracked the "zero-friction first value" thing for this audience.

---

Char count: ~2,100. Want me to tighten it further or adjust the tone (more humble, more punchy, etc.)?