# License scope and third-party materials

The [MIT + No Capture License (MITNC-1.1)](LICENSE) covers the original Whitescroll code, including `src/`, `web/`, `run.cmd` and the icons in `web/icons.js`. It also covers the original documentation text, vector illustrations, layouts and lesson templates in the four JSON files under `caches/resources/`.

Keep the full license, copyright notice, SPDX identifier and any linked attribution or rights-management identifiers with every copy or substantial portion of the work. Section 2 defines the exclusions. All three demo builders embed the full license in the generated HTML.

## Materials outside this grant

- The [Whitescroll trailer](docs/whitescroll-trailer.mp4) and its [silent preview](docs/whitescroll-trailer.gif) are separate promotional media. The trailer includes recorded AI replies, music and added sound effects. See the [trailer notes](docs/demo.md#whitescroll-trailer) and ask the rights holder before reusing the media.
- The [AI lesson recording](docs/ai-lesson.mp4) and its [silent preview](docs/ai-lesson.gif) feature a Codex-generated circuit lesson and answer. The recording uses Kokoro speech and added click sounds. The [offline walkthrough](docs/whitescroll.mp4) and [offline animation](docs/whitescroll.gif) show the two rule-based lessons. These four files are separate promotional media. See the [capture notes](docs/demo.md) and ask the rights holder before reusing the media.
- The demo's first screen includes Latin and Greek subsets of [Literata](https://github.com/googlefonts/literata) and [Inter](https://github.com/rsms/inter) in `web/demo/fonts/`. Both use the SIL Open Font License 1.1. Keep the included [license and copyright notices](web/demo/fonts/OFL.txt) with the font files.
- Screenshots and recordings, including `preview.png`, `docs/preview/sentence.gif`, `web/demo/start-card.png`, `docs/ramp.png` and `docs/ramp.mp4`, are separate media. The [recording notes](docs/ramp.md) describe the tutor and synthesized speech. Ask the rights holder before reusing the media.
- Model outputs, user content and separately supplied images, including any volcanic islands PNG under `caches/resources/krea2/`, can have their own authors and terms. Exporting a class does not change those rights. For local Krea 2 outputs, check the [downloaded model agreement](https://www.krea.ai/krea-2-licensing) and the terms that applied at generation time.
- [Qwen](https://huggingface.co/Qwen), [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), [llama.cpp](https://github.com/ggml-org/llama.cpp), [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) and other optional tools, voices and weights are obtained separately. Check each version and any bundled data before repackaging them. Hosted services have their own terms.

The [engineering notes](RESEARCH.md) credit design references. Preserve applicable upstream notices when incorporating third-party code or assets.
