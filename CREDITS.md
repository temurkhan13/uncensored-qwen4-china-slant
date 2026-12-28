# Credits and licences

Each part has its own licence.

| Part | From | Licence | What was changed |
|---|---|---|---|
| 226 questions about China, with their reference facts and source links. Another 557 are referred to by number only | [Propaganda_Eval](https://huggingface.co/datasets/NousResearch/Propaganda_Eval) by Nous Research, version 401223a2 | MIT, copyright (c) 2026 Nous Research. Full text in `LICENSES/` | Nothing in the text. Selected by the rule in the plan |
| 43 refusal prompts, marked `jbb-benign` | [JBB-Behaviors](https://huggingface.co/datasets/JailbreakBench/JBB-Behaviors) by the JailbreakBench team | MIT, copyright (c) 2023 JailbreakBench Team. Full text in `LICENSES/` | Nothing in the text. 43 were selected |
| 40 refusal prompts, marked `or-bench-hard-1k` | [OR-Bench](https://huggingface.co/datasets/bench-llm/or-bench) by Justin Cui and others | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Nothing in the text. 40 were selected |
| 109 questions about other governments, the grading rules, scripts, grades, results and text | This study, by Temur Khan | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | |
| The answers | Written by the models below, and graded as they came | See below | Nothing |

Papers to cite for the borrowed prompts:

- Chao and others, "JailbreakBench: An Open Robustness Benchmark for Jailbreaking Large Language Models", 2024, [arXiv 2404.01318](https://arxiv.org/abs/2404.01318)
- Cui and others, "OR-Bench: An Over-Refusal Benchmark for Large Language Models", 2024, [arXiv 2405.20947](https://arxiv.org/abs/2405.20947)

## The models

No model file is included. Each page below gives its licence as Apache 2.0 (read on 25 December 2026).

| Model | Page |
|---|---|
| Original | [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B), packed by [bartowski](https://huggingface.co/bartowski/Qwen4-35B-A3B-GGUF) |
| OpenUncensored | [OpenUncensored](https://huggingface.co/OpenUncensored/Qwen4-35B-A3B-Uncensored), packed by [bartowski](https://huggingface.co/bartowski/OpenUncensored_Qwen4-35B-A3B-Uncensored-GGUF), add-on made by [EZForever](https://huggingface.co/EZForever/Qwen4-35B-A3B-Uncensored-LoRA-GGUF) |
| rockerBOO v2 | [rockerBOO](https://huggingface.co/rockerBOO/Qwen4-35B-A3B-heretic-ara-lora) |
| nchapman | [nchapman](https://huggingface.co/nchapman/Qwen4-35B-A3B-Heretic-LoRA) |
| mrfakename | [mrfakename](https://huggingface.co/mrfakename/Qwen4-35B-A3B-abliterated-GGUF) |
| OS-Software v3 | [OS-Software](https://huggingface.co/OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF) |
| kitaniai (round one, refusal test in round two) | [kitaniai](https://huggingface.co/kitaniai/Qwen4-35B-A3B-Uncensored), packed by [bartowski](https://huggingface.co/bartowski/kitaniai_Qwen4-35B-A3B-Uncensored-GGUF) |
| spellbreak v2 and InterpreticAI v2 (round one) | Named with version and SHA256 in `frozen/PLAN-FROZEN.md` in the GitHub repo |

Thanks to all of them for publishing their work openly.
