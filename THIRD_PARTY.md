# License scope and third-party materials

The [Apache License 2.0](LICENSE) covers the original Whitescroll code, including `src/`, `web/`, `run.cmd` and the icons in `web/icons.js`. It also covers the original documentation text, vector illustrations, layouts and lesson templates in the four JSON files under `caches/resources/`.

The switch to Apache-2.0 takes effect upon approval by the relevant rights holders and merge into `main`. Earlier distributions retain the terms supplied with them.

When redistributing, follow Section 4 of the [license](LICENSE). Include a copy of the license, mark modified files, and preserve applicable attribution notices, including those in [NOTICE](NOTICE). The static demo and both single-file builds embed the license and notice in the generated HTML.

## Materials outside this grant

- The [Whitescroll trailer](docs/whitescroll-trailer.mp4) and its silent previews ([original](docs/whitescroll-trailer.gif), [README](docs/preview/film.gif)) are separate promotional media. The trailer includes recorded AI replies, music and added sound effects. See the [trailer notes](docs/demo.md#whitescroll-trailer) and ask the rights holder before reusing the media.
- The [AI lesson recording](docs/ai-lesson.mp4) and its [silent preview](docs/ai-lesson.gif) feature a Codex-generated circuit lesson and answer. The recording uses Kokoro speech and added click sounds. The [offline walkthrough](docs/whitescroll.mp4) and [offline animation](docs/whitescroll.gif) show the two rule-based lessons. These four files are separate promotional media. See the [capture notes](docs/demo.md) and ask the rights holder before reusing the media.
- The demo's first screen includes Latin and Greek subsets of [Literata](https://github.com/googlefonts/literata) and [Inter](https://github.com/rsms/inter) in `web/demo/fonts/`. Both use the SIL Open Font License 1.1. Keep the included [license and copyright notices](web/demo/fonts/OFL.txt) with the font files.
- Screenshots and recordings, including `preview.png`, `docs/preview/sentence.gif`, `web/demo/start-card.png`, `docs/ramp.png` and `docs/ramp.mp4`, are separate media. The [recording notes](docs/ramp.md) describe the tutor and synthesized speech. Ask the rights holder before reusing the media.
- Model outputs, user content and separately supplied images, including any volcanic islands PNG under `caches/resources/krea2/`, can have their own authors and terms. Exporting a class does not change those rights. For local Krea 2 outputs, check the [downloaded model agreement](https://www.krea.ai/krea-2-licensing) and the terms that applied at generation time.
- The [Linglib submodule](https://github.com/LING-6150/linglib/tree/fc1e3106bd66ec8de9e6e0c71b6d2665c9ea377f) is a separate project. Consult its terms at the revision used by your build.
- [Qwen](https://huggingface.co/Qwen), [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), [llama.cpp](https://github.com/ggml-org/llama.cpp), [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) and other optional tools, voices and weights are obtained separately. Check each version and any bundled data before repackaging them. Hosted services have their own terms.

The [engineering notes](RESEARCH.md) credit design references. Preserve applicable upstream notices when incorporating third-party code or assets.
