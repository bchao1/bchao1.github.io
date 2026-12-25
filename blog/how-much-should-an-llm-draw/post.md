---
title: "How Much Should an LLM Draw?"
subtitle: "Visual code and diffusion as two ends of a continuous rate–distortion channel"
status: "v1.0-final"
date: "2026-12-23"
author: "Brian Chao"
---

# How Much Should an LLM Draw?

![Three pelicans riding bicycles along one pier: SVG code, code-guided diffusion, and pure diffusion](figures/renders/F_teaser_pelican.svg)
*Figure 1: **Three ways to draw a pelican riding a bicycle.** All three use the same scene prompt. Left: `Pictor-27B` writes `3,426` tokens of SVG code, which renders as flat clip art. Middle: `Qwen-Image-2.1` uses that render as a reference and turns it into a photo with the same pose, wheels, and position. Right: the same diffusion model, given the text prompt only, makes a real-looking pelican, but with its own pose and bicycle. All three are real model outputs.*

Over the past year, asking an LLM to draw a pelican riding a bicycle in SVG has turned into one of the most entertaining benchmarks in AI. Every time a new frontier model drops, someone prompts it for an SVG pelican, we laugh at how janky it is, and move on. It is easy to treat this as a quirky side effect of training language models on lots of code and web markup. Why on earth would you ask an autoregressive text model to painstakingly emit `<path d="M 142 88 C ..."/>` coordinates when a diffusion model can render a photorealistic pelican in four seconds flat?

