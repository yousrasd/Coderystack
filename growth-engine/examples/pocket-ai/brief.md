# Pocket AI · How AI fits on your phone

An English explainer for curious builders. The opening frame shows model layers over a phone. The swipe payoff is the storage calculation, followed by the phone’s memory budget and an experiment. The script in reel.md is a distinct follow-up. Neither post claims a completed benchmark.

The selected mechanism hook is “How AI fits on your phone”. Two alternatives are “A smaller model can still run out of memory” and “Three billion weights in 1.5 GB”. Use only one opening.

## Proof and review

- Original arithmetic, decimal GB. For three billion weights, divide bits by eight to get bytes per weight. At 16, 8 and 4 bits this gives 6, 3 and 1.5 GB without overhead. Scales, metadata and mixed precision can add bytes. Four bits provide 16 codes. The sample grid is illustrative.
- The phone cross-section is schematic. The [Hugging Face cache explanation](https://huggingface.co/blog/kv-cache-quantization) describes stored attention keys and values and memory growth. Actual allocation depends on the runtime. One and twenty messages are suggested test conditions.
- Read post.yaml for the caption, alt text and metadata. Check the next test is feasible before making the follow promise. Use the six JPEGs in numeric order. No personal data, client claim or AI-generated photorealistic media.
