---
title: "How Much Should an LLM Draw?"
subtitle: "Visual code and diffusion as two ends of a continuous rate–distortion channel"
status: "v1.0-final"
date: "2026-12-23"
image: "figures/social/social_thumb.jpg"
image_alt: "Three pelicans riding bicycles along one pier: SVG code, code-guided diffusion, and pure diffusion"
author: "Brian Chao"
---

# How Much Should an LLM Draw?

![Three pelicans riding bicycles along one pier: SVG code, code-guided diffusion, and pure diffusion](figures/renders/F_teaser_pelican.svg)
*Figure 1: **Three ways to draw a pelican riding a bicycle.** All three use the same scene prompt. Left: `Pictor-27B` writes `3,426` tokens of SVG code, which renders as flat clip art. Middle: `Qwen-Image-2.1` uses that render as a reference and turns it into a photo with the same pose, wheels, and position. Right: the same diffusion model, given the text prompt only, makes a real-looking pelican, but with its own pose and bicycle. All three are real model outputs.*

There's a lot of debate recently on whether LLM code-based generation and tool-calling will become the ultimate form of image and video generation ([Mildenhall](https://x.com/BenMildenhall/status/2136197002346263020?wN=_wsFnMVH0odTs_7TozA&s=20), [Jiang](https://x.com/hanwenjiang1/status/2134130457793167362?Dk=29YkL-qvB7uI-xVINhE&s=20), [Zheng](https://x.com/LiangZheng_06/status/2136013771500130406?Yg=CJJhjtwQlfVYJPUcskg&s=20)), especially with the impressive Blender demos from frontier models. The pelican-riding-a-bicycle renderings are also getting better and better. Earlier this year we started with janky SVG pelicans, and now we have coding models writing Blender or Unreal Engine scripts to render photorealistic feathers with synced audio and a plot ([Claude Opus 5.6 short film](https://x.com/alexalbert__/status/2135100921264971953)). At this point, we already know LLMs are fully capable of tool calls and generating realistic videos. The issue is **cost**: generating a 1-minute video this way is still **orders of magnitude more expensive** than diffusion ([Mildenhall](https://x.com/BenMildenhall/status/2136197002346263020?wN=_wsFnMVH0odTs_7TozA&s=20)), though proponents argue that costs will drop drastically.

Now look at the other side of the spectrum, when we're trying to nail bar chart proportions, scatter plots, and text rendering. Diffusion often garbles small text and messes up numerical proportions, while code-based generation nails them to the pixel. With diffusion alone, you're likely to get a plausible-looking graph whose proportions are completely off.

Most of the debate now frames this as a binary choice, and even worse, a race: LLMs vs. diffusion, neural vs. symbolic, which paradigm will prevail? I think this misses the bigger and more interesting picture. LLMs and diffusion are **two complementary mechanisms** that handle different kinds of visual signals, and there is a clean bridge between them grounded in classical rate-distortion theory.

It's never about *whether* an LLM should draw, but instead **how much** it should draw. How much of an image's structure should be determined by a rule-based program before handing it off to diffusion to fill in the details?

