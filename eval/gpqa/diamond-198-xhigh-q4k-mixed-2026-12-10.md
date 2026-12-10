# GPQA-Diamond Full 198-Question Eval — Qwen4-35B-A3B Pi-Agent v3 `Q4K-Mixed` (RTX 4060 8GB)

> **Contamination-free report:** Contains only aggregate metrics and per-question IDs/scores (no raw benchmark questions or choices from gated `Idavidrein/gpqa`).

## Configuration

- **Model:** `Qwen4-35B-A3B-Pi-Agent-v3-Q4K-Mixed.gguf` (`4.35 bpw`, BF16-merged `Pi-Agent-LoRA v3.0`) + `PLE-Q4.gguf`
- **Hardware & Runtime:** NVIDIA RTX 4060 Laptop 8 GiB + 32 GiB RAM (Windows 11) · Strata `0.1.77` + DFlash2 (`--pool-affinity p-cores`, `--kv int8`, `98,304` ctx, pinned cap `<= 13.2 GiB`)
- **Protocol:** Zero-shot OpenAI simple-evals prompt, deterministic option shuffle (`seed=42`), single run (`pass@1`), direct model endpoint bypassing Pi Agent
- **Sampling (Official Qwen4 Thinking):** `reasoning_effort=xhigh`, `temperature=1.0`, `top_p=0.95`, `top_k=20`, `min_p=0.0`, `presence_penalty=0.0`, `repetition_penalty=1.0`, `max_tokens=65536`
- **Note on Reasoning Ceiling:** Under `96K` (`98,304`) context, Strata enforces an internal `49,152` (48K) reasoning guard that gracefully prompts the model to finalize its answer (`13 / 198` items hit this guard).

## Summary Results

| Metric | Result | Notes |
|---|---:|---|
| **Overall GPQA-Diamond (198 Qs)** | **`167 / 198 (84.34%)`** | `0` length truncations, `0` unparsed |
| **Naturally Completed (No 48K Cap)** | **`162 / 185 (87.57%)`** | Matches HF community (`86.9%`) & ISTA 3.25-bit (`87.54%`); `-1.15%` vs Stock BF16 (`88.72%`) |
| **Hit Strata 48K Reasoning Guard** | `5 / 13 (38.5%)` | Forced early answer submission on long Chemistry/Biology items |
| **Total Generated Tokens / Wall Time** | **`1,525,554` tokens / `5.39 h`** | Zero crashes across 5.39 h continuous laptop run |
| **Decode Throughput** | **Mean `82.8 tok/s`** | Median `80.0` · Min `58.8` · Max **`115.9 tok/s`** |
| **Tokens per Question** | Mean `7705` | Median `1120` · P90 `34971` · Max `49803` |

## Domain Breakdown

| Domain | All Items | Naturally Completed (No 48K Cap) | Hit 48K Guard |
|---|---:|---:|---:|
| **Physics** | **82 / 86 (95.3%)** | 81 / 85 (95.3%) | 1 / 1 |
| **Chemistry** | **75 / 93 (80.6%)** | 71 / 83 (85.5%) | 4 / 10 |
| **Biology** | **10 / 19 (52.6%)** | 10 / 17 (58.8%) | 0 / 2 |

## Honest Takeaways & v4 Improvement Plan

1. **Physics / Mathematical Logic (`82/86 = 95.3%`):** Virtually lossless vs Stock BF16 — confirms coding/reasoning pathways remain completely intact at `4.35 bpw` on an 8 GB laptop GPU.
2. **48K Reasoning Ceiling Effect (`13` items):** Strata's 96K-context 48K reasoning guard accounts for `8` of the `31` total errors (`38.5%` accuracy on capped items vs `87.57%` on naturally completed items).
3. **Biology Shortfall (`10/19 = 52.6%`):** Reflects the combined domain trade-off of `Pi-Agent-LoRA v3.0` (coding/tool-calling LoRA merged into 310 core tensors), a coding-skewed `imatrix` calibration set (lower activation coverage on specialized biology MoE experts), and `PLE-Q4`. Planned **v4** will broaden `imatrix` to 100% 256-expert STEM+Coding coverage and benchmark uncapped at 128K+.

## Per-Question Metadata Log

