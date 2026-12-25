---
title: "When did painted babies start looking like babies?"
subtitle: "Measuring 2,736 paintings of Mary and Jesus across 700 years reveals two separate shifts, 170 years apart"
author: "Brian Chao"
date: "2026-12-25"
---

# When did painted babies start looking like babies?

![Twelve painted faces of the Christ Child from 1215 to 1506, grouped into small adult, long boyhood, and real baby eras](figures/fig1_faces_timeline.svg)
*Figure 1: **The face of the Christ Child across three centuries.** Twelve dated paintings from Wikimedia Commons, cropped tight around the Child's face. Before 1250, he looks like a stern, small adult. From roughly 1250 to 1420, he looks like a young boy. Only in the 1420s does he reliably look like an actual infant.*

Walk through the medieval wing of almost any art museum and you will run into the same famous joke: medieval painters could not draw babies. Around 1230, Berlinghiero painted the baby Jesus sitting bolt upright on Mary's arm, holding a scroll in one hand and raising two fingers of the other in blessing. His hairline is high, his nose is long, and his expression is that of a tired middle-aged judge. Two centuries later, in Masaccio's 1426 altarpiece, those same fingers are in his mouth, and he looks unmistakably like an infant.

I wanted to know *when* that actually happened. I assumed there would be one transition: painters stopped giving the baby Jesus the face of a grown man, and at the same moment he started looking like a baby.

When I measured 2,736 dated paintings of Mary and Jesus from 1200 to 1900, the data told a much stranger story. **Painted babies got young twice, about 170 years apart, for two different reasons:**

1. **Around 1255** (95% CI: 1246–1265), painters in Tuscany stopped giving the Child the face of a grown man. He did not become a baby—he became a **boy**.
2. **Around 1426** (95% CI: 1412–1443), the boy finally became a **real baby**. This time his head proportions, body proportions, and clothing all changed together.

Between those two shifts sits a century-long "boyhood" that I had never heard anyone describe. For most of the 1300s, the typical painted Jesus looks four to six years old—even though painters already knew how to paint a convincing infant when they wanted to.

---

## How we measured 2,736 paintings

Before looking at the curves, it is worth being completely transparent about how the paintings were collected, which models touched them, and how we kept the models from cheating by reading the style or date of a painting.

![Four-stage measurement pipeline: dated corpus, InsightFace and YOLO11x-pose detection, blind grayscale face crop into Qwen3-VL-32B-Instruct, and token-probability outputs with Claude and UTKFace validation](figures/fig2_pipeline.svg)
*Figure 2: **The art-analysis pipeline.** Every painting passes through face and body-pose detection (`InsightFace` + `YOLO11x-pose`), then each face is cropped tight and stripped of color, title, date, and background before `Qwen3-VL-32B-Instruct` estimates its apparent age from exact token probabilities.*

### 1. Building a clean, dated corpus
We gathered paintings of Mary and the Christ Child from **Wikimedia Commons** and **Wikidata**, selecting strictly by title or listed subject so that the appearance of the Child never influenced what entered the dataset. We kept only works dated to within roughly ±20 years (dropping vague century-only attributions), and manually filtered out copies, sculptures, wrong detections, and heavily repainted panels. That left **2,736 distinct paintings by 1,480 painters** spanning 1200 to 1900.

### 2. Models used in the analysis
Rather than relying on a single black-box prompt, we combined four specialized vision and language models so that perceptual age ratings could be cross-checked against objective geometry:

