# Captain650 Janata — Buyer FAQ (Hinglish)

Seedha jawab, no sales talk. English detail chahiye to
[README](../README.md) aur [FREE_SCAN.md](FREE_SCAN.md) padho.

## Janata hai kya?

Janata ek open-source market-test tool hai. Isme **10,000 synthetic
Indian customer personas** hain — 100 mohalle, har mohalle me 100
personas, upar 10 department heads, aur sabse upar boss
**Captain650**. Tum apna product, price, channel (jaise quick
commerce, local store, online marketplace) aur claims (jaise COD,
free delivery, discount) dete ho. Har persona vote karta hai:
**buy / maybe / no**. Result me milta hai demand %, price curve
(kis price par kitne log kharidenge), segment aur language-wise
breakdown, top objections (log kyu mana kar rahe hain), aur
Captain650 ka verdict: **launch / test-price / rework**.

Matlab: stock, ads ya bade survey par paisa lagane se pehle ek
sasta, transparent sanity check.

## Janata kya NAHI hai? (yeh sabse important hai)

- Yeh **real customers nahi hain**. Personas deterministic,
  rule-based synthetic archetypes hain — computer ke banaye hue
  namune, asli insaan nahi.
- Yeh **10,000 LLM/AI chatbots nahi hain**. Scoring ke rules public
  hain, code me dikhte hain, koi chhupa hua model nahi hai.
- Yeh **real market research ka replacement nahi hai**. Yeh sirf
  ek directional pre-test hai — badi galtiyan (galat price, galat
  channel, galat segment) saste me pakadne ke liye. Asli paisa
  lagane se pehle real customers se validate karna hi padega.
- Koi **accuracy ya sales ki guarantee nahi** hai. Jo tool aisi
  guarantee de, usse bacho — humse bhi, agar hum kabhi dein to.

## Price kitna hai?

Code aur tool **hamesha free** hai (open source, MIT). Paisa sirf
done-for-you report ka hai — variant testing, interpretation aur
Captain650 ki judgement ka.

| Pack | India | Global | Turnaround |
|---|---|---|---|
| Free Demo Scan | ₹0 | $0 | self-serve turant; issue par 3 working days, best effort |
| Janata Test | ₹2,999 | $79 | 48 hours, up to 3 variants |
| Launch Pack | ₹9,999 | $249 | 4 days, up to 10 variants + A/B compare |
| Scale Retainer | ₹24,999/mo | $599/mo | 24h priority, up to 40 tests/mo |

Public revenue abhi **₹0 / $0** hai. Ek bhi paid customer nahi aaya
hai abhi tak, aur yeh baat hum chhupate nahi — ledger me saaf
likha hai. Fake sales, fake testimonial, fake customer: kabhi
nahi.

## Free scan kaise milega?

Do tareeke, same engine, same number:

1. **Khud chalao (sabse private):** `python3 -m janata650 demo`,
   phir apne product ke liye `python3 -m janata650 test ...`.
   Kuch bhi tumhare computer se bahar nahi jata.
2. **GitHub issue se:** repo `Kunal650/captain650-janata` par
   **Free Demo Scan** issue kholo — product, category, price,
   channel, claims bharo. Jawab usi issue par milega: buy/maybe/no
   %, top objections, verdict, language-wise demand aur result
   hash.

Free me 1 offer milta hai. Variant compare, price write-up aur
written report paid packs me hai. Free wala number asli number hai,
koi dark pattern nahi.

## Order kaise karu paid report ke liye?

1. Pehle free sample report dekho
   ([SAMPLE_REPORT.md](SAMPLE_REPORT.md)) — woh ek **fictional
   product** par hai, saaf labelled hai, taaki tumhe pata ho paid
   report me exactly kya milta hai.
2. Quote lo: `python3 -m janata650 quote --pack janata_test`
   — quote ka hash khud verify kar sakte ho.
3. Repo par **Paid Report** issue kholo, sirf offer details ke
   saath. Payment seedha arrange hota hai — koi fake checkout,
   koi payment link issue comments me nahi (agar koi wahan link
   de, woh hum nahi hain).
4. Report pack ke turnaround me milti hai, result hashes ke saath
   jo tum free CLI se khud recompute kar sakte ho.

## Privacy ka kya scene hai?

- **GitHub issue PUBLIC hota hai** — poori duniya dekh sakti hai.
  Unreleased ya sensitive product free-scan issue me mat dalo.
  Uske liye khud CLI chalao (fully private) ya paid pack lo
  (private delivery ho sakti hai).
- Issue me kabhi phone number, payment detail ya password mat
  dalo.
- Paid order book me tumhari pehchan sirf ek **hash** ke roop me
  store hoti hai, naam nahi. Public ledger me sirf hashes aur
  headline numbers jate hain, private data nahi.

## Language-wise result ka matlab kya hai?

v1.3.0 se har test me demand **preferred language** ke hisab se
bhi dikhta hai (hindi, tamil, telugu, bengali, marathi, kannada,
malayalam, gujarati, punjabi, english), aur top city-tier ×
language cells bhi — jaise metro/hindi ya tier2/malayalam. Isse
pata chalta hai pilot kis sheher se shuru karein aur copy kis
language me pehle likhein.

Ek imaandaar baat: language scoring ka input **nahi** hai.
Language slices usi vote ko dobara jod kar dikhate hain; farak
mohalle ke mix (city tier, income, channel) ki wajah se aata hai
jo us language ke saath juda hai. Hum yeh claim nahi karte ki
koi language demand "cause" karti hai.

## Result par bharosa kaise karu?

Bharosa mat karo — check karo. Sab kuch open source aur
deterministic hai: same seed + same offer = same result hash,
har machine par. `python3 -m janata650 verify` chalao, ledger
chain aur roster khud recompute hoga. Guide:
[AUDIT.md](AUDIT.md). Numbers galat lagein to code khula hai —
scoring rules, persona weights, sab public hai, cited correction
welcome hai.

## Phir bhi sawal hai?

Repo par issue kholo: `Kunal650/captain650-janata`. Offer details
ke alawa kuch private mat dalna. Captain650 boss hai, jawab wahi
dega — seedha, bina ghumaye.