| # | Record ID | Domain | Subdomain | Gold | Pred | Result | Tokens | Speed | Time | 48K Cap |
|---:|---|---|---|:---:|:---:|:---:|---:|---:|---:|:---:|
| 1 | `rec06pnAkLOr2t2mp` | Physics | Physics (general) | B | B | OK | 474 | 77.9 tok/s | 30.4s | - |
| 2 | `rec0Arme2jcXQZnAW` | Chemistry | Organic Chemistry | C | C | OK | 663 | 76.0 tok/s | 10.0s | - |
| 3 | `rec0wZvZgiz320KRs` | Physics | Quantum Mechanics | A | A | OK | 494 | 96.3 tok/s | 6.3s | - |
| 4 | `rec0yTRmO1o1xCA6H` | Physics | Electromagnetism and Photonics | B | B | OK | 548 | 79.8 tok/s | 7.9s | - |
| 5 | `rec1zl5LvaatzGhFt` | Physics | Quantum Mechanics | A | A | OK | 718 | 104.6 tok/s | 8.0s | - |
| 6 | `rec260hNUCEj109Dj` | Physics | Quantum Mechanics | D | D | OK | 670 | 102.7 tok/s | 7.2s | - |
| 7 | `rec2UlKqC6RFHdcro` | Physics | High-energy particle physics | C | C | OK | 655 | 99.3 tok/s | 7.3s | - |
| 8 | `rec2ZTsqazBZ3LTWZ` | Biology | Genetics | C | C | OK | 1173 | 74.2 tok/s | 16.9s | - |
| 9 | `rec2fsnzUuvNtUYK8` | Chemistry | Organic Chemistry | A | A | OK | 24350 | 74.6 tok/s | 326.4s | - |
| 10 | `rec4JrWy7Il8ho5vk` | Physics | Astrophysics | B | B | OK | 503 | 72.5 tok/s | 7.6s | - |
| 11 | `rec4L69T0Y1AS4AFS` | Biology | Molecular Biology | C | B | WRONG | 10938 | 65.8 tok/s | 167.2s | - |
| 12 | `rec4UqStf9WUVif1f` | Physics | High-energy particle physics | A | A | OK | 882 | 108.2 tok/s | 8.8s | - |
| 13 | `rec4r4KWNLrT7g2kR` | Chemistry | Organic Chemistry | B | B | OK | 12471 | 67.2 tok/s | 186.4s | - |
| 14 | `rec527dNeEtWJrYNl` | Biology | Molecular Biology | D | D | OK | 3810 | 62.0 tok/s | 62.2s | - |
| 15 | `rec5eA17Qr1ucNLUf` | Physics | Physics (general) | B | B | OK | 732 | 90.1 tok/s | 9.0s | - |
| 16 | `rec5rjeLsEq5Fg7Oj` | Chemistry | Organic Chemistry | A | A | OK | 49803 | 78.8 tok/s | 632.7s | YES |
| 17 | `rec7C06XOB2h298ue` | Chemistry | Chemistry (general) | C | C | OK | 478 | 99.3 tok/s | 5.8s | - |
| 18 | `rec7qmSnbud4FHSqL` | Physics | Physics (general) | A | A | OK | 784 | 90.1 tok/s | 9.7s | - |
| 19 | `rec8nshandHARTkrg` | Chemistry | Organic Chemistry | D | D | OK | 1012 | 78.4 tok/s | 14.1s | - |
| 20 | `rec8y3ZrBOcLgNEkE` | Physics | Quantum Mechanics | A | A | OK | 250 | 80.1 tok/s | 4.0s | - |
| 21 | `rec9GugrngvsQR99A` | Chemistry | Organic Chemistry | D | D | OK | 747 | 82.9 tok/s | 9.9s | - |
| 22 | `rec9ubQihAh6g9bft` | Chemistry | Chemistry (general) | B | A | WRONG | 551 | 78.3 tok/s | 7.7s | - |
| 23 | `recA1i5ZAh0Uzclxp` | Chemistry | Organic Chemistry | D | D | OK | 6121 | 77.2 tok/s | 80.3s | - |
| 24 | `recAAJoHMW45Lv5je` | Chemistry | Organic Chemistry | A | A | OK | 2226 | 87.7 tok/s | 26.1s | - |
| 25 | `recBGxVySx1pkrO1i` | Chemistry | Organic Chemistry | B | B | OK | 1165 | 77.9 tok/s | 15.8s | - |
| 26 | `recBXlqrZUCR897It` | Chemistry | Organic Chemistry | B | B | OK | 4374 | 81.3 tok/s | 54.6s | - |
| 27 | `recBtVK8rBVtIlXDq` | Biology | Molecular Biology | D | D | OK | 953 | 76.1 tok/s | 13.2s | - |
| 28 | `recCJJOeBGERaHYax` | Chemistry | Organic Chemistry | A | A | OK | 5102 | 70.1 tok/s | 73.6s | - |
| 29 | `recD8oX1KevFbl7bL` | Biology | Genetics | C | C | OK | 3970 | 84.1 tok/s | 48.1s | - |
| 30 | `recDDxpS9s8cwkqfq` | Chemistry | Organic Chemistry | A | A | OK | 522 | 79.9 tok/s | 7.1s | - |
| 31 | `recDj2Y2BbtV02Wv5` | Chemistry | Organic Chemistry | C | B | WRONG | 547 | 75.0 tok/s | 7.9s | - |
| 32 | `recDytVnNYZe2HuUU` | Physics | High-energy particle physics | D | D | OK | 3799 | 89.5 tok/s | 43.0s | - |
| 33 | `recEmTBhx2hgw6tPQ` | Chemistry | Organic Chemistry | C | B | WRONG | 49174 | 84.1 tok/s | 585.6s | YES |
| 34 | `recFaL6j8UMhutXrc` | Chemistry | Organic Chemistry | B | B | OK | 4364 | 83.9 tok/s | 52.9s | - |
| 35 | `recG1ljJQcVy6CbSl` | Physics | Physics (general) | D | D | OK | 664 | 91.3 tok/s | 8.1s | - |
| 36 | `recGFKDUd8qgz81Zl` | Physics | Astrophysics | A | A | OK | 878 | 84.9 tok/s | 11.0s | - |
| 37 | `recGFNRVl1qBZGwyU` | Chemistry | Organic Chemistry | D | D | OK | 18234 | 74.1 tok/s | 246.8s | - |
| 38 | `recHVUd2DkoKfedJZ` | Chemistry | Organic Chemistry | D | D | OK | 891 | 76.7 tok/s | 12.5s | - |
| 39 | `recI1ls9OXdxatHQn` | Physics | Quantum Mechanics | A | A | OK | 553 | 95.6 tok/s | 6.5s | - |
| 40 | `recIDiDKKrN61Auyr` | Chemistry | Organic Chemistry | A | A | OK | 520 | 68.6 tok/s | 8.5s | - |
| 41 | `recIIUynGGpsGEYuo` | Physics | Relativistic Mechanics | C | C | OK | 378 | 82.6 tok/s | 5.3s | - |
| 42 | `recIMcQfaQNa6vzsT` | Physics | Astrophysics | C | C | OK | 506 | 103.3 tok/s | 5.6s | - |
| 43 | `recINSFEYLCyyd08m` | Chemistry | Organic Chemistry | D | D | OK | 1480 | 88.9 tok/s | 17.6s | - |
| 44 | `recIOlKBsOeEcgkA1` | Biology | Molecular Biology | D | D | OK | 619 | 66.2 tok/s | 10.2s | - |
| 45 | `recIj8lR4tuDgrHou` | Physics | Quantum Mechanics | A | A | OK | 1279 | 91.5 tok/s | 14.8s | - |
| 46 | `recIlghoOw5VbY4Zh` | Chemistry | Organic Chemistry | D | D | OK | 42772 | 81.2 tok/s | 527.1s | - |
| 47 | `recJJcOHhFeSaRpl4` | Chemistry | Organic Chemistry | C | C | OK | 728 | 82.8 tok/s | 9.6s | - |
| 48 | `recJZ3QEfRKjYw9a7` | Chemistry | Organic Chemistry | D | D | OK | 1102 | 78.9 tok/s | 14.7s | - |
| 49 | `recK9F5aqdaybl8bb` | Chemistry | Organic Chemistry | B | B | OK | 28793 | 74.4 tok/s | 388.0s | - |
| 50 | `recKcjTwONILZqHAX` | Physics | High-energy particle physics | B | B | OK | 345 | 79.6 tok/s | 5.3s | - |
| 51 | `recKm6LNWykGapmCr` | Physics | Electromagnetism and Photonics | D | D | OK | 576 | 95.3 tok/s | 6.9s | - |
| 52 | `recKv4hFyNpViUXnL` | Physics | Astrophysics | B | B | OK | 924 | 94.5 tok/s | 10.8s | - |
| 53 | `recL9MFV5zmdlle5T` | Chemistry | Chemistry (general) | A | A | OK | 2003 | 73.1 tok/s | 28.4s | - |
| 54 | `recLAgwx9vbgB5EHk` | Chemistry | Organic Chemistry | B | B | OK | 1871 | 83.7 tok/s | 23.1s | - |
| 55 | `recLSzwBUS3olCjhl` | Chemistry | Chemistry (general) | B | B | OK | 821 | 79.6 tok/s | 11.1s | - |
| 56 | `recLrRirj7iXoB0rU` | Physics | Quantum Mechanics | A | A | OK | 3148 | 82.0 tok/s | 39.3s | - |
| 57 | `recN4DY9Q5V03glmQ` | Physics | Quantum Mechanics | C | C | OK | 14636 | 89.6 tok/s | 164.1s | - |
| 58 | `recNAiPUKOulQbKVP` | Physics | High-energy particle physics | C | C | OK | 326 | 63.3 tok/s | 5.7s | - |
| 59 | `recNFJjE5PPTqVJGv` | Chemistry | Chemistry (general) | D | D | OK | 1648 | 95.6 tok/s | 18.0s | - |
| 60 | `recNu3MXkvWUzHZr9` | Physics | Relativistic Mechanics | D | D | OK | 710 | 87.7 tok/s | 8.8s | - |
| 61 | `recNuT2oSnO86bxOx` | Chemistry | Organic Chemistry | B | B | OK | 1332 | 74.0 tok/s | 18.8s | - |
| 62 | `recO3hvCWRGiG0odN` | Chemistry | Organic Chemistry | A | A | OK | 1840 | 77.2 tok/s | 24.6s | - |
| 63 | `recOYsaYs6RmtlTDy` | Physics | Quantum Mechanics | A | A | OK | 5010 | 81.7 tok/s | 62.1s | - |
| 64 | `recOkA2zsy4GSMD9R` | Chemistry | Inorganic Chemistry | D | D | OK | 2894 | 84.3 tok/s | 35.1s | - |
| 65 | `recOvqPKUtyy9ISA1` | Chemistry | Organic Chemistry | C | C | OK | 37133 | 78.6 tok/s | 473.3s | - |
| 66 | `recPL4ZPpVYxgMu57` | Physics | High-energy particle physics | D | D | OK | 621 | 71.5 tok/s | 9.4s | - |
| 67 | `recPSTGXK3P39yNYT` | Physics | Quantum Mechanics | A | A | OK | 485 | 89.2 tok/s | 6.4s | - |
| 68 | `recPzW1WqRnPs57D6` | Physics | Quantum Mechanics | B | B | OK | 514 | 88.8 tok/s | 6.5s | - |
| 69 | `recQ8oxSY2aCwFRS8` | Physics | High-energy particle physics | A | A | OK | 808 | 84.1 tok/s | 10.3s | - |
| 70 | `recQiWOxhkXRz9NVE` | Chemistry | Chemistry (general) | C | C | OK | 49504 | 77.7 tok/s | 637.5s | YES |
| 71 | `recRTiyaRymerDJ4y` | Physics | Physics (general) | A | A | OK | 484 | 94.6 tok/s | 5.9s | - |
| 72 | `recRgabRzMaEoBRcM` | Chemistry | Organic Chemistry | D | B | WRONG | 49254 | 100.1 tok/s | 492.8s | YES |
| 73 | `recS48OsU6kVadBPW` | Physics | Relativistic Mechanics | D | D | OK | 625 | 108.7 tok/s | 6.7s | - |
| 74 | `recSBcGLPatKb3Ygu` | Physics | Physics (general) | C | C | OK | 624 | 83.0 tok/s | 8.4s | - |
| 75 | `recTs7qzfJs6kfLUK` | Biology | Molecular Biology | A | D | WRONG | 49468 | 115.9 tok/s | 428.0s | YES |
| 76 | `recUBgVlkKzcRPDdK` | Biology | Molecular Biology | D | D | OK | 459 | 66.4 tok/s | 8.0s | - |
| 77 | `recUOePh79cp4T2Bg` | Chemistry | Organic Chemistry | A | D | WRONG | 49596 | 74.4 tok/s | 667.7s | YES |
| 78 | `recV1nqYQvpII94oC` | Physics | Electromagnetism and Photonics | A | A | OK | 1127 | 89.2 tok/s | 14.0s | - |
| 79 | `recVEXvhYxAhELVqB` | Chemistry | Organic Chemistry | B | B | OK | 11221 | 76.4 tok/s | 148.2s | - |
| 80 | `recVvpD8miVjmmyfe` | Biology | Molecular Biology | D | A | WRONG | 45030 | 84.2 tok/s | 535.8s | - |
| 81 | `recWPMm91mGDLXONm` | Chemistry | Organic Chemistry | A | A | OK | 1127 | 76.4 tok/s | 15.7s | - |
| 82 | `recWxGU8Q4YReJ1tb` | Chemistry | Organic Chemistry | A | B | WRONG | 49207 | 78.7 tok/s | 627.0s | YES |
| 83 | `recWzUUYBN0NuXO2k` | Chemistry | Chemistry (general) | D | D | OK | 1017 | 106.8 tok/s | 10.4s | - |
| 84 | `recXsuOHRBLcyenF2` | Physics | Physics (general) | A | A | OK | 356 | 67.8 tok/s | 6.2s | - |
| 85 | `recXvQ6gWAmyakrpD` | Physics | Astrophysics | B | B | OK | 1050 | 88.7 tok/s | 13.0s | - |
| 86 | `recYA3LPsCvF1fTMI` | Chemistry | Organic Chemistry | A | B | WRONG | 3237 | 76.2 tok/s | 43.5s | - |
| 87 | `recYOzCsevNz61Lyn` | Chemistry | Chemistry (general) | A | A | OK | 1107 | 77.1 tok/s | 15.3s | - |
| 88 | `recYt8xx80OTyDsL0` | Biology | Molecular Biology | B | B | OK | 391 | 69.6 tok/s | 6.3s | - |
| 89 | `recZ13cwgDQf9jRd9` | Chemistry | Organic Chemistry | B | A | WRONG | 37344 | 72.0 tok/s | 519.6s | - |
| 90 | `recZSGUkn56v9kEp1` | Chemistry | Organic Chemistry | C | C | OK | 10293 | 76.1 tok/s | 136.0s | - |
| 91 | `recZWeueB7lSPR6wN` | Chemistry | Organic Chemistry | A | B | WRONG | 36710 | 76.0 tok/s | 483.9s | - |
| 92 | `recZbxrocrxh9YENH` | Chemistry | Chemistry (general) | C | C | OK | 2530 | 90.0 tok/s | 28.9s | - |
| 93 | `recZdZxsN0AxDx0pB` | Biology | Molecular Biology | C | B | WRONG | 1047 | 88.4 tok/s | 12.9s | - |
| 94 | `recZt4x514UQNnsgy` | Chemistry | Organic Chemistry | A | A | OK | 9406 | 79.2 tok/s | 119.5s | - |
| 95 | `reca44yABeO2fx7UB` | Chemistry | Organic Chemistry | B | D | WRONG | 21259 | 76.4 tok/s | 279.1s | - |
| 96 | `recaXdGn3FAIkxLGM` | Physics | Physics (general) | C | C | OK | 1242 | 109.9 tok/s | 12.0s | - |
| 97 | `recafnH3RRnMBXEb1` | Biology | Molecular Biology | B | B | OK | 345 | 66.3 tok/s | 6.3s | - |
| 98 | `recakFKZioXUuldcd` | Chemistry | Organic Chemistry | D | D | OK | 14137 | 75.8 tok/s | 187.3s | - |
| 99 | `recb2M22zaD3tL6Qc` | Chemistry | Chemistry (general) | A | A | OK | 2712 | 84.8 tok/s | 32.8s | - |
| 100 | `recb4cGsC6BJUCU3V` | Chemistry | Organic Chemistry | A | A | OK | 13718 | 69.3 tok/s | 198.7s | - |
| 101 | `reccOKzFNmyqeJ6ry` | Chemistry | Organic Chemistry | C | D | WRONG | 980 | 73.7 tok/s | 14.1s | - |
| 102 | `reccVFW11Elovnf8T` | Biology | Molecular Biology | C | C | OK | 8810 | 73.0 tok/s | 121.6s | - |
| 103 | `recclFbsjbaiVVnnV` | Chemistry | Organic Chemistry | D | C | WRONG | 7273 | 71.8 tok/s | 102.1s | - |
| 104 | `recdya6FuYraBU5Rh` | Physics | Physics (general) | D | D | OK | 499 | 81.9 tok/s | 6.8s | - |
| 105 | `receYQxnUBvxPcvbQ` | Physics | Astrophysics | C | C | OK | 2750 | 76.7 tok/s | 36.7s | - |
| 106 | `receo3UUzRvWCqyfA` | Chemistry | Organic Chemistry | B | B | OK | 835 | 77.0 tok/s | 11.7s | - |
| 107 | `recf6ayQmL1SxKbvW` | Biology | Molecular Biology | C | B | WRONG | 737 | 66.7 tok/s | 11.8s | - |
| 108 | `recgI6tUQ7RLJRWGx` | Physics | Quantum Mechanics | C | C | OK | 641 | 94.2 tok/s | 7.5s | - |
| 109 | `recgM7o1tcc7tP778` | Physics | Quantum Mechanics | D | D | OK | 3799 | 86.5 tok/s | 44.7s | - |
| 110 | `recgXxEgllSGEpELP` | Physics | Astrophysics | B | C | WRONG | 25088 | 76.2 tok/s | 330.2s | - |
| 111 | `rechKl68Uc6H7vU0N` | Chemistry | Organic Chemistry | C | C | OK | 5797 | 74.8 tok/s | 78.4s | - |
| 112 | `rechgQucGlrnt8KRV` | Physics | Quantum Mechanics | D | D | OK | 1735 | 101.4 tok/s | 17.9s | - |
| 113 | `rechtUKxC6G67H7Pr` | Chemistry | Chemistry (general) | A | A | OK | 792 | 86.6 tok/s | 10.1s | - |
| 114 | `recihePFulRgNKsIn` | Chemistry | Organic Chemistry | B | A | WRONG | 671 | 82.9 tok/s | 8.8s | - |
| 115 | `reciuppdQde4FGX1z` | Physics | Physics (general) | B | B | OK | 968 | 96.9 tok/s | 10.7s | - |
| 116 | `recjJ54TXc04enRkZ` | Chemistry | Organic Chemistry | C | A | WRONG | 49689 | 83.9 tok/s | 592.9s | YES |
| 117 | `recjgMJaMxz4ESDF2` | Chemistry | Organic Chemistry | C | C | OK | 568 | 79.7 tok/s | 8.0s | - |
| 118 | `reck1zKeCssmN82Ga` | Chemistry | Organic Chemistry | A | A | OK | 640 | 72.2 tok/s | 9.6s | - |
| 119 | `reck4G4xxv3YnpbtQ` | Chemistry | Organic Chemistry | D | B | WRONG | 29385 | 76.9 tok/s | 383.1s | - |
| 120 | `reckYqR92oJkqJXkE` | Physics | Physics (general) | D | D | OK | 579 | 91.8 tok/s | 7.1s | - |
| 121 | `reckl6PkaEMWM50yZ` | Chemistry | Organic Chemistry | A | A | OK | 16361 | 88.0 tok/s | 187.0s | - |
| 122 | `recl1UtgTVKishAq4` | Chemistry | Organic Chemistry | B | B | OK | 34096 | 71.3 tok/s | 478.8s | - |
| 123 | `recmI7EiLv72PxmYK` | Physics | Relativistic Mechanics | D | D | OK | 620 | 92.5 tok/s | 7.7s | - |
| 124 | `recmkvk6EFAmqyMxR` | Physics | Relativistic Mechanics | D | D | OK | 632 | 99.0 tok/s | 7.2s | - |
| 125 | `recmwwQJnx7ll7bqL` | Physics | Quantum Mechanics | D | D | OK | 403 | 92.5 tok/s | 5.1s | - |
| 126 | `recn3NhOhqAPLda16` | Chemistry | Organic Chemistry | D | D | OK | 1841 | 75.5 tok/s | 25.2s | - |
| 127 | `recnGEpF1srQpaqWq` | Chemistry | Organic Chemistry | B | B | OK | 7014 | 85.9 tok/s | 82.2s | - |
| 128 | `recnTTKdBzfuoZ7w7` | Biology | Molecular Biology | B | A | WRONG | 49339 | 97.5 tok/s | 508.2s | YES |
| 129 | `recnawZPumSCLMVgp` | Chemistry | Organic Chemistry | A | A | OK | 2974 | 78.4 tok/s | 39.1s | - |
| 130 | `recnjViFrqlZNL3fY` | Physics | Physics (general) | C | C | OK | 3086 | 69.1 tok/s | 45.5s | - |
| 131 | `reco8WSc71p8zAv4q` | Chemistry | Organic Chemistry | D | D | OK | 34971 | 71.6 tok/s | 489.4s | - |
| 132 | `recooG6bivTUJpDBz` | Chemistry | Chemistry (general) | C | C | OK | 1942 | 88.2 tok/s | 22.9s | - |
| 133 | `recoy9ZLBsc7HIRBy` | Chemistry | Chemistry (general) | C | C | OK | 2906 | 94.4 tok/s | 31.5s | - |
| 134 | `recpJmTOXx6T48nDJ` | Chemistry | Chemistry (general) | A | A | OK | 930 | 94.4 tok/s | 10.5s | - |
| 135 | `recpki12iG9RUGrz9` | Physics | High-energy particle physics | C | C | OK | 707 | 90.5 tok/s | 8.7s | - |
| 136 | `recqFDvYKKRmbnoUb` | Physics | Electromagnetism and Photonics | D | D | OK | 629 | 99.3 tok/s | 7.0s | - |
| 137 | `recqGD3fxPCI59vPQ` | Physics | High-energy particle physics | D | D | OK | 1116 | 83.5 tok/s | 14.1s | - |
| 138 | `recqLRu4BcJvlSANc` | Chemistry | Chemistry (general) | A | A | OK | 533 | 76.7 tok/s | 7.7s | - |
| 139 | `recr3VHM4zYf6dMFY` | Chemistry | Organic Chemistry | D | D | OK | 4577 | 74.8 tok/s | 62.0s | - |
| 140 | `recrHBEJJoDTV05JR` | Chemistry | Organic Chemistry | D | D | OK | 3772 | 73.6 tok/s | 52.1s | - |
| 141 | `recrNbtgTNoabJJi6` | Chemistry | Organic Chemistry | B | B | OK | 1083 | 77.7 tok/s | 14.5s | - |
| 142 | `recrs0kUo7Ua1xhKO` | Physics | Quantum Mechanics | B | B | OK | 436 | 102.4 tok/s | 4.9s | - |
| 143 | `recs3PLPUEMiqg4P8` | Chemistry | Organic Chemistry | D | D | OK | 3497 | 76.1 tok/s | 46.9s | - |
| 144 | `rect4iLrSfUwkNTno` | Physics | High-energy particle physics | B | B | OK | 519 | 104.9 tok/s | 5.6s | - |
| 145 | `rectXfsCM1dj4Kv2c` | Chemistry | Organic Chemistry | C | C | OK | 1121 | 93.0 tok/s | 12.6s | - |
| 146 | `rectlyG9pCAAuWhoB` | Chemistry | Organic Chemistry | A | A | OK | 49174 | 81.3 tok/s | 605.5s | YES |
| 147 | `recuYEkVjdVUwA3c0` | Physics | High-energy particle physics | B | B | OK | 446 | 99.3 tok/s | 5.1s | - |
| 148 | `recuyeuT5rQ6qDt8F` | Chemistry | Chemistry (general) | D | A | WRONG | 49658 | 78.1 tok/s | 636.1s | YES |
| 149 | `recv7GsQg3f0fvB1f` | Chemistry | Chemistry (general) | C | C | OK | 1206 | 69.2 tok/s | 18.3s | - |
| 150 | `recvZlMbpPz0yLDle` | Chemistry | Organic Chemistry | D | D | OK | 8893 | 74.6 tok/s | 120.0s | - |
| 151 | `recvlnu8BuLmXZhSX` | Physics | Quantum Mechanics | D | D | OK | 667 | 108.6 tok/s | 7.0s | - |
| 152 | `recw4rROcnHKNZhtK` | Biology | Molecular Biology | C | A | WRONG | 875 | 67.6 tok/s | 14.1s | - |
| 153 | `recxTy0x7M6T9ikc0` | Chemistry | Organic Chemistry | D | D | OK | 2311 | 83.8 tok/s | 28.9s | - |
| 154 | `recxsX66ktJ1Lwt4f` | Chemistry | Organic Chemistry | C | C | OK | 614 | 78.5 tok/s | 8.7s | - |
| 155 | `recyPffUDqC2k7ZZO` | Physics | Quantum Mechanics | D | D | OK | 541 | 97.2 tok/s | 6.5s | - |
| 156 | `recyl3usDqb7ruXJx` | Chemistry | Organic Chemistry | A | A | OK | 1564 | 79.1 tok/s | 20.7s | - |
| 157 | `recypVp2NmPlBKVTp` | Biology | Molecular Biology | B | B | OK | 333 | 68.2 tok/s | 5.7s | - |
| 158 | `reczQ4I0VpENdMtIj` | Biology | Genetics | B | A | WRONG | 778 | 70.4 tok/s | 11.7s | - |
| 159 | `reczUoM8JsxU6pYxr` | Physics | Astrophysics | B | B | OK | 3201 | 111.4 tok/s | 29.4s | - |
| 160 | `reczjcMtrB1YGS2fO` | Physics | Optics and Acoustics | A | A | OK | 563 | 96.4 tok/s | 6.5s | - |
| 161 | `reczzzihL7btBH7RO` | Physics | Relativistic Mechanics | D | B | WRONG | 1276 | 70.4 tok/s | 18.9s | - |
| 162 | `rec0VuKUjt1SZ7NYv` | Physics | Relativistic Mechanics | A | A | OK | 634 | 103.0 tok/s | 6.8s | - |
| 163 | `rec1oj2DveQWl9Rpw` | Chemistry | Chemistry (general) | A | A | OK | 1530 | 99.9 tok/s | 16.0s | - |
| 164 | `rec32C1ZEapBnCC0E` | Physics | Astrophysics | D | D | OK | 606 | 95.8 tok/s | 7.1s | - |
| 165 | `rec47oNPXudlTIk4y` | Chemistry | Chemistry (general) | A | D | WRONG | 20772 | 74.5 tok/s | 279.4s | - |
| 166 | `rec6sE2CRtD4drtHg` | Physics | High-energy particle physics | B | B | OK | 14676 | 70.3 tok/s | 210.2s | - |
| 167 | `rec9W28HgpEUeUN8k` | Physics | Quantum Mechanics | B | B | OK | 49717 | 85.6 tok/s | 582.0s | YES |
| 168 | `recAYkd96NNuNl1Ei` | Biology | Genetics | B | D | WRONG | 394 | 64.3 tok/s | 7.2s | - |
| 169 | `recBhnXrUyTJ6WHIR` | Physics | Quantum Mechanics | C | D | WRONG | 785 | 69.5 tok/s | 12.4s | - |
| 170 | `recE2ihVfqEK4R9d0` | Physics | Quantum Mechanics | C | C | OK | 2225 | 89.5 tok/s | 25.6s | - |
| 171 | `recGee5m84dg5FZkc` | Chemistry | Organic Chemistry | D | D | OK | 3668 | 72.6 tok/s | 51.4s | - |
| 172 | `recINGR1z01Fh1Z3A` | Physics | Physics (general) | B | B | OK | 617 | 91.3 tok/s | 7.6s | - |
| 173 | `recJpyGtGIsxulevT` | Physics | Quantum Mechanics | C | C | OK | 518 | 99.9 tok/s | 5.8s | - |
| 174 | `recLB0EkQ54bYVhnd` | Physics | Physics (general) | A | A | OK | 1731 | 104.4 tok/s | 17.4s | - |
| 175 | `recMicVBcqy1xM1jq` | Physics | Electromagnetism and Photonics | B | C | WRONG | 707 | 78.4 tok/s | 9.7s | - |
| 176 | `recPIzpnuYpB4yvmp` | Physics | Quantum Mechanics | B | B | OK | 1349 | 90.5 tok/s | 15.7s | - |
| 177 | `recRZjaElf8ft7xTq` | Physics | Physics (general) | C | C | OK | 1126 | 87.6 tok/s | 13.6s | - |
| 178 | `recReg13iV2HwJTaA` | Physics | High-energy particle physics | B | B | OK | 515 | 91.4 tok/s | 6.4s | - |
| 179 | `recRhwQwHijW0gCLo` | Physics | Quantum Mechanics | D | D | OK | 1695 | 97.5 tok/s | 18.2s | - |
| 180 | `recUc29lMDBEvurYo` | Physics | Physics (general) | B | B | OK | 16760 | 80.2 tok/s | 209.7s | - |
| 181 | `recVE8cUNHpHZIAvL` | Physics | Astrophysics | D | D | OK | 2407 | 76.4 tok/s | 32.4s | - |
| 182 | `recWXwn9v4IG9ZrM6` | Physics | Condensed Matter Physics | D | D | OK | 447 | 64.3 tok/s | 7.8s | - |
| 183 | `recXsYa3i2UhGF5fe` | Chemistry | Organic Chemistry | A | B | WRONG | 3077 | 67.6 tok/s | 46.2s | - |
| 184 | `recYCMJWH7IpcdqwE` | Chemistry | Organic Chemistry | A | A | OK | 9828 | 76.2 tok/s | 130.0s | - |
| 185 | `recatj4YXzbOaq3Ar` | Physics | Quantum Mechanics | C | C | OK | 415 | 97.8 tok/s | 5.1s | - |
| 186 | `recb80OwMgNnceA9t` | Chemistry | Organic Chemistry | B | B | OK | 49722 | 72.9 tok/s | 682.5s | YES |
| 187 | `reccVBrYdwsB84fGy` | Physics | Astrophysics | D | D | OK | 48421 | 64.3 tok/s | 754.1s | - |
| 188 | `recfTlTMjZBuOducT` | Physics | Physics (general) | A | A | OK | 2407 | 90.7 tok/s | 27.5s | - |
| 189 | `recgC4GJ8wUemlUQD` | Physics | High-energy particle physics | D | D | OK | 447 | 60.6 tok/s | 8.2s | - |
| 190 | `recixxJmdux0d8LZQ` | Chemistry | Organic Chemistry | B | B | OK | 502 | 68.9 tok/s | 8.5s | - |
| 191 | `reckEnrOPFT9Ru7tW` | Chemistry | Organic Chemistry | C | C | OK | 5451 | 58.8 tok/s | 93.8s | - |
| 192 | `recoiTJPGUmzAkief` | Physics | Electromagnetism and Photonics | D | D | OK | 720 | 65.2 tok/s | 12.0s | - |
| 193 | `recwW1A85nfyQpReG` | Physics | Astrophysics | A | A | OK | 889 | 68.1 tok/s | 13.7s | - |
| 194 | `recwlwlcPvXVNPmvl` | Physics | Physics (general) | D | D | OK | 489 | 78.5 tok/s | 7.0s | - |
| 195 | `recyrk6XBVwugG5u8` | Physics | Astrophysics | D | D | OK | 1119 | 82.4 tok/s | 14.4s | - |
| 196 | `recywRj5a8EEjj2Ib` | Physics | Physics (general) | C | C | OK | 512 | 95.0 tok/s | 6.1s | - |
| 197 | `recz3MfYHPRhsEQkW` | Chemistry | Organic Chemistry | C | C | OK | 959 | 74.7 tok/s | 13.7s | - |
| 198 | `reczkBiPPNrNN49Hp` | Chemistry | Chemistry (general) | D | D | OK | 584 | 92.6 tok/s | 7.1s | - |