| Stage | Model | What it measures |
|---|---|---|
| **Face & landmark detection** | `InsightFace` (`buffalo_l` / `SCRFD` + 68-pt & 106-pt landmarks) | Locates every face in the painting, estimates head yaw/pitch, and extracts **11 geometric face ratios** (eye-to-mouth, eye-to-nose, face width, etc., yaw-corrected and calibrated on real-age photographs from `UTKFace`). |
| **Body proportion measurement** | `YOLO11x-pose` | Detects body joints on the Child so we can measure **height in heads** (total body length divided by head length) and directly test Leonardo da Vinci's famous complaint about 8-head-tall painted babies. |
| **Blind age & trait rating** | `Qwen3-VL-32B-Instruct` | First views the full painting with numbered bounding boxes to identify which box is the Child and which is Mary (explicitly instructed to use body size and position, *not* facial age). Then views each face **alone, cropped tight and converted to grayscale**, with no date, artist, title, or surrounding context. |
| **Independent validation** | Two blind `Claude` raters | Rated 599 faces independently under the same blind protocol to verify that the age signal is not an artifact of one model family. |

### 3. Why exact token probabilities (and grayscale crops) matter
If you show a vision-language model a full gold-ground medieval painting and ask how old the baby looks, it can easily recognize the 13th-century style and guess from art-history clichés. Cropping tightly to the face and converting to autocontrasted grayscale removes the gold background, the robes, the scroll, and the color palette. Both the Child and Mary go through the exact same prompt, and the model is never told which person it is looking at.

Instead of sampling free-text answers, we extract the exact first-token softmax probabilities over seven age brackets (`0–2`, `3–6`, `7–12`, `13–19`, `20–35`, `36–55`, `55+`), running every face twice—once in forward option order (`A` to `G`) and once in reversed order (`G` to `A`)—and averaging the two distributions to eliminate option-order bias. We define:
- **Looks grown up (13+):** more than 50% probability assigned to ages 13 and up.
- **Looks like a baby (0–2):** more than 50% probability assigned to ages 0 to 2.
- **Looks like a boy (3–12):** the remaining middle group.

We also ask `Qwen3-VL-32B-Instruct` simple yes/no questions (again via first-token softmax) about facial features (chubby cheeks, wrinkles, receding hairline, stern expression) and scene context (nudity, long robe, blessing gesture or scroll, gold ground, room or landscape). Finally, we fit logistic S-curves to each share over time and compute 95% confidence intervals by bootstrapping over painters (1,500 resamples for the main curves, 300 for secondary tests).

---

## Two changes, about 170 years apart

Why not just plot a single line showing the average age of the baby over time? I actually tried that first—and it nearly hid the entire story. An average gets pulled upward by a few noisy readings (blurred photos or damaged faces rated 30+), and even a median age of "5 years" in the 1300s is ambiguous: does it mean half the paintings show babies and half show adults, or does it mean painters were genuinely painting five-year-old boys?

Splitting the paintings into three explicit age groups—**grown up (13+)**, **boy (3–12)**, and **baby (0–2)**—answers that immediately (Figure 3).

![Share of dated paintings where the Child looks 13+ (adult), 3-12 (boy), or 0-2 (baby) from 1200 to 1700, showing turning points at 1255 and 1426](figures/fig3_age_shares.svg)
*Figure 3: **The three-way age breakdown exposes the 170-year gap.** Before 1250, nearly 80% of painted Children look grown up (13+, orange). That share collapses around **1255** (95% CI: 1246–1265), but real babies (0–2, blue) do not take over until **1426** (95% CI: 1412–1443). In between, 50% to 70% of all paintings sit in the middle state—a young boy (3–12, green). Thin vertical bars show 95% painter-level bootstrap intervals.*

Before 1250, four out of five Children look grown up and zero look like babies. Around 1255, the grown-up face collapses within roughly a single generation—but instead of jumping to infancy, the curve pours into the middle **boy (3–12)** band, which holds 50% to 70% of all paintings for the next century and a half. Only in the 1420s does the **baby (0–2)** share surge from about 34% to over 63%, where it stays flat for the next 250 years (changing by 0 ± 4 percentage points per century between 1450 and 1700).

