# Insight image prompts

All Insight illustrations are one series: **minimal editorial ink drawings**. Black hand-drawn line, cobalt blue and a touch of cyan on warm off-white paper, one clear idea from the article, and plenty of empty space for the headline.

## How to keep the series consistent
1. Generate four variations for each prompt and pick the one where the idea reads at a glance.
2. Use the link of the first chosen image (the AI article, the paper wave) as the style reference for every new prompt: add `--sref <link> --sw 250` at the end.
3. If pink, red, yellow or made-up letters appear, regenerate or repaint that area with “plain off-white paper”.

## Four images per article
- **Top of the article:** the clearest image, with empty space on one side. File: `<slug>-cover.jpg`.
- **Thumbnail on the list:** the most compact image, it must read when small. File: `<slug>-thumb.jpg`.
- **Two images inside the text:** placed after the section they illustrate. Files: `<slug>-1.jpg`, `<slug>-2.jpg`.

Save as JPG into `inda-group.com/public/media/insights/`. The site picks them up by file name.

## Base prompt
Write one idea from the article in the first sentences, then add this style block:

`Strict palette: black ink, deep cyan #0078AA, a touch of bright cyan #00AEEF and green #A6CE38, warm off-white paper. Clean hand-drawn line, subtle risograph texture, quiet and intelligent mood, in the style of Economist and Financial Times illustrations. --ar 16:9 --style raw --v 7 --s 120 --no pink, red, yellow, sparkles, plants, children, sun, text, letters, signs, numbers`

---

## Will AI replace IT professionals, or redefine their value?
`will-ai-replace-it-professionals` · idea: AI produces endless output, a person decides what is valid.

`Minimal editorial ink illustration for a business article about AI and human judgement. On the right, an endless ribbon of printed paper pours down from above like a wave, rendered in cobalt blue and off-white with loose ink linework. In the centre-right, a single senior consultant in a dark suit, drawn larger and with a calm, serious expression, holds one sheet up and reads it carefully. Vast empty off-white space on the left. [style block]`

## DORA and your IT suppliers
`dora-it-suppliers` · idea: the bank checks every outside consultant at the entrance.

`Minimal editorial ink illustration for a business article about banks checking their IT suppliers under new EU rules. A tall, calm bank building drawn in loose ink lines, its entrance a narrow gate. A single consultant in a dark suit with a laptop under his arm waits at the gate, while a bank officer at a small desk runs a finger down a very long register list that unrolls across the ground like a scroll. A few contract pages with stamps drift in the air. Vast empty off-white space on the left for a headline. [style block]`

## Why UAT becomes the bottleneck
`uat-core-banking-bottleneck` · idea: a bottle full of test tasks crowding at the narrow neck.

`Minimal editorial ink illustration for a business article about testing bottlenecks in banking IT projects. A huge glass bottle lies on its side across the ground, packed with paper test cards and sticky notes that crowd towards its narrow neck. At the neck, a single tester in shirt sleeves pulls the cards out one by one and checks each against a clipboard. In the background on the right, a bank clerk behind a small counter serves a customer and glances back over his shoulder at the bottle. Vast empty off-white space on the left for a headline. [style block]`

## Core banking migration risks
`core-banking-migration-risks` · idea: moving the bank over one weekend, across a narrow bridge.

`Minimal editorial ink illustration for a business article about the risks of moving a bank to a new core system over one weekend. In the lower right half of the frame: an old stone bank building with columns, a new glass tower on the far right, and between them a narrow wooden rope bridge over a deep gap. A small team in shirt sleeves carefully carries a heavy safe, filing cabinets and stacks of ledgers across the bridge. In the middle of the bridge a programme lead holds a long checklist and looks up at a large round clock floating in the air. Vast empty off-white space across the upper left for a headline. [style block]`

## Temenos specialists: three models
`temenos-specialists-engagement-models` · idea: three ways in, three doors into one bank.

`Minimal editorial ink illustration for a business article about three ways to bring outside specialists into a bank's IT team. On the right half, one calm bank building with three different doors side by side: through the first door a single consultant with a laptop joins a small team at a shared desk; through the second door a compact group of three walks in together behind their own lead; through the third door a neat service counter runs on its own with a steady line of documents passing through. A bank manager stands in front, comparing the three doors with a thoughtful look. Vast empty off-white space on the left for a headline. [style block]`

## Why S/4HANA transformations fail
`why-s4hana-transformations-fail` · idea: a half-built machine, missing seniors, messy data, a deadline.

`Minimal editorial ink illustration for a business article about why large ERP transformations fail. On the right half, a huge half-built machine made of gears, conveyor belts and warehouse shelves. A few junior workers on tall ladders look at the blueprint, confused, while the senior engineer's chair stands empty. Below, a tangled heap of mismatched boxes and folders waits to be loaded onto a conveyor. In the background a large wall calendar with pages flying off. Vast empty off-white space on the left for a headline. [style block]`