In this blog post, I will motivate the LLM vs. diffusion question through classical rate-distortion theory. I then argue that the interface between them should be determined by splitting visual signals along *signal entropy* and *procedurality* rather than spatial frequencies. Finally, an empirical study on `Pictor-27B` ([Wang et al., 2026](https://arxiv.org/abs/2612.02434)) and `Qwen-Image-2.1` ([Yin et al., 2026](https://arxiv.org/abs/2612.18943)) validates our rate-distortion framing.

---

## Two kinds of visual information

![Visual code versus diffusion flipping across Procedural, Mixed, and Photoreal prompts](figures/renders/F_two_kinds_models.svg)
*Figure 2: **The same two paradigms flip depending on what you ask them to draw.** Real outputs from a visual-coding model (`Pictor-27B`) and a diffusion model (`Qwen-Image-2.1`) given identical prompts. Under each image, a green check marks what it gets right and a red cross marks what it gets wrong. <span style="color:#2F5D9B">**Left (Procedural):**</span> code nails the exact revenue bars, `Q1–Q4` labels, and legend while diffusion garbles the axis (`1, 02, 23, 04`). <span style="color:#2E8B6A">**Middle (Mixed):**</span> each gets half right: code draws strictly proportional bars (`22.8%` longest) beside a cartoon coffee cup, while diffusion renders a studio espresso pour but makes `18.2%` the longest bar. <span style="color:#C8553D">**Right (Photoreal):**</span> 2D code collapses into flat pale squiggles while diffusion renders luminous optical caustics on sand.*

Most images we care about consist of two types of visual signal: *rule-based, low-entropy structure*, and *stochastic, high-entropy phenomena*.
1. **Rule-governed, low-entropy structure**: layout, text, counts, alignment, charts. LLMs excel here because these rules are tiny in program space and can be defined in a few lines of code.
2. **Stochastic physical phenomena**: lighting, caustics, skin, hair, texture. Diffusion models have internalized this stochasticity into their weights and can yield stunning results in seconds.

Figure 2 shows this clear split: diffusion fails to obey strict numerical proportions in bar charts while code nails them exactly (left). For optical caustics, 2D code collapses into flat cartoonish streaks while diffusion produces convincing renderings (right). Of course, an LLM *can* also model caustics with enough code and tool calls, but at what cost? Note too that when an LLM calls a diffusion model as a tool, that isn't pure LLM generation; **we still need diffusion at the end**, which is exactly what this handoff means. For images that contain both kinds of signals, such as product photography or ads, **either paradigm alone is suboptimal**.

![Mondrian, a Hokusai drawing lesson, and Monet along the code-to-diffusion axis](figures/diagrams/F_art_triptych.svg)
*Figure 3: **Three artists, three places on the axis.** Mondrian's composition (left) is redrawn here from 251 bytes of gzipped SVG, so it is pure code. Monet's harbor (right) is all light and haze, which a short program cannot describe but a diffusion model has seen countless times. Hokusai's lesson (middle) is both: in *Quick Lessons in Simplified Drawing* (1812), the horse and rider are first built from compass circles and ruled triangles, then inked with fur, folds, pine needles, and brush texture. Hokusai plates: [*Hokusai's Method*](https://www.thamesandhudsonusa.com/books/hokusais-method-hardcover) (Thames & Hudson, 2025), pp. 32–33. Monet: public domain, Wikimedia Commons.*

This is not new to artists and centuries of visual art ([Michael Spalter](https://x.com/michaelspalter/status/2137211649845338254?Yg=3DajFNf9df7_F44aRLo&s=20)). **Mondrian's** paintings consist of strict rectangles and color blocks that can be replicated with 251 bytes of SVG. On the other extreme, **Monet's** impressionism is defined by stochastic texture, lighting, haze, and atmosphere, which would take heavy RL for an LLM to approximate, while diffusion models handle it naturally. In the middle lies **Hokusai**: in *Hokusai's Method*, the artist starts with compass circles and geometric primitives to establish structure, then gradually fills in the textures. Computer science has kept rediscovering this same split. Classic compound-image codecs like [DjVu](https://doi.org/10.1117/1.482609) separated sharp foreground text and line art from continuous-tone wavelet backgrounds. More recently, [LLM-grounded Diffusion](https://arxiv.org/abs/2305.13655) used an LLM to plan spatial layouts before handing off to a frozen diffusion model, [Code as Pixels](https://arxiv.org/abs/2612.17346) flipped the order to run Python edits mid-trajectory inside diffusion, and [Editing Images by Thinking on a Scratchpad](https://genintel.github.io/scratchpad/) paired Blender 3D primitive programs with a LoRA-adapted diffusion renderer.

Most real images sit in this middle ground, where the split between LLMs and diffusion is least obvious. Instead of treating image generation as a binary choice between them, it makes more sense to frame it as a **continuous rate-distortion allocation problem**:
> Given a fixed compute budget, how much should we allocate to an LLM to determine the structure, and how much should we leave to diffusion to fill in the rest for the highest fidelity?

---

## A rate–distortion lens

To formalize that question, we can borrow from **rate–distortion theory**, which studies one trade-off: spend more *rate* (budget) to describe a signal, and *distortion* drops. The interesting part is where to spend that budget.

Let $x$ be the target image. We describe it in two parts:
- **Visual code $c$:** the program that the LLM writes.
- **Residual $r$:** everything the code leaves out, such as lighting and texture, which diffusion supplies.

A **generator** $G$ turns the two parts into an image, $\hat{x} = G(c, r)$ (in our case, rendering the code and running diffusion guided by that render). The **distortion** $D(x, \hat{x}) \in [0, 1]$ measures how far $\hat{x}$ lands from $x$. Figure 4 plots the flip side, **fidelity** $1 - D$, where higher is better.

In classical compression, rate is measured in bits (such as `gzip` size or diffusion coding rates, as in [DiffC](https://arxiv.org/abs/2206.08889), [Text + Sketch](https://arxiv.org/abs/2307.01944), and [PerCo](https://arxiv.org/abs/2310.10325)). In practice, we care about **compute**: let $C_{\text{code}}(c)$ be the compute the LLM spends writing code, and $C_{\text{diff}}(r)$ the compute diffusion spends adding the residual, measured in FLOPs or runtime. Under a fixed total budget $B$, with $C_{\text{code}}(c) + C_{\text{diff}}(r) \le B$, we define the **code share** $\alpha$ as the fraction of compute spent on code:
$$\alpha \triangleq \frac{C_{\text{code}}(c)}{C_{\text{code}}(c) + C_{\text{diff}}(r)} \in [0, 1]$$
At $\alpha = 0$ all budget goes to diffusion; at $\alpha = 1$ all budget goes to visual code. The best code share, $\alpha^*$, achieves the lowest distortion at a given budget.

![A toy rate-distortion model and the best code share](figures/figures/F0_rd_theory.svg)
*Figure 4: **A toy rate–distortion model predicts where each kind of image wants its budget.** (a) At a fixed budget, the procedural curve peaks near $\alpha = 0.74$ and the photoreal curve near $\alpha = 0.07$. The mixed curve peaks inside the range, at $\alpha = 0.40$, where one more unit of budget helps equally whether it goes to code or to diffusion. (b) The best code share $\alpha^*$ across procedurality $\Pi(x)$ (how rule-governed the image is, from $0$ to $1$) and total budget $B$ splits into a pure-diffusion region (caustics, hair, water), a hybrid band (Hokusai), and a pure-code region (Mondrian: charts, UI, typography).*

Whenever a signal mixes both regimes, the best split lies inside the range, $0 < \alpha^* < 1$ (Figure 4). It sits where one more unit of budget lowers distortion by the same amount, whether it goes to code or to diffusion:

$$-\frac{\partial D}{\partial C_{\text{code}}} = -\frac{\partial D}{\partial C_{\text{diff}}}$$

The left side is how much the distortion $D$ drops for one more unit of compute on code. The right side is the same for diffusion. If one side were larger, you would move budget there.

On a Mondrian-like procedural image, a tiny amount of code reduces distortion immediately while diffusion struggles with sharp rules, pulling $\alpha^*$ toward $1$. On a Monet-like photograph, code barely affects fidelity while diffusion excels, pulling $\alpha^*$ toward $0$. On a Hokusai-like mixed image, the first chunk of code captures the cheap, low-entropy structure before hitting **diminishing returns**, and the rest of the budget goes to diffusion to supply lighting and texture.

---

## Spatial frequency is the wrong axis

![Spatial frequency versus signal entropy with real visual-code and diffusion examples](figures/diagrams/F_frequency_axis.svg)
*Figure 5: **Spatial frequency is the wrong axis.** Real crops from `Qwen-Image-2.1` (top) and `Pictor-27B` (bottom). Adding Gaussian noise cuts vertically, by spatial frequency (dashed line), grouping sharp chart text and axis ticks together with optical caustics. The boundary we actually want is horizontal (green): low-entropy, rule-governed structure belongs to code, while high-entropy stochastic physics belongs to diffusion.*

Let's take a look back at the horizontal axis of Figure 4b: **procedurality $\Pi(x)$**. What actually *is* that axis, and how does it tell us to design a real system?

If you spent a lot of time thinking about diffusion models like me, there is a very tempting shortcut here. **Diffusion is spectral autoregression** ([Dieleman, 2024](https://sander.ai/2024/09/02/spectral-autoregression.html)): isotropic Gaussian noise destroys high spatial frequencies first and low spatial frequencies last, so reverse sampling paints coarse layout first and fine detail last. Put that together with visual code and you might guess:

> *"Easy! Code draws the low spatial frequencies (coarse layout and big shapes), and diffusion paints the high spatial frequencies (fine detail)."*

However, if you test that intuition with Figure 5, it immediately falls apart. **Text** is made of razor-sharp, high-spatial-frequency strokes. Thin chart gridlines and axis ticks live at the exact same high spatial frequencies as **caustics, strands of hair, and foliage**. Diffusion renders *all* of them last, but code is only good at the text, gridlines, and ticks.

The real separating axis isn't spatial frequency, it is **signal entropy**. That is, how compressible a region is under a symbolic grammar versus a continuous natural-image prior. That distinction directly shapes how we measure procedurality in practice:

### Measuring procedurality $\Pi(x)$ from signal entropy

![Five deterministic procedurality cues computed on Procedural, Mixed, and Photoreal images](figures/figures/F_procedurality_5cues.svg)
*Figure 6: **How we measure procedurality $\Pi(x)$.** All five deterministic cues computed directly on three real images (top: procedural graphic, $\Pi = 0.79$; middle: mixed poster, $\Pi = 0.65$; bottom: photoreal mountain lake, $\Pi = 0.44$). The first column shows each input image. **(a)** Fast pure-vector `vtracer` reconstruction score. **(b)** Flat-region pixel mask ($|\nabla I| < 0.03$, blue); notice how on the mixed poster it cleanly splits the flat graphic sidebar from the textured photograph. **(c)** 16-color CIELAB k-means quantization, with the 16 colors above each image (largest share first), nearly lossless on the graphic ($\text{MSE } 0.2 \times 10^{-4}$) but visibly banded on water and sky ($7.1 \times 10^{-4}$). **(d)** Gradient orientation histogram ($-180^\circ$ to $180^\circ$): sharp axis-aligned spikes on rule-governed graphics versus a flat broadband distribution on natural texture. **(e)** Deterministic RapidOCR text boxes, drawn over a faded copy of the image.*

Because spatial frequency alone confuses typography with foliage, we do *not* measure procedurality with the Fourier transform or other spectral filters. Instead, as illustrated in Figure 6, we compute a deterministic **procedurality score $\Pi(x) \in [0, 1]$** directly from an image by combining five entropy and compressibility cues:
- **Empirical vector compressibility** (how well a fast pure-vector pass fits $x$);
- **Flat-region fraction** (share of pixels in low-gradient constant-color regions);
- **16-color palette quantization MSE** (near zero for flat graphics and type, large for continuous lighting and skin);
- **High-frequency texture entropy** (orientation entropy of local gradients: spiky at $0^\circ/90^\circ$ for charts and type, broadband for water and foliage);
- **OCR text area fraction** (detected by deterministic RapidOCR).

Notice how those five cues directly realize the four quadrants in Figure 5: text has high spatial frequency with *low* palette error, *low* orientation entropy, and *high* OCR density; water and foliage have high spatial frequency with *high* texture entropy and *high* palette error. Together, they provide a concrete, entropy-grounded measure of where any visual signal sits along the procedural-to-photoreal axis.

---

## Testing it on real LLM + diffusion

Figure 4 is a toy rate–distortion model. To test it on real models, we built a benchmark of 100 text-to-image prompts spanning the full spectrum of procedurality (from macro photographs and portraits, through mixed scenes that pair photorealistic materials with exact counts, grids, and proportional charts, to pure charts, dashboards, calendars, and geometric layouts) and ran them on `Pictor-27B` and `Qwen-Image-2.1`. For each prompt, the LLM writes no code, a short sketch, or a full program (with or without extra thinking tokens, which count toward the code budget). We pair each code draft with a sweep of diffusion step counts and run the whole study across multiple seeds. In the hybrid runs, we pass the rendered code into `Qwen-Image-2.1` as **reference-image tokens** (the same way image-editing models read an input picture), rather than adding Gaussian noise to the render, since Gaussian noise blurs sharp text along with flat shading.

To make this comparison fair, we track compute in both **batched GPU time** (accounting for slower token generation on longer programs and thinking traces) and hardware-free **active FLOPs**, giving diffusion whatever budget remains after the code finishes. For evaluation, a blind vision-language judge scores prompt-specific facts (counts, labels, bar proportions, layout) alongside visual quality, reporting both a **smooth fidelity score** and a strict **exact pass rate** (every check passed at once), while avoiding learned aesthetic scorers or flat document OCR that bias toward one paradigm.

![Fidelity against realized code share on Pictor-27B and Qwen-Image-2.1](figures/figures/F7_code_share.svg)
*Figure 7: **The real curves match Figure 4a once compute and fidelity are measured cleanly.** Each curve plots quality against the share of compute spent on code $\alpha$ across photographs, mixed scenes, and procedural graphics. **(a)** Smooth fidelity at a fixed GPU-time budget. **(b)** Strict exact pass rate (every fact and visual check passed) at the same budget. **(c)** The same runs priced in hardware-free active FLOPs. Large dots mark each regime's best split $\alpha^*$; hollow dots mark dominated settings.*

Figure 7 reproduces the three-regime structure predicted by Figure 4a:

- **Photoreal prompts peak at pure diffusion.** Pure diffusion produces the best lighting, texture, and perspective; adding a 2D code draft only flattens the scene.
- **Mixed prompts peak in the middle.** When a scene pairs photorealistic materials with exact counts, grids, or charts, spending roughly a third of the budget on a compact structural sketch and the rest on diffusion beats both extremes. Giving code too much budget starves diffusion of the steps needed to make the draft look real.
- **Procedural prompts peak at code-heavy or pure-code allocations.** On charts, dashboards, and calendars, diffusion scrambles labels and numbers. Code-heavy allocations lead under GPU time, and pure code wins outright in hardware-free **active FLOPs** (Figure 7c), where token generation isn't bottlenecked by memory bandwidth.

**Where does the middle peak vanish?** Across a broader sweep of everyday prompts, we found an **honest boundary**: on natural photos with only a short sign or a few display words, `Qwen-Image-2.1` already gets both the text and the photo right on its own. A hybrid sweet spot only appears when a prompt genuinely combines *both* hard symbolic constraints (counts, proportions, dense labels) and physical realism.

![Empirical procedurality-budget phase map and exchange-rate invariance](figures/figures/F8_best_share_map.svg)
*Figure 8: **The empirical phase map recovers all three regions of Figure 4b and holds across pricing models.** **(a)** Best code share $\alpha^*$ as a function of procedurality $\Pi(x)$ and total compute budget $B$. Ticks along the bottom mark individual prompts. **(b)** How the best code share for each regime behaves as we sweep the relative cost $\gamma$ of diffusion versus code, from GPU time to raw active FLOPs.*

Figure 8 recovers the empirical twin of Figure 4b: photographs stay at pure diffusion across all budgets, tight-budget procedural graphics want pure code, and the Hokusai hybrid band sits in between, rising as total budget grows. Figure 8b shows this ordering holds whether we price compute in **GPU-seconds or raw FLOPs**.

![Real Pictor-27B and Qwen-Image-2.1 outputs across Procedural, Mixed, and Photoreal prompts](figures/renders/F9_exp016_renders.svg)
*Figure 9: **How each pure method fails, and where a hybrid wins.** Three prompts, one per regime, from the same benchmark. The columns show pure code, the best hybrid, and pure diffusion. The small image before each hybrid is the LLM sketch that the hybrid starts from. Border colors show the method: blue for code, green for hybrid, orange for diffusion. The last column zooms into the gold box: the failing image on top and the better image below. **Top (calendar):** diffusion repeats and scrambles the dates, while code places all 31 correctly. **Middle (weather card):** code draws a cartoon cabin, and diffusion breaks the chart. The hybrid keeps the exact chart from the code and adds a real photograph. **Bottom (portrait):** code draws a flat cartoon, and the hybrid carries stiff strands of hair from the sketch into the photo. Pure diffusion is the only clean result.*

Figure 9 shows this in pixels: diffusion scrambles the calendar dates, pure code turns the cabin into flat clip art, and only the hybrid gets both halves of the weather card right, while on the portrait, **the sketch's stiff hair strokes leak into the photo**.

Three takeaways stand out from the study:
- **Extreme prompts belong to pure paradigms.** Pure diffusion wins on photoreal scenes, and code dominates on charts, dashboards, and layouts.
- **The hybrid sweet spot is real, but narrow.** A compact code sketch plus diffusion beats both extremes only when a scene genuinely demands both symbolic precision and physical realism.
- **Hardware bottlenecks shift the split.** Pure code wins outright in raw FLOPs on procedural prompts, whereas memory-bound token generation pushes the practical GPU-time optimum slightly toward hybrid polish, suggesting faster decoding would shift the balance even further toward code.

---

## What is next?

Figures 7–8 confirm that the rate–distortion framing in Figure 4 predicts the empirical results: photorealistic scenes prefer diffusion, procedural content prefers pure code, and mixed content lands in the middle (a code draft followed by a diffusion render). This is a simplified analysis (defining mixed content by combining two signal types blurs real-world boundaries), but it already demonstrates a non-binary split between LLMs and diffusion. The failure cases also highlight the limits of the current setup.

**The ceiling of a poor interface.** With a limited code budget, pure SVG is a clumsy interface to pass into diffusion (see the stiff strands of hair in Figure 9's hybrid portrait). The diffusion model was also never trained to condition on a rough code sketch; it simply **traces whatever contours the LLM gives it**, filling in blocks with photorealistic textures and inevitably inheriting any weird proportions from the SVG. Either the diffusion model needs to be trained to respect rough outlines rather than trace them verbatim, or the LLM needs to be fine-tuned so its renders give diffusion accurate proportions, like a ControlNet-style conditioning signal. Both paths call for **co-designing the LLM and diffusion interface end-to-end**.

I see three promising directions moving forward:

1. **A better visual language + trained interface.** Recent demos and papers have begun exploring richer intermediate representations, such as scripting 3D engines like Blender Python and training diffusion models to condition on those intermediate renders ([Editing Images by Thinking on a Scratchpad](https://genintel.github.io/scratchpad/), akin to NVIDIA's DLSS). Similarly, [Hanwen Jiang's post](https://x.com/hanwenjiang1/status/2134130457793167362?Dk=29YkL-qvB7uI-xVINhE&s=20) (*How to Write an Image*) used autoresearch to develop a visual language built from geometric primitives that could serve as a much cleaner bridge into diffusion.
2. **Automatic resource allocation.** A learned router could predict how much budget to give the LLM (thinking effort, code length) and route each prompt to pure diffusion, pure code, or a hybrid, operating directly along the optimal curve in Figure 8.
3. **Test-time compute on the right axis.** Current test-time scaling for visual generation mostly focuses on denoising steps and seed search ([Ma et al., 2025](https://arxiv.org/abs/2501.09732)). For procedural or heavily structured scenes, spending extra compute on code is a much stronger scaling axis.

My final take is that we should **keep a sharp, well-trained boundary** between LLMs and diffusion rather than blurring everything into one monolithic model. Code is editable, controllable, and persistent: any workflow that demands iterative refinement and fine-grained control (VFX, storyboarding, product shots) benefits from the precision of code first, with diffusion filling in the rest. Pure diffusion still shines on its own for one-off aesthetic exploration, quickly sampling ideas and establishing an overall mood where persistence isn't the goal.

So how much should an LLM draw? **Anything procedural that can be cleanly expressed in code, leaving the stochastic rest to diffusion**, with the exact handoff learned jointly as part of the system.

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
- Nicole Wang, Zhanhao Liang, Xingjian Leng, and Liang Zheng, [*Code-based Image Generation: Benchmarking, Baselines, and Improved Rewards*](https://arxiv.org/abs/2612.02434) (2026)
- Shengming Yin, Zhening Liu, Ningyuan Tang, et al., [*Qwen-Image-2.1: A General, Fast, and Strong Open Image Generation Foundation Model*](https://arxiv.org/abs/2612.18943) (2026)

#### Visual Code, Primitives & Diffusion Hybrids
- Hongyang Du, Yunfei Xie, Cheng Wan, Xiaoyan Cong, Shihang Gui, Shitian Zhao, Vitor Guizilini, Chen Wei, Junjie Ye, and Yue Wang, [*Code as Pixels: Language Model Programs for Better Image Diffusion*](https://arxiv.org/abs/2612.17346) (2026)
- Rishabh Agrawal and Adam Kortylewski, [*Editing Images by Thinking on a Scratchpad*](https://genintel.github.io/scratchpad/) (2026)
- Long Lian, Boyi Li, Adam Yala, and Trevor Darrell, [*LLM-grounded Diffusion: Enhancing Prompt Understanding of Text-to-Image Diffusion Models with Large Language Models*](https://arxiv.org/abs/2305.13655) (TMLR 2024)

#### Structure–Residual & Diffusion Image Compression
- Léon Bottou, Patrick Haffner, Paul G. Howard, Patrice Simard, Yoshua Bengio, and Yann LeCun, [*High Quality Document Image Compression with DjVu*](https://doi.org/10.1117/1.482609) (*Journal of Electronic Imaging*, 1998)
- Lucas Theis, Tim Salimans, Matthew D. Hoffman, and Fabian Mentzer, [*Lossy Compression with Gaussian Diffusion*](https://arxiv.org/abs/2206.08889) (2022)
- Marlène Careil, Matthew J. Muckley, Jakob Verbeek, and Stéphane Lathuilière, [*Towards Image Compression with Perfect Realism at Ultra-Low Bitrates*](https://arxiv.org/abs/2310.10325) (PerCo, ICLR 2024)
- Eric Lei, Yiğit Berkay Uslu, Hamed Hassani, and Shirin Saeedi Bidokhti, [*Text + Sketch: Image Compression at Ultra Low Rates*](https://arxiv.org/abs/2307.01944) (ICML 2023 Neural Compression Workshop)

#### Test-Time Compute for Diffusion
- Nanye Ma, Shangyuan Tong, Haolin Jia, Hexiang Hu, Yu-Chuan Su, Mingda Zhang, Xuan Yang, Yandong Li, Tommi Jaakkola, Xuhui Jia, and Saining Xie, [*Inference-Time Scaling for Diffusion Models beyond Scaling Denoising Steps*](https://arxiv.org/abs/2501.09732) (CVPR 2025)

#### Noise and Spatial Frequency in Diffusion
- Sander Dieleman, [*Diffusion models are spectral autoregressors*](https://sander.ai/2024/09/02/spectral-autoregression.html) (2024)