To clarify, coding agents can render photorealistic pelicans too. Give Claude Opus 5.6 tools like Blender, ask for a pelican riding a bicycle, and it [makes an entire short film](https://x.com/alexalbert__/status/2135100921264971953), with feathers, rain, reflections on wet asphalt, and a sunset over the ocean. The difference is how they get there. The agent builds the scene piece by piece in code and then renders it, while the diffusion model goes straight to pixels in a few seconds. So the question isn't what code can draw, but how much it costs to draw it in code.

Now flip the example around and the joke runs in the opposite direction. Ask a state-of-the-art diffusion model to reproduce a scientific scatter plot with twelve axis labels, a legend, and three specific data series, or a UI dashboard where every button aligns on an 8-pixel grid and spells out exact numbers. The diffusion model now looks clumsy, while a few hundred tokens of SVG or HTML nail it to the pixel.

Most discussions treat diffusion versus LLMs as a binary choice, or worse, a race: *code vs. diffusion*, *symbolic vs. neural*, *which paradigm will prevail?* Lately, I've been thinking that this framing misses the bigger, more interesting picture. LLMs and diffusion models are not competing answers to the same problem. They are complementary compression mechanisms for fundamentally different kinds of visual signals. That is, low-entropy, rule-governed structure on one side, and high-entropy, stochastic physical phenomena on the other. The two can be connected by a clean bridge in rate–distortion theory.

The question isn't whether an LLM *should* draw. They absolutely should. The interesting question that almost nobody has tried to answer quantitatively is **how much** it should draw: how much of an image should be specified symbolically in code, and how much should be handed off to a diffusion model to fill in?

In this post, I'll motivate the code-versus-diffusion split as a continuous rate–distortion allocation problem, and explain why the underlying axis is *signal entropy* (how hard something is to compress into a short description) rather than spatial frequency. That axis shapes both how we measure *procedurality* (how rule-governed an image is) and how we condition a diffusion model.

I'll then walk through a preliminary empirical study on a visual coding model, `Pictor-27B` ([Wang et al., 2026](https://arxiv.org/abs/2612.02434)), and a standard diffusion model, `Qwen-Image-2.1` ([Yin et al., 2026](https://arxiv.org/abs/2612.18943)). It shows why naive noise-based conditioning breaks, where the predicted budget split holds, and what that tells us about the next generation of visual generative models.

---

## Two kinds of visual information

![Visual code versus diffusion flipping across Procedural, Mixed, and Photoreal prompts](figures/renders/F_two_kinds_models.svg)
*Figure 2: **The same two paradigms flip depending on what you ask them to draw.** Real outputs from a visual-coding model (`Pictor-27B`) and a diffusion model (`Qwen-Image-2.1`) given identical prompts. Under each image, a green check marks what it gets right and a red cross marks what it gets wrong. <span style="color:#2F5D9B">**Left (Procedural):**</span> code nails the exact revenue bars, `Q1–Q4` labels, and legend while diffusion garbles the axis (`1, 02, 23, 04`). <span style="color:#2E8B6A">**Middle (Mixed):**</span> each gets half right—code draws strictly proportional bars (`22.8%` longest) beside a cartoon coffee cup, while diffusion renders a studio espresso pour but makes `18.2%` the longest bar. <span style="color:#C8553D">**Right (Photoreal):**</span> 2D code collapses into flat pale squiggles while diffusion renders luminous optical caustics on sand.*

If you look at the images humans care about, such as photographs, charts, posters, web interfaces, product shots, architectural scenes, they are rarely made of just one kind of visual signal. As Figure 2 illustrates directly on modern visual-coding and diffusion models, any visual signal mixes two regimes:

1. **Rule-governed, low-entropy structure.** Layout, typography, exact counts, alignment, symmetry, vector geometry, and diagrammatic relationships. In pixel space, a crisp 12-point font or a grid of boxes looks intricate, full of razor-sharp edges. In *program space*, it is tiny. A single `<text>` tag or a `for`-loop compresses tens of thousands of pixels losslessly into a handful of bytes.
2. **Stochastic, continuous physical phenomena.** Global illumination, caustics on water, subsurface scattering in skin, individual strands of hair, foliage rustling in wind, film grain, micro-texture. You *could* try to write a procedural program to approximate a sunlit wave, which is essentially what offline raytracers and shader libraries do. However, expressing a specific photograph's lighting and texture as human-readable code is absurdly high-entropy. Fortunately, a pretrained diffusion or flow-matching model has already amortized these physics of natural images directly into its weights.

Notice the inversion across Figure 2. When you force an LLM to draw optical caustics in code, a few thousand tokens of 2D code buy you flat clip art, and getting to realism takes a full 3D scene, a renderer, and many more tokens. When you force a diffusion model to obey exact bar proportions, counts, or clean typography from pure noise, you are more likely to only get plausible-looking bars and digits that do not obey discrete rules.

![Mondrian, a Hokusai drawing lesson, and Monet along the code-to-diffusion axis](figures/diagrams/F_art_triptych.svg)
*Figure 3: **Three artists, three places on the axis.** Mondrian's composition (left) is redrawn here from 251 bytes of gzipped SVG, so it is pure code. Monet's harbor (right) is all light and haze, which a short program cannot describe but a diffusion model has seen countless times. Hokusai's lesson (middle) is both: in *Quick Lessons in Simplified Drawing* (1812), the horse and rider are first built from compass circles and ruled triangles, then inked with fur, folds, pine needles, and brush texture. Hokusai plates: [*Hokusai's Method*](https://www.thamesandhudsonusa.com/books/hokusais-method-hardcover) (Thames & Hudson, 2025), pp. 32–33. Monet: public domain, Wikimedia Commons.*

Artists figured out this duality long before machine learning existed (Figure 3). **Piet Mondrian**'s grid paintings are pure rules: a few black lines and flat blocks of red, blue, and yellow that fit into 251 bytes of gzipped SVG with nothing lost. **Claude Monet** sits at the opposite end: *Impression, Sunrise* has almost no edges; it is light, haze, and moving water, and no short program describes it. And right in the middle sits **Katsushika Hokusai** (葛飾北齋), whose *Quick Lessons in Simplified Drawing* decomposed complex figures, cranes, and landscapes into circles, triangles, and squares *first*, before layering organic ink, brush texture, and atmosphere over that geometric skeleton. There is a tremendous amount to learn from thousands of years of visual art, and it feels short-sighted to throw all of that procedural wisdom away and treat visual generation purely as a brute-force scaling problem where we throw more data and compute at a diffusion model.

The same structural split has deep roots in signal processing and modern generative modeling. Decades before diffusion, document codecs like [DjVu](https://doi.org/10.1117/1.482609) achieved significant compression gains by separating sharp foreground text and line art from continuous-tone wavelet backgrounds. More recently, researchers have started wiring LLMs and diffusion together directly. From [LLM-grounded Diffusion](https://arxiv.org/abs/2305.13655), where an LLM plans bounding-box layouts before handing off to a frozen diffusion model, to [Code as Pixels](https://arxiv.org/abs/2612.17346), where a coding agent inspects an intermediate diffusion estimate and executes pixel-space Python edits mid-trajectory, to [Editing Images by Thinking on a Scratchpad](https://genintel.github.io/scratchpad/), where a coding model drafts clean 3D Blender geometric primitives to guide a diffusion model.

Most real-world images, such as a street scene with signage, a product photograph with packaging typography, an architectural facade, a poster layering text over a photo, sit in Hokusai's middle. They have *both* procedural structure and also stochastic physics. So rather than choosing one extreme, it makes much more sense to treat visual generation as a **continuous allocation problem**:

> Given a specification and a finite budget of bits or compute, how much structured condition should we pass from visual code to the diffusion model, and how much stochastic residual should the diffusion model add?

---

## A rate–distortion lens

To formalize that question, we can borrow from **rate–distortion theory**, which studies one trade-off. The *rate* is how many bits you spend to describe a signal, and the *distortion* is how far the result lands from the original. Spend more bits and the distortion drops. The interesting part is where to spend them.

Let $x$ be the target image. We describe it in two parts:
- **Visual code $c$:** the program that the LLM writes.
- **Residual $r$:** everything the code leaves out, such as lighting and texture, which diffusion supplies.

A **generator** $G$ turns the two parts into an image, $\hat{x} = G(c, r)$. In our case, $G$ renders the code and then runs diffusion guided by that render. The **distortion** $D(x, \hat{x})$ measures how far the generated image $\hat{x}$ is from the target $x$, on a scale from $0$ (perfect match) to $1$. Figure 4 plots the flip side, the **fidelity** $1 - D$, where higher is better.

There are two coupled ways to measure the budget spent on $c$ and $r$:

1. **The unit-free view (Bits).** Forget hardware and pricing for a moment. Both modalities are just ways of specifying bits of $x$. The code rate $R_{\text{code}}(c)$ is the number of bits in the program: its negative log-likelihood $-\log_2 P_{\text{LLM}}(c)$, which is how surprising the program is to the LLM, or simply the lossless `gzip` size of the SVG. The diffusion rate $R_{\text{diff}}(r \mid c)$ is the number of bits that diffusion still has to add once the code is known, summed over its denoising steps (the same rate that diffusion-based codecs like [DiffC](https://arxiv.org/abs/2206.08889), [Text + Sketch](https://arxiv.org/abs/2307.01944), and [PerCo](https://arxiv.org/abs/2310.10325) build on). The goal is then the shortest description that still gets the image right, an idea known as **minimum description length**:
   $$\min_{c,\, r}\; D\big(x, G(c, r)\big) + \lambda \Big(R_{\text{code}}(c) + R_{\text{diff}}(r \mid c)\Big)$$
   Here $\lambda$ is the price of a bit. A large $\lambda$ favors short descriptions, and a small $\lambda$ favors accurate images. No hardware appears anywhere: a bit is a bit.
2. **The resource-constrained view (Compute).** In practice, we also care about compute. Let $C_{\text{code}}(c)$ be the compute that the LLM spends to write the code, and $C_{\text{diff}}(r)$ the compute that diffusion spends to add the residual, both measured in FLOPs or runtime. Under a fixed total budget $B$, with $C_{\text{code}}(c) + C_{\text{diff}}(r) \le B$, we define the **code share** $\alpha$, the part of the compute that goes to code:
   $$\alpha \triangleq \frac{C_{\text{code}}(c)}{C_{\text{code}}(c) + C_{\text{diff}}(r)} \in [0, 1]$$
   At $\alpha = 0$ all budget goes to diffusion; at $\alpha = 1$ all budget goes to visual code. The best code share, written $\alpha^*$, is the one with the lowest distortion for a given budget.

![A toy rate-distortion model and the best code share](figures/figures/F0_rd_theory.svg)
*Figure 4: **A toy rate–distortion model predicts where each kind of image wants its budget.** (a) At a fixed budget, the procedural curve peaks near $\alpha = 0.74$ and the photoreal curve near $\alpha = 0.07$. The mixed curve peaks inside the range, at $\alpha = 0.40$, where one more unit of budget helps equally whether it goes to code or to diffusion. (b) The best code share $\alpha^*$ across procedurality $\Pi(x)$ (how rule-governed the image is, from $0$ to $1$) and total budget $B$ splits into a pure-diffusion region (caustics, hair, water), a hybrid band (Hokusai), and a pure-code region (Mondrian: charts, UI, typography).*

Whenever a signal mixes both regimes, the best split lies inside the range, $0 < \alpha^* < 1$ (Figure 4). It sits where one more unit of budget lowers distortion by the same amount, whether it goes to code or to diffusion:

$$-\frac{\partial D}{\partial C_{\text{code}}} = -\frac{\partial D}{\partial C_{\text{diff}}}$$

The left side is how much the distortion $D$ drops for one more unit of compute on code. The right side is the same for diffusion. If one side were larger, you would move budget there.

On a Mondrian-like procedural image, a tiny amount of code reduces distortion immediately while diffusion struggles with sharp rules, pulling $\alpha^*$ toward $1$. On a Monet-like photograph, code barely affects fidelity while diffusion excels, pulling $\alpha^*$ toward $0$. On a Hokusai-like mixed image, the first chunk of code captures the cheap, low-entropy structure before hitting diminishing returns, and the rest of the budget goes to diffusion to supply lighting and texture.

---

## Spatial frequency is the wrong axis

![Spatial frequency versus signal entropy with real visual-code and diffusion examples](figures/diagrams/F_frequency_axis.svg)
*Figure 5: **Spatial frequency is the wrong axis.** Real crops from `Qwen-Image-2.1` (top) and `Pictor-27B` (bottom). Adding Gaussian noise cuts vertically, by spatial frequency (dashed line), grouping sharp chart text and axis ticks together with optical caustics. The boundary we actually want is horizontal (green): low-entropy, rule-governed structure belongs to code, while high-entropy stochastic physics belongs to diffusion.*

Let's take a look back at the horizontal axis of Figure 4b: **procedurality $\Pi(x)$**. What actually *is* that axis, and how does it tell us to design a real system?

If you spent a lot of time thinking about diffusion models like me, there is a very tempting shortcut here. **Diffusion is spectral autoregression** ([Dieleman, 2024](https://sander.ai/2024/09/02/spectral-autoregression.html)): isotropic Gaussian noise destroys high spatial frequencies first and low spatial frequencies last, so reverse sampling paints coarse layout first and fine detail last. Put that together with visual code and you might guess:

> *"Easy! Code draws the low spatial frequencies (coarse layout and big shapes), and diffusion paints the high spatial frequencies (fine detail)."*

However, if you test that intuition with Figure 5, it immediately falls apart. **Text** is made of razor-sharp, high-spatial-frequency strokes. Thin chart gridlines and axis ticks live at the exact same high spatial frequencies as **caustics, strands of hair, and foliage**. Diffusion renders all of them last, but code is only good at the text, gridlines, and ticks.

The real separating axis isn't spatial frequency, it is **signal entropy**. That is, how compressible a region is under a symbolic grammar versus a continuous natural-image prior. And that distinction isn't just philosophical; it directly shaped **two concrete design choices** in our experiments:

### 1. Measuring procedurality $\Pi(x)$ from signal entropy

![Five deterministic procedurality cues computed on Procedural, Mixed, and Photoreal images](figures/figures/F_procedurality_5cues.svg)
*Figure 6: **How we measure procedurality $\Pi(x)$.** All five deterministic cues computed directly on three real images (top: procedural graphic, $\Pi = 0.79$; middle: mixed poster, $\Pi = 0.65$; bottom: photoreal mountain lake, $\Pi = 0.44$). The first column shows each input image. **(a)** Fast pure-vector `vtracer` reconstruction score. **(b)** Flat-region pixel mask ($|\nabla I| < 0.03$, blue)—notice how on the mixed poster it cleanly splits the flat graphic sidebar from the textured photograph. **(c)** 16-color CIELAB k-means quantization, with the 16 colors above each image (largest share first), nearly lossless on the graphic ($\text{MSE } 0.2 \times 10^{-4}$) but visibly banded on water and sky ($7.1 \times 10^{-4}$). **(d)** Gradient orientation histogram ($-180^\circ$ to $180^\circ$): sharp axis-aligned spikes on rule-governed graphics versus a flat broadband distribution on natural texture. **(e)** Deterministic RapidOCR text boxes, drawn over a faded copy of the image.*

Because spatial frequency alone confuses typography with foliage, we do *not* measure procedurality with the Fourier transform or other spectral filters. Instead, as illustrated in Figure 6, we compute a deterministic **procedurality score $\Pi(x) \in [0, 1]$** directly from an image by combining five entropy and compressibility cues:
- **Empirical vector compressibility** (how well a fast pure-vector pass fits $x$);
- **Flat-region fraction** (share of pixels in low-gradient constant-color regions);
- **16-color palette quantization MSE** (near zero for flat graphics and type, large for continuous lighting and skin);
- **High-frequency texture entropy** (orientation entropy of local gradients—spiky at $0^\circ/90^\circ$ for charts and type, broadband for water and foliage);
- **OCR text area fraction** (detected by deterministic RapidOCR).

Notice how those five cues directly realize the four quadrants in Figure 5: text has high spatial frequency with *low* palette error, *low* orientation entropy, and *high* OCR density; water and foliage have high spatial frequency with *high* texture entropy and *high* palette error. Together, they provide a concrete, entropy-grounded measure of where any visual signal sits along the procedural-to-photoreal axis.

### 2. Why the textbook approach (SDEdit) breaks

The cleanest textbook way to turn code-to-diffusion into a continuous channel is [SDEdit](https://arxiv.org/abs/2108.01073) / partial rectified-flow interpolation: render the LLM's code $c$ to an image $x_c$, encode that image to a latent $z_c$ (the compressed grid of features that the diffusion model works in), and interpolate toward Gaussian noise $\epsilon$ at timestep $t \in [0, 1]$,

$$z_t = (1 - t)\, z_c + t\, \epsilon, \qquad \epsilon \sim \mathcal{N}(0, I)$$

and denoise from $t \to 0$. On paper, $t$ is a gorgeous information dial: its signal-to-noise ratio $\text{SNR}(t) = (1-t)^2 / t^2$ smoothly sets how much of the code survives, from all of it ($t = 0$, zero diffusion steps) down to none ($t = 1$, pure text-to-image diffusion), while the diffusion rate $R_{\text{diff}}$, the bits that diffusion has to add, rises steadily.

<!-- [INTERACTIVE: figures/interactive/sdedit_dial.html] -->

Drag **$t$** across the real `Pictor-27B` and `Qwen-Image-2.1` outputs, and compare them against **reference-image conditioning** (explained below) on the right. In practice, Figure 5 predicts exactly why SDEdit breaks on real mixed prompts:
1. **Gaussian noise cuts along frequency, not entropy.** At $t = 0.50\text{–}0.75$, Gaussian noise smears razor-sharp digits and captions (`"MEDIUM ROAST FEARS AT 12.8%"`, `"POCUID ΓOKST9"`, cups `1, 2, 4, 5, 5, 6, 7`) right alongside flat shading.
2. **The clip-art look survives the noise.** All the way up to $t = 0.75$, the denoiser still reads the noisy latent as "vector illustration" and faithfully denoises it back into cartoon clip art. Push $t$ to $1.00$ to escape the clip-art look, and the code's exact count and bar proportions vanish.

To make a continuous hybrid actually work with a frozen diffusion model, we instead pass the code's structure through **reference-image conditioning**, where the target latent starts from 100% pure Gaussian noise while the diffusion transformer attends to the rendered code draft as extra image tokens, the same way image-editing models read an input picture.

---

## Testing it on real LLM + diffusion

Figure 4 is a toy rate-distortion model. To test it on real models, we ran 345 text-to-image prompts on a visual-coding model (`Pictor-27B`) and a diffusion model (`Qwen-Image-2.1`). Each prompt describes a new picture of the same kind as one real image. The real images range from photographs to posters, charts, and web pages. We sort the prompts by procedurality and split them into five equal bands. For each prompt, the LLM writes no code, a short sketch, or a full program at one of four levels of thinking effort: off, low, medium, or extra high. Thinking tokens count as code. We pair each choice with up to nine diffusion step counts, from 0 to 40, and we run the whole test three times. In the hybrid model, the rendered code goes into diffusion as a reference image (the reference-image conditioning above). We count cost as GPU time on one B200, with each model served in batches, as in a real deployment. FLOPs undercount code, because an LLM writes one token at a time and the GPU mostly waits on memory. Served this way, `Pictor-27B` writes a short sketch in 0.6 to 1 GPU-seconds and a full program in 0.8 to 3.5, depending on the band and the thinking effort, and 40 diffusion steps take 4. The code share $\alpha$ is the part of this GPU time that goes to code.

We score every image on two things. **Content** asks if the picture is correct: counts, labels, layout, proportions, and colors. A blind judge model answers 8 to 12 yes/no questions per prompt, and OCR checks the text. **Look** asks if the picture is well made and, for photographs, realistic. It combines the judge with two learned image-quality scores. The fidelity score $F = \sqrt{\text{content} \times \text{look}}$ is high only when both are high. We report the two parts separately because $F$ alone hides a trade-off between them, which we noticed after the first results. A program that draws nothing scores 0. We measure procedurality $\Pi(x)$ on the real image behind each prompt, with the five cues of Figure 6. The real image is not a target, because each prompt asks for a new picture.

![Fidelity, content, and look against code share on Pictor-27B and Qwen-Image-2.1](figures/figures/F7_code_share.svg)
*Figure 7: **A little code fixes the content, and too much code ruins the look.** The scores at every code share $\alpha$, at a budget of 3.5 GPU-seconds, for the photoreal, mixed, and procedural bands (69 prompts each, three runs). **(a)** The fidelity score $F$. **(b)** Content. **(c)** Look. At each $\alpha$, the LLM writes the best draft that fits in its share, and diffusion gets the rest. If fewer than 7 diffusion steps are left, the draft is the final image. The large dots mark the $\alpha$ with the highest $F$. Shaded areas show the 95% range of the gain over pure diffusion. We interpolate between the measured step counts and smooth the curves lightly over $\alpha$.*

The two ends of Figure 7a match the prediction in Figure 4a. With no code, photographs score highest and procedural prompts score lowest. With only code, the order flips. The peaks do not match. In the toy model they spread from left to right, and here all three sit near $\alpha = 0.3$.

The *procedural* curve climbs from 0.79 at pure diffusion to 0.86 with about a third of the budget in code, and it improves on 55 of 69 prompts. Content and look both rise. Code alone scores 0.83, which still beats pure diffusion. The *mixed* curve has only a small hump, at $\alpha = 0.29$, and its gain in $F$ is too small to call. Figures 7b and 7c show more. A little code raises content from 0.89 to 0.91 and leaves the look almost unchanged. On *photoreal* prompts, a little code also raises content, from 0.92 to 0.94, but it costs some look, from 0.91 to 0.90. The two effects cancel, and $F$ stays flat.

Past $\alpha \approx 0.65$, the mixed and photoreal curves fall off a cliff. Diffusion has too little time left to turn the draft into a photograph, and the look of the photoreal band drops from 0.91 to 0.50. The dip in content near $\alpha = 0.75$ has the same cause. For many prompts, no program fits well there, and diffusion runs alone with only six to eight steps.

Why does the predicted peak for mixed images not show up in $F$? The toy model assumes that diffusion alone is weak on mixed images, with a fidelity of 0.67. `Qwen-Image-2.1` alone already scores 0.87, which leaves little room to improve. The toy model also assumes that every extra unit of code helps a little. In practice, the LLM must pay for a whole draft before the draft helps at all. Code still makes the content more accurate, but this gain is too small to lift the combined score clearly.

A short sketch is usually enough. At this budget, a sketch plus diffusion scores as high as a full program plus diffusion in all three bands. More thinking helps code alone a little: averaged over all prompts, the score rises from 0.72 with no thinking to 0.74 at extra high effort. After 20 diffusion steps, this gain almost disappears.

![Empirical procedurality-budget phase map](figures/figures/F8_best_share_map.svg)
*Figure 8: **The best code share on real models has the regions of Figure 4b, but pure code wins only at small budgets.** For each budget, we average the scores of prompts with similar procedurality $\Pi(x)$, and then take the code share with the highest average $F$. The map is the mean over 60 random resamples of the 345 prompts, lightly smoothed. Ticks on the bottom edge mark the prompts.*

Figure 8 is the empirical version of Figure 4b. Both procedurality and budget decide the best split. On the left, pure diffusion wins at almost every budget. The faint area at the top left is a near tie between pure diffusion and a sketch. On the right, pure code wins between about 1 and 2 GPU-seconds, where the budget pays for a program but not for enough diffusion steps after it. With more budget, the best split is a short sketch followed by diffusion, with about 20% of the time in code. Code buys the structure once, and the extra budget flows into diffusion. Its lead over pure code there is small, about 0.01 to 0.03 in $F$. The images behind our 345 test prompts also stop at $\Pi \approx 0.75$, so this map does not cover fully rule-based pictures such as a Mondrian grid. Our first, smaller test has 20 such prompts, for example calendars, floor plans, and bar charts, with one run each. At 1.5 GPU-seconds, code alone scores 0.92 on them and diffusion alone scores 0.83. At 3.5 GPU-seconds, code alone and the best hybrid are a tie.
<!--
A map that predicts the trend is not yet a per-prompt router, however. A router that picks the split from the prompt alone does not reliably beat the best fixed split yet.
-->

![Real Pictor-27B and Qwen-Image-2.1 outputs across Procedural, Mixed, and Photoreal prompts](figures/renders/F9_exp016_renders.svg)
*Figure 9: **How each pure method fails, and where a hybrid can win.** Three prompts, one per regime, from our first and smaller test of 100 prompts, which used an earlier version of the score $F$. The columns show pure code, the best hybrid, and 40-step diffusion, with GPU time and fidelity $F$ under each image. The small image before each hybrid is the LLM sketch that the hybrid starts from, with its length in tokens. Border colors show the method: blue for code, green for hybrid, orange for diffusion. The last column zooms into the gold box: the failing image on top and the better image below. **Top (calendar):** diffusion repeats and scrambles the dates, while code places all 31 correctly. **Middle (weather card):** code draws a cartoon cabin, and diffusion breaks the chart. The hybrid keeps the exact chart from the code and adds a real photograph. **Bottom (portrait):** code draws a flat cartoon, and the hybrid carries stiff strands of hair from the sketch into the photo. Pure diffusion is the only clean result.*

Figure 9 shows the same story in pixels. Each pure method fails on the half of the image it represents poorly. Diffusion cannot keep 31 numbers in order, and a short 2D program cannot draw convincing light on skin or snow. In these examples, the hybrid wins only where both halves exist, as in the weather card. On the portrait, the sketch actively hurts: its strands of hair survive 20 diffusion steps.

The conclusions of this preliminary study are:
- **Procedural prompts: code wins when the budget is tight.** Code alone, with low thinking effort, beats 40-step diffusion with about **4× less GPU time**. With more budget, a short sketch plus diffusion scores slightly higher. 
- **Mixed prompts: a little code fixes the content.** At the same budget, a short draft makes the content more accurate and keeps the look. The gain in the combined score is still too small to call. Code alone is clearly worse. 
- **Photoreal prompts: diffusion gives the best look.** A short draft improves the content slightly but costs some realism, so the combined score is a tie. Code alone fails.

---

## What is next?

In summary, the rate–distortion view partly holds up on real models (Figures 7 and 8). Code buys correctness, and diffusion buys realism. The two ends of the prediction hold: photographs want diffusion, and rule-based images want code. The clear peak in the middle for mixed prompts does not show up in the combined score, because the diffusion model is already strong there. For procedural prompts, once code fits in the budget, the best split slides toward diffusion as the budget grows. A better interface between code and diffusion could bring the middle peak back, but we have not tested that.

**The limits of a poor interface.** These experiments also reveal a ceiling. Each time we condition a natural scene on rendered code, the code leaks into the pixels, such as the stiff strands of hair in the portrait of Figure 9. The root cause is in the *interface* between the LLM and diffusion, not in the budget. 2D vector markup is a crude language for 3D scenes. A frozen diffusion model also never learned to read symbolic geometry as structure instead of as a flat drawing. 

These results point to potential directions for future visual generation systems:

1. **A better visual language, and an interface that is trained for it.** SVG, HTML, and JavaScript are already the right language for charts, calendars, interfaces, and flat layouts. For 3D scenes such as products, rooms, and buildings, an LLM must fake perspective and occlusion with overlapping 2D shapes. The geometry then comes out wrong. In Blender Python (`bpy`), the LLM can place 3D primitives instead (`cylinder`, `rotate(40°)`), and the engine solves perspective and occlusion exactly. [Editing Images by Thinking on a Scratchpad](https://genintel.github.io/scratchpad/) shows the second half. A small LoRA, trained on pairs of 3D primitive scaffolds and real photographs, teaches the diffusion model to follow the geometry without copying its flat look.
2. **Automatic allocation from the prompt.** Figure 8 shows that the best code share depends on both procedurality $\Pi(x)$ and budget $B$. A planner that reads $\Pi$ from the prompt can send charts straight to code and photographs straight to diffusion. It can also send mixed prompts through a short sketch plus a few diffusion steps. 
3. **Test-time compute in the right axis.** Inference-time scaling for images mostly means more denoising steps, or a search over noise seeds with a verifier ([Ma et al., 2025](https://arxiv.org/abs/2501.09732)). Our results point to a second axis. If rules, layout, or text dominate a scene, more diffusion steps spend compute in the wrong axis. A small part of the same budget spent in code gives a much larger return per GPU-second.

What excites me most is the interface between the two. It is tempting to blur it away and train one unified model that does everything. I am not convinced this is the best path. I think we should do the opposite: keep the boundary sharp, and design both sides of it together. The boundary is useful. Code is something you can read, edit, and check, and you lose that once everything is mixed inside one set of weights. The interface also matters more than it looks. With the same two frozen models, passing the code through SDEdit broke our mixed scenes, while passing it as reference image tokens kept both the layout and the realism.

Today, that interface is a flat image, handed over *once* from the LLM to the diffusion model. A better one would carry more and go both ways. The LLM would say which parts are exact and which parts are free. The diffusion model would be trained to respect that. The LLM would then look at the result and fix its code. Neither model has to become the other. They only have to be built with each other in mind.

So, how much should an LLM draw? Everything that has a rule and can be made procedural easily. Leave the rest of it for diffusion to fill it in.

---

### Citation

If you find this post useful, please cite it as:

```bibtex
@misc{chao2026howmuch,
  title  = {How Much Should an {LLM} Draw?},
  author = {Chao, Brian},
  year   = {2026},
  month  = {December},
  note   = {Blog post}
}
```

### Notes & References

#### Models Used in This Post
- Nicole Wang, Zhanhao Liang, Xingjian Leng, and Liang Zheng, [*Code-based Image Generation: Benchmarking, Baselines, and Improved Rewards*](https://arxiv.org/abs/2612.02434) (2026) — introduces `Pictor-27B`, the open visual coding model we use: it writes a program from a prompt, and a renderer turns the program into an image.
- Shengming Yin, Zhening Liu, Ningyuan Tang, et al., [*Qwen-Image-2.1: A General, Fast, and Strong Open Image Generation Foundation Model*](https://arxiv.org/abs/2612.18943) (2026) — the open diffusion model we use, both on its own and guided by rendered code.

#### Visual Code, Primitives & Diffusion Hybrids
- Hongyang Du, Yunfei Xie, Cheng Wan, Xiaoyan Cong, Shihang Gui, Shitian Zhao, Vitor Guizilini, Chen Wei, Junjie Ye, and Yue Wang, [*Code as Pixels: Language Model Programs for Better Image Diffusion*](https://arxiv.org/abs/2612.17346) (2026) — flips the hybrid order to diffusion-first, intercepting mid-trajectory estimates for pixel-space Python edits and masked re-entry.
- Rishabh Agrawal and Adam Kortylewski, [*Editing Images by Thinking on a Scratchpad*](https://genintel.github.io/scratchpad/) (2026) — pairs clean Blender 3D primitive programs (color-coded by canonical 3D position) with a LoRA-adapted `FLUX.2-klein` renderer, illustrating how clean 3D primitives plus trained interface conditioning avoid the flat SVG look on physical scenes.
- Long Lian, Boyi Li, Adam Yala, and Trevor Darrell, [*LLM-grounded Diffusion: Enhancing Prompt Understanding of Text-to-Image Diffusion Models with Large Language Models*](https://arxiv.org/abs/2305.13655) (TMLR 2024) — pioneering two-stage layout planning from an LLM into a frozen diffusion model.

#### Structure–Residual & Diffusion Image Compression
- Léon Bottou, Patrick Haffner, Paul G. Howard, Patrice Simard, Yoshua Bengio, and Yann LeCun, [*High Quality Document Image Compression with DjVu*](https://doi.org/10.1117/1.482609) (*Journal of Electronic Imaging*, 1998) — classic compound-image ancestor separating sharp foreground text and line art from continuous-tone wavelet backgrounds.
- Lucas Theis, Tim Salimans, Matthew D. Hoffman, and Fabian Mentzer, [*Lossy Compression with Gaussian Diffusion*](https://arxiv.org/abs/2206.08889) (2022) — connects Gaussian diffusion denoising directly to lossy compression rates via reverse-channel coding, grounding our reverse-path bit-rate view $R_{\text{diff}}(r \mid c)$.
- Marlène Careil, Matthew J. Muckley, Jakob Verbeek, and Stéphane Lathuilière, [*Towards Image Compression with Perfect Realism at Ultra-Low Bitrates*](https://arxiv.org/abs/2310.10325) (PerCo, ICLR 2024) — iterative diffusion decoding conditioned on compact spatial codes and global descriptions at ultra-low bitrates.
- Eric Lei, Yiğit Berkay Uslu, Hamed Hassani, and Shirin Saeedi Bidokhti, [*Text + Sketch: Image Compression at Ultra Low Rates*](https://arxiv.org/abs/2307.01944) (ICML 2023 Neural Compression Workshop) — splits ultra-low-bitrate image coding into a text prompt plus a compressed structural sketch guiding a conditional diffusion decoder.

#### Test-Time Compute for Diffusion
- Nanye Ma, Shangyuan Tong, Haolin Jia, Hexiang Hu, Yu-Chuan Su, Mingda Zhang, Xuan Yang, Yandong Li, Tommi Jaakkola, Xuhui Jia, and Saining Xie, [*Inference-Time Scaling for Diffusion Models beyond Scaling Denoising Steps*](https://arxiv.org/abs/2501.09732) (CVPR 2025) — frames inference-time compute scaling in diffusion as verifier-guided search over noise trajectories, providing the within-diffusion contrast to our cross-paradigm code-vs-diffusion allocation.

#### Noise and Spatial Frequency in Diffusion
- Sander Dieleman, [*Diffusion models are spectral autoregressors*](https://sander.ai/2024/09/02/spectral-autoregression.html) (2024) — the cleanest articulation of diffusion as coarse-to-fine frequency generation, which directly motivated our distinction between spatial frequency and signal entropy / procedurality.
- Chenlin Meng, Yutong He, Yang Song, Jiaming Song, Jiajun Wu, Jun-Yan Zhu, and Stefano Ermon, [*SDEdit: Guided Image Synthesis and Editing with Stochastic Differential Equations*](https://arxiv.org/abs/2108.01073) (ICLR 2022) — adds noise to an input image up to timestep $t$ and then denoises it.