| Period | Works | Looks grown up (13+) | Looks like a boy (3–12) | Looks like a baby (0–2) | Median apparent age |
|---|---:|---:|---:|---:|---:|
| 1200–1249 | 15 | 80% | 20% | 0% | 20 yr |
| 1250–1274 | 18 | 33% | 67% | 0% | 11 yr |
| 1275–1299 | 24 | 21% | 71% | 8% | 9 yr |
| 1300–1324 | 41 | 17% | 68% | 15% | 6 yr |
| 1325–1399 | 218 | 16% | 53% | 31% | 5 yr |
| 1400–1424 | 70 | 13% | 53% | 34% | 4 yr |
| 1425–1449 | 81 | 2% | 35% | 63% | 1 yr |
| 1500–1524 | 584 | 3% | 25% | 72% | 1 yr |

---

## His mother never changed

There is an obvious objection to Figure 3: what if the vision model is just reacting to medieval painting style? Maybe flat Byzantine brushwork makes *every* face look older, and softer Renaissance shading makes *every* face look younger.

We have a built-in control sitting right next to Jesus in every single painting: **Mary**. We ran her face through the exact same grayscale crop and blind prompt. Figure 4 compares the median apparent age—and the middle 50% spread (interquartile range)—of Mary and Jesus across all 700 years.

![Median apparent age and interquartile range of Mary versus Jesus from 1200 to 1900](figures/fig4_mother_vs_child.svg)
*Figure 4: **Mary stays 24–27 for seven centuries while her son drops in two distinct steps.** Solid lines show the 25-year bin median; shaded bands show the 25th to 75th percentiles across paintings. Mary's apparent age barely budges from 1200 to 1900, ruling out a generic shift in painting style. Jesus falls from ~21 years before 1250 to a century-long plateau at 4–6 years (1300–1424), then drops to ~1 year after 1425.*

Mary spends the entire 13th, 14th, and 15th centuries looking 26 to 27 years old, and never drifts outside 24–27 across seven centuries. Whatever changed in 1255 and 1426 happened specifically to the Child.

---

## The order of events: role first, body second, background last

To understand *what* actually changed at each turning point, we fit the same S-curve to nine separate visual measurements: facial features, geometric face proportions from `InsightFace`, clothing and gesture, and the painting's background. When you line up all nine turning points chronologically (Figure 5), they fall cleanly into three distinct clusters.

![Chronological timeline of nine visual changes between 1200 and 1500, grouped into Step 1 (Role), Step 2 (Body), and Setting](figures/fig5_order_of_events.svg)
*Figure 5: **Nine transitions fall into three separate waves.** Each dot is the logistic midpoint, the thick bar is its 95% confidence interval, and the thin line spans 10% to 90% of the shift. **Step 1 (orange, 1254–1270)** changes the Child's social role—softer cheeks, no adult face, no blessing gesture. **Step 2 (blue, 1410–1428)** rebuilds his actual anatomy and dress—infant facial proportions, no long robe, baby face, nudity. **Setting (gray, 1453–1454)** comes a generation later, when gold grounds give way to real rooms and landscapes.*

| Change | Midpoint | 95% CI | Cluster |
|---|---:|---|---|
| Gets round cheeks | 1254 | 1241–1300 | Step 1: Role |
| Stops looking grown up | 1255 | 1246–1265 | Step 1: Role |
| Stops blessing / holding scroll | 1270 | 1227–1292 | Step 1: Role |
| Face gets infant proportions (11-ratio ruler) | 1410 | 1398–1421 | Step 2: Body |
| Loses the long robe | 1425 | 1395–1438 | Step 2: Body |
| Looks like a baby (0–2 yr) | 1426 | 1412–1443 | Step 2: Body |
| Mostly naked | 1428 | 1360–1448 | Step 2: Body |
| Gold background disappears | 1453 | 1442–1462 | Setting |
| Room or landscape appears | 1454 | 1446–1460 | Setting |

This ordering is the strongest clue we have about *why* the shift happened twice. In Step 1, painters changed the Child's **role**—softening his cheeks and retiring the blessing hand and scroll—while leaving his underlying facial geometry, long robe, and gold background intact. In Step 2, 170 years later, painters changed his **body**. And both shifts happened *before* painters replaced gold backgrounds with realistic rooms and landscapes around 1454. The baby was not just a side effect of Renaissance realism arriving all at once.

![Four landmark paintings: Berlinghiero c. 1230, Duccio c. 1283, Ambrogio Lorenzetti 1319, and Masaccio 1426](figures/fig6_examples_strip.svg)
*Figure 6: **Four paintings that anchor the timeline.** From left to right: Berlinghiero's upright miniature emperor (c. 1230, rated ~24 yr); Duccio's Child pulling Mary's veil (c. 1283, an early ~1 yr baby face); Ambrogio Lorenzetti's wriggling infant (1319, rated ~1 yr in all 11 photographs, a full century before the norm shifted); and Masaccio's solid, finger-sucking baby (1426, right at the Step 2 turning point).*

---

## Step 1 (around 1255): why he stopped being a ruler

### The pre-1250 Child was not a failed baby
Before 1250, the Christ Child is not a clumsy attempt at an infant—he is a deliberate portrait of a miniature sovereign. He sits upright, holds a scroll of scripture, and raises two fingers to bless the viewer. As the National Gallery in London notes of one such panel, he looks ["more like a Roman emperor than a baby"](https://www.nationalgallery.org.uk/paintings/master-of-the-borgo-crucifix-master-of-the-franciscan-crucifixes-the-virgin-and-child). Italian painters inherited this template directly from Byzantine icons, which flooded into Italy after the Fourth Crusade sacked Constantinople in 1204.

### Devotion to a human Christ
Within a single generation after 1250, that imperial face vanishes in Tuscany. Looking at the historical timeline, three forces converged in the exact same decades:

- **A shift toward emotional devotion.** Mendicant friars (Franciscans, Servites, Dominicans) and lay confraternities that gathered to sing hymns to Mary wanted a Christ whom ordinary people could feel affection for—not a distant ruler. Francis of Assisi staged his famous live Christmas crib at Greccio in 1223; the Pope instituted the feast of Corpus Christi ("the body of Christ") in 1264; and most Marian singing groups formed in the 1270s and 1280s.
- **New visual models from Byzantium and Paris.** Bare legs on the Christ Child entered Tuscany from tender Byzantine and Cypriot icons around 1260—visible in Coppo di Marcovaldo's *Madonna del Bordone* of 1261 in Siena, painted for the Servite friars. Art historian Rebecca Corrie argues those bare legs originally symbolized the human body destined to suffer ([Corrie 1996](https://doi.org/10.2307/767226)), while Leo Steinberg links them to Franciscan devotion ([Steinberg 1983](https://archive.org/details/LeoSteinbergSexualityOfChrist)). Meanwhile, Parisian ivory carvers were already producing a playful Child with a "pudgy foot" by about 1270 ([Sand 2014](https://differentvisions.org/issue-four/2019/06/materia-meditandi-haptic-perception-and-some-parisian-ivories-of-the-virgin-and-child-ca-1300/)).
- **Aligning with art-history dates.** Giulia Puma's survey of ~300 Italian Nativity scenes sees the Child turn into "a true nursling" around 1300 under Franciscan influence ([Puma 2012](https://theses.hal.science/tel-02903197v1)), about 45 years after our 1255 date—which makes sense, since we are measuring the *disappearance* of the adult face while she tracks the *arrival* of the newborn. Likewise, the National Gallery of Art notes that the sideways blessing appears in Siena by 1262 and fades around 1300, matching our measured midpoint of **1270** (95% CI: 1227–1292).

That said, "the Franciscans did it" is too tidy on its own. Coppo painted his 1261 panel for the Servites, not the Franciscans, and Duccio's *Rucellai Madonna* (1285)—commissioned by a Florentine lay singing group—still shows the Child blessing.

Two other popular explanations for Step 1 fare even worse on timing:
- **The *Meditations on the Life of Christ*:** Often cited as the textual trigger for a tender Christ Child, this influential Franciscan handbook is now dated to [around 1300](https://real.mtak.hu/78894/1/brepols_final.pdf)—roughly 45 years *after* the adult face had already disappeared.
- **Anti-Cathar polemics:** Cathar heretics denied that Christ had a real physical body and were active in Florence and Orvieto in the 1240s. The timing and geography fit, but there is no documentary link connecting anti-Cathar preaching to Madonna panel iconography.

---

## The long boyhood (1300–1410)

The most surprising part of the data is what happened *after* 1255: for more than a century, almost nothing moved. Throughout the 1300s, only about 29% of painted Children look 0 to 2 years old (15% in 1300–1324, then flat near 30% until 1425; the 100-year slope is +8 percentage points, 95% CI: −12 to +32). The typical Child looks four to six years old.

**This was not a lack of skill.** Look at Ambrogio Lorenzetti's panel dated **1319** (Figure 6, third from left): Mary is still a stiff, frontal icon, yet the Child in her lap is wriggling, kicking, and tipping his head all the way back to look up at her. Across all 11 photographs of that painting in our dataset, `Qwen3-VL-32B` puts him at about one year old. And Lorenzetti was not a freak outlier:
- Six of Lorenzetti's own eight Children from the 1300s look like real babies.
- Out of 144 painters in our 14th-century sample, **52 painted at least one convincing baby**.
- Half of all 14th-century Children were already painted naked—yet among those naked Children, only **35%** look like babies, while **50%** still look like boys and **15%** look like adults.
- Siena moved faster than Florence: between 1300 and 1350, **42%** of Sienese Children look like babies versus **18%** in Florence (though the samples are modest—41 and 33 works—with overlapping confidence intervals).

**The Black Death (1348) left no mark at all.** Before the plague (1310–1348), 28% of Children look like babies; after it (1349–1385), 29% do. Nakedness is likewise unchanged (48% vs. 50%). This also undercuts Millard Meiss's famous thesis that post-plague Tuscan art turned sterner and more hierarchical: the share of stern-looking Children actually *fell* after 1348, from 78% to 65%.

So if painters *could* paint a real baby in 1319, why did most of them stick with a five-year-old boy for another hundred years? My best guess is that the boy did two jobs at once. He was round-cheeked enough to feel like a beloved human child, yet old enough to carry authority—to look as though he knew something you didn't. Medieval writers even had a term for a holy child with an adult mind: *puer senex*, the "old boy." (This is an interpretation rather than a direct measurement; I have not found an art historian who specifically names this 14th-century "long boyhood," though it may well exist in print books not indexed online.)

---

## Step 2 (around 1426): why he finally got a baby's body

In the 1420s, the boy finally gives way to the infant. Between 1410 and 1440, the baby share doubles from ~34% to ~63%. Crucially, this time the **geometry** changes: our `InsightFace` 11-ratio ruler shifts to infant facial proportions around **1410** (95% CI: 1398–1421), and `YOLO11x-pose` shows the body shortening from **5.7 heads tall** in the 1200s to **5.0** in the 1300s and **4.6** after 1450.

Three developments converge right in this window:

1. **Three-dimensional sculpture and antique models (strongest fit).** A sculptor carving a baby in the round has to understand infant anatomy from every angle. Around 1400, sculptors in Bohemia were carving ["naked, thrashing infants"](https://www.metmuseum.org/met-publications/prague-the-crown-of-bohemia-1347-1437) (Gerhard Schmidt), and around 1409 Francesco di Valdambrino carved a naked Christ Child in Siena. When Masaccio painted his solid, finger-sucking baby in Pisa in 1426 (Figure 6, right), Donatello was working alongside him in the same city, and art historians have linked the pose to [an Etruscan bronze](https://www.nationalgallery.org.uk/paintings/catalogues/gordon-2003/the-virgin-and-child). This directly predicts a shift in proportions—which is exactly what we measure. (Because we have only ~20 Northern European paintings from before 1425 and did not measure sculptures, we cannot yet prove whether North or South led.)
2. **A new birth story.** In 1372, Saint Bridget of Sweden recorded a mystical vision of the Nativity in which the newborn Christ lay completely naked and shivering on the bare ground. Italian painters adopted the motif [within about three years](https://doi.org/10.5209/dmae.76262), and Puma shows it became mainstream among leading Florentine painters around 1409–1415. Suddenly, physical helplessness was the theological point of the picture—though this explains Nativity scenes more directly than the Child seated on Mary's lap.
3. **Pictures moving into the home.** Around 1403, the Florentine friar Giovanni Dominici [advised mothers](https://www.italianrenaissanceresources.com/units/unit-2/sub-page-03/advice-for-the-use-of-religious-images-in-childrearing/) to hang paintings of holy children in the house so their own children could see someone like themselves. By 1417, Giovanni di Bicci de' Medici's household inventory listed six Madonna paintings. If domestic panels led the shift, smaller paintings should turn into babies earlier than large church altarpieces. Splitting our sample at 80 cm (largest side) gives a suggestive hint: between 1350 and 1425, **53%** of small panels show a real baby compared to **30%** of large ones—a 23-point gap (95% CI: +3 to +41 across 38 small and 47 large works; expanding the window back to 1300 widens the interval to include zero, so this is a clue rather than proof).

Finally, our dates quantitatively confirm an observation Leo Steinberg made in 1983: devotion undressed the Child first, ["for all their innocence of anatomy"](https://archive.org/details/LeoSteinbergSexualityOfChrist), and accurate infant anatomy arrived later. Half of all painted Children were naked for a full century before most of them actually looked like babies.

---

## Leonardo complained too late

Somewhere between 1490 and 1519, Leonardo da Vinci wrote a famous complaint (later collected in his [*Treatise on Painting*](https://www.gutenberg.org/ebooks/46915)): painters, he grumbled, give a one-year-old the proportions of a thirty-year-old man—making him **eight heads tall**, when nature makes him **five**.

Because we ran `YOLO11x-pose` on the entire corpus, we can check whether Leonardo's contemporaries were actually guilty of this (Figure 7).

![Median height of the painted Child in lengths of his own head from 1250 to 1900, compared with Leonardo da Vinci's 8-head and 5-head benchmarks](figures/fig7_heads_tall.svg)
*Figure 7: **By Leonardo's lifetime, painted babies were already shorter than his own five-head rule.** Blue dots show the 25-year median height in heads; vertical bars show the interquartile range. During 1490–1520 (shaded), the typical painted Child is **4.6 heads tall**, and only 1.4% reach even 6 heads.*

In the 497 measurable paintings from 1490 to 1520, the median Child is **4.6 heads tall**—slightly *chubbier* than Leonardo's own five-head benchmark. Only **1.4%** reach six heads, and just **0.2%** reach 7.5. Even back in the 1200s, the median was 5.7 heads (with 25% at six heads or more). Either Leonardo was exaggerating to make a teaching point, or he was looking at a very different set of pictures.

---

## Testing the popular explanations

Putting every common explanation side by side against what the data actually shows:

| Explanation | What it predicts | What we measured | Verdict |
|---|---|---|---|
| **The "homunculus" myth** (painters thought Jesus was born a tiny adult) | Face changes when theology changes | The adult face ends around 1255, yet both [Augustine](https://www.newadvent.org/fathers/15012.htm) and [Aquinas](https://www.newadvent.org/summa/4033.htm) already described a normal infant body that grew; the famous "little man in a sperm" drawing dates from 1694 | **No** |
| **Lack of artistic skill** (medieval painters couldn't draw babies) | No convincing babies before the shift | ~30% of 1300s Children look like real babies; 52 of 144 painters painted at least one | **No** |
| **Copying Byzantine icons** | Eastern icon traditions keep the old face | Icons and Eastern paintings after 1500 still have a median apparent age of **~7 yr**, vs. **~1 yr** in the West ($n = 58$) | **Explains the starting point** |
| **Devotion to a human Christ** | Early shift where role changes before body | Cheeks, adult face, and blessing shift around 1254–1270; anatomy follows 150+ years later | **Best fit for Step 1** |
| **The Black Death (1348)** | Sharp break near 1350 | No break in baby share (28% vs. 29%) or nudity (48% vs. 50%); sternness drops (78% → 65%) | **No** |
| **Sculpture & study of real bodies** | Facial and body proportions shift around 1400–1430 | Infant face ratios shift at 1410; body shortens to 4.6 heads; baby share jumps at 1426 (sculptures not yet measured) | **Best fit for Step 2** |
| **Pictures for the home** | Small domestic panels change before large altarpieces | In 1350–1425, 53% of small works show a baby vs. 30% of large ones (+23 pts, 95% CI: 3–41) | **Supports Step 2** |
| **General Renaissance realism** | Mother, Child, and background shift together | Mary never changes age; real rooms/landscapes arrive ~28 years *after* the baby | **Not enough alone** |
| **Childhood "discovered" in the 1600s** ([Ariès 1960](https://archive.org/details/CenturiesOfChildhood-PhilippeAries)) | Shift after 1600 | Completely flat from 1450 to 1700 (0 ± 4 pts/century) | **No** |

---

## Robustness, caveats, and what comes next

### Why the two dates hold up inside this dataset
- **Agreement across model families:** On 599 blind-rated faces, `Qwen3-VL-32B-Instruct` and two independent `Claude` raters agree **93%** of the time on whether a face is under 13 or 13+ (overall age correlation $r = 0.87$; on Child faces alone, $r = 0.76$). On real `UTKFace` photographs, the model recovers the true age group cleanly.
- **Stable under 12+ sensitivity checks:** Removing round years (e.g., 1300, 1400), removing dates ending in 0 or 5, excluding Duccio, Giotto, and Cimabue, restricting to large faces ($\ge 60$ px), or restricting to sharp, undamaged faces keeps Step 1 at **1254–1257** and Step 2 between the **1390s and 1441** (specifically **1256** and **1423–1441** on sharp faces only, and **1256** and **1424** when taking the median across multiple photos of each painting).
- **Permutation test:** Shuffling the painting dates collapses the signal. With real dates, Step 1 explains 13% of variance (vs. $\le 5\%$ shuffled) and Step 2 explains 7.6% (vs. 0.7% shuffled); the real rise in baby share is 45 percentage points versus at most 19 points in 95% of shuffles.
- **Manual face audit:** We inspected all 79 paintings from 1200 to 1459 rated as grown-up by eye; in 77 of 79, the cropped face was genuinely the Child (the 2 errors were removed). After 1460, most of the remaining 3%–5% "grown-up" readings are blurred photographs, turned heads, or wrong detections.

### Honest limitations
1. **Small early sample:** Only **15** dated works predate 1250, and **42** fall in 1250–1299. Step 1 rests on a small handful of mostly Italian panels. (Also, if a single curve is forced across all 700 years rather than stopping at 1400, the Step 1 midpoint shifts back to 1241 [1217–1262].)
2. **Geographic skew:** Roughly two-thirds of the paintings with known provenance are Italian, and only ~20 Northern European works predate 1425, so this is primarily an Italian story.
3. **Curator dating circularity:** Many dates are art-historical estimates rather than inscriptions, and curators sometimes use the naturalism of the Child to help date a panel—which could bake some of the trend into the x-axis.
4. **Exploratory split:** Our original pre-measurement plan defined "looks like a baby" as under 7 years old. That single curve turns at **1297** (95% CI: 1281–1321)—right in the middle of the long boyhood, because it averages the two transitions together. We split the curve into "grown up (13+)" and "baby (0–2)" *after* seeing the data. On held-out painters, a two-step model predicts only slightly better than a one-step curve (loss 0.883 vs. 0.886).
5. **AI raters only (so far) and correlation vs. causation:** No human panel has blind-rated the faces yet, and historical timing can rule out explanations (like the Black Death or the *Meditations*) but cannot prove a cause. Several key print monographs (Shorr 1954, Forsyth 1976, Kecks 1988, Puma 2019) were also not available online.

### What I want to test next
1. Have 5–10 human raters blind-score ~200 grayscale faces with no dates—this is the single most important missing check.
2. Measure dated sculptures from 1380 to 1430 directly to test whether 3D carving actually led painting into Step 2.
3. Expand the pre-1425 Northern European and Bohemian painting sample.

---

## Sources

- **Leo Steinberg**, [*The Sexuality of Christ in Renaissance Art and in Modern Oblivion*](https://archive.org/details/LeoSteinbergSexualityOfChrist) (1983) — bare legs from c. 1260, nudity by 1350, accurate anatomy later.
- **Giulia Puma**, [*La Nativité italienne*](https://theses.hal.science/tel-02903197v1) (PhD thesis, 2012) — ~300 Italian Nativity scenes, 1250–1450.
- **Rebecca Corrie**, [on Coppo di Marcovaldo](https://doi.org/10.2307/767226) (*Gesta*, 1996, via summary) — Byzantine origin of bare legs.
- **Alexa Sand**, [*Materia Meditandi*](https://differentvisions.org/issue-four/2019/06/materia-meditandi-haptic-perception-and-some-parisian-ivories-of-the-virgin-and-child-ca-1300/) (2014) — Parisian ivories with a toddler-like Child c. 1270.
- **Angela Maria La Delfa**, [on Bridget of Sweden](https://doi.org/10.5209/dmae.76262) (2021) — rapid adoption of Bridget's 1372 Nativity vision in Italy.
- **Dillian Gordon**, [National Gallery catalogue entry on Masaccio](https://www.nationalgallery.org.uk/paintings/catalogues/gordon-2003/the-virgin-and-child) (2003) — Donatello and the Etruscan bronze.
- **Gerhard Schmidt**, "The Beautiful Style," in [*Prague: The Crown of Bohemia, 1347–1437*](https://www.metmuseum.org/met-publications/prague-the-crown-of-bohemia-1347-1437) (2005) — Bohemian sculpture around 1400.
- **Thomas Aquinas**, [*Summa Theologiae* III, q. 33](https://www.newadvent.org/summa/4033.htm) and **Augustine**, [*On Merit and the Forgiveness of Sins*, Book 2](https://www.newadvent.org/fathers/15012.htm) — Christ had a normal infant body that grew.
- **National Gallery, London**, [Master of the Borgo Crucifix](https://www.nationalgallery.org.uk/paintings/master-of-the-borgo-crucifix-master-of-the-franciscan-crucifixes-the-virgin-and-child) — the Child as a "Roman emperor."
- **Peter Tóth & Dávid Falvay**, [on the *Meditations on the Life of Christ*](https://real.mtak.hu/78894/1/brepols_final.pdf) (2014) — dating the text to c. 1300.
- **Giovanni Dominici**, [*Advice for the Use of Religious Images in Childrearing*](https://www.italianrenaissanceresources.com/units/unit-2/sub-page-03/advice-for-the-use-of-religious-images-in-childrearing/) (c. 1403) — domestic paintings of holy children.
- **Leonardo da Vinci**, [*A Treatise on Painting*](https://www.gutenberg.org/ebooks/46915) — five heads vs. eight heads for a one-year-old.
- **Philippe Ariès**, [*Centuries of Childhood*](https://archive.org/details/CenturiesOfChildhood-PhilippeAries) (1960) — the late-discovery-of-childhood thesis.
- **Wikimedia Commons & Wikidata** — all public-domain painting images and metadata.
