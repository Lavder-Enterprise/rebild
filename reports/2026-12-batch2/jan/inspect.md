# Jan.app

|  |  |
|---|---|
| Input | jan/Jan_0.8.8_universal.dmg (dmg) |
| Bundle | Jan.app jan.ai.app |
| Version | 0.8.8 (0.8.8) |
| Minimum macOS | 10.13 |
| Architectures | x86_64 arm64 |
| Signature | Developer ID Application: JAN AI PTE. LTD. (F8AH6NHVY5) |
| Hardened runtime / flags | runtime |
| Signing timestamp | 27 Oct 2026 at 02:32:24 |
| Notarization ticket stapled | yes |
| Build path roots in the main binary | none |
| Disk image signature | Developer ID Application: JAN AI PTE. LTD. (F8AH6NHVY5) |
| Disk image contents | .VolumeIcon.icns, Applications@ -> /Applications, Jan.app/ |
| codesign --verify --deep --strict | valid |
| spctl --assess | accepted, source=Notarized Developer ID |
| stapler validate | ticket valid |
| CDHash (x86_64) | 05c71ad2dc06fc8ea545439911b05e845a4f0a6c |
| CDHash (arm64) | de99f1e7393247ab02044a109216142227e74dd8 |

- x86_64: UUID 1144C0AD-B890-310E-BF21-E4A9C1BF1AFF, minos None, sdk None, 
- arm64: UUID A178CF2A-A5DF-3E8A-AB55-3737568179D9, minos 11.0, sdk 26.2, ld 1230.1

Built with Rust: compiler commit 88d9e12ae178fab0fb5cc050a94da85685d449ea (compare with `rustc --version --verbose`).

## Nested code

| Path | Kind | Architectures |
|---|---|---|
| Contents/Resources/resources/bin/mlx-swift_Cmlx.bundle | bundle |  |
| Contents/MacOS/Jan-Desktop | mach-o | x86_64 arm64 |
| Contents/MacOS/bun | mach-o | arm64 |
| Contents/MacOS/uv | mach-o | arm64 |
| Contents/Resources/resources/bin/jan-llama-worker | mach-o | arm64 |
| Contents/Resources/resources/bin/libggml-base.0.27.0.dylib | mach-o | arm64 |
| Contents/Resources/resources/bin/libggml-base.0.dylib | mach-o | arm64 |
| Contents/Resources/resources/bin/libggml-base.dylib | mach-o | arm64 |
| Contents/Resources/resources/bin/libggml-blas.so | mach-o | arm64 |
| Contents/Resources/resources/bin/libggml-cpu-apple_m1.so | mach-o | arm64 |
| Contents/Resources/resources/bin/libggml-cpu-apple_m2_m3.so | mach-o | arm64 |
| Contents/Resources/resources/bin/libggml-cpu-apple_m4.so | mach-o | arm64 |
| Contents/Resources/resources/bin/libggml-metal.so | mach-o | arm64 |
| Contents/Resources/resources/bin/libggml.0.27.0.dylib | mach-o | arm64 |
| Contents/Resources/resources/bin/libggml.0.dylib | mach-o | arm64 |
| Contents/Resources/resources/bin/libggml.dylib | mach-o | arm64 |
| Contents/Resources/resources/bin/mlx-server | mach-o | arm64 |

## What it is allowed to do

| Executable | Entitlement | Value | Meaning |
|---|---|---|---|
| Contents/MacOS/Jan-Desktop | com.apple.security.cs.allow-jit | True | generate code at run time (JIT) |
| Contents/MacOS/bun | com.apple.security.cs.allow-jit | True | generate code at run time (JIT) |
| Contents/MacOS/uv | com.apple.security.cs.allow-jit | True | generate code at run time (JIT) |

| Asks for | Key | Text shown to the user |
|---|---|---|
| devices on the local network | NSLocalNetworkUsageDescription | Jan connects to model servers on your local network. |

## What it installs to run in the background

Nothing.

## System frameworks

28 public, 0 private.
Among them: AVFAudio (audio input and output), AVFoundation (camera, microphone and media).

## Hosts it names

ai-gateway.vercel.sh (1), ai-sdk.dev (1), ai.google.dev (1), aihubmix.com (1), aiplatform.googleapis.com (1), aistudio.google.com (1), api.anthropic.com (1), api.atlascloud.ai (1), api.cohere.ai (1), api.cohere.com (1), api.deepseek.com (1), api.exa.ai (1), api.fireworks.ai (1), api.github.com (2), api.groq.com (1), api.mimo.com (1), api.minimax.io (1), api.mistral.ai (1), api.moonshot.ai (1), api.moonshot.cn (1), api.openai.com (1), api.osv.dev (1), api.studio.nebius.ai (1), api.tavily.com (1), api.together.xyz (1), api.x.ai (1), api.you.com (1), api.z.ai (1), app.posthog.com (1), apps-nightly.jan.ai (1), apps.jan.ai (1), arxiv.org (1), asset.localhost (1), auth.docker.io (1), build.nvidia.com (1), bun.com (1), bun.report (1), bun.sh (1), cdn.jsdelivr.net (1), certs.apple.com (17), chevrotain.io (1), chromewebstore.google.com (1), console.anthropic.com (1), console.groq.com (1), console.mistral.ai (1), console.x.ai (1), crl.certigna.fr (2), crl.d-trust.net (2), crl.dhimyotis.com (2), dashscope-intl.aliyuncs.com (1), dashscope.aliyuncs.com (1), debug.bun.sh (1), developer.android.com (1), developer.apple.com (2), developer.nvidia.com (1), discord.com (1), discord.gg (1), docs.anthropic.com (1), docs.cloud.google.com (1), docs.mistral.ai (1), docs.oasis-open.org (2), docs.oracle.com (1), docs.python.org (1), docs.rs (2), docs.x.ai (1), docs.z.ai (1), download.pytorch.org (1), downloads.python.org (1), en.wikipedia.org (2), engelschall.com (1), eslint.org (1), eu-assets.i.posthog.com (1), eu.i.posthog.com (1), example.com (1), fb.me (1), feross.org (1), fishshell.com (1), fonts.gstatic.com (1), generativelanguage.googleapis.com (1), ggml.ai (1), gist.github.com (1), github.com (9), google.aip.dev (1), html.spec.whatwg.org (1), huggingface.co (3), iamcredentials.googleapis.com (1), instagram.com (1), integrate.api.nvidia.com (1), ipc.localhost (1), jan.ai (1), jquery.org (1), langium.org (1), login.microsoftonline.com (1), mathiasbynens.github.io (1), mcp.exa.ai (1), mcp.so (1), menlo.ai (1), ml-explore.github.io (1), models.github.ai (1), nextjs.org (1), no.url.provided.localfileuritransport (1), nodejs.org (1), npm.jsr.io (1), npm.pkg.github.com (1), npmjs.org (1), oai.azure.com (1), oauth2.googleapis.com (1), ollama.com (1), open.bigmodel.cn (1), opencode.ai (1), openrouter.ai (1), org.ngc.nvidia.com (1), osv.dev (1), oxc.rs (1), packaging.python.org (1), peps.python.org (1), platform.minimax.io (1), platform.openai.com (1), portal.sso (1), posthog.com (1), proxy.example.com (1), proxy.exemple.com (1), pyodide.org (1), pypi.org (1), qianfan.baidubce.com (1), radix-ui.com (1), raw.githubusercontent.com (2), react.dev (2), reactjs.org (2), redux.js.org (1), refspecs.linuxfoundation.org (1), registry-1.docker.io (1), registry.npmjs.org (1), registry.yarnpkg.com (1), releases.astral.shuv (1), router.huggingface.co (2), s3.amazonaws.com (1), searx.example.com (1), sentry.io (1), soundcloud.com (1), sourceware.org (1), spdx.org (1), spec.openapis.org (1), stackoverflow.com (1), static.docs.arm.com (1), storage.azure.com (1), swagger.io (1), tailwindcss.com (1), tanstack.com (1), tldrlegal.com (1), twitter.com (1), ui.shadcn.com (1), upload.pypi.org (1), us.i.posthog.com (1), us.posthog.com (1), validator.swagger.io (1), variants-schema.wheelnext.dev (1), vercel.com (1), vladimirgorej.com (1), vulkan.lunarg.com (1), www.accv.es (2), www.bealto.com (1), www.cert.fnmt.es (2), www.css (1), www.d-trust.net (2), www.facebook.com (1), www.firmaprofesional.com (2), www.google.com (1), www.googleapis.com (1), www.hortcut (1), www.ibm.com (1), www.icon (1), www.interpretation (1), www.jan.ai (1), www.johndcook.com (1), www.language (1), www.menlo.ai (1), www.opencompute.org (1), www.python.org (1), www.recent (1), www.rfc-editor.org (2), www.studiofeixen.ch (1), www.style (1), www.tiktok.com (1), www.wencodeuricomponent (1), www.world (1), www.years (1), wwww.certigna.fr (2), yandex.com (1), ydc-index.io (1), your-resource-name.openai.azure.com (1)

The number is how many files contain the name. A name in a file is not proof that the app connects to it.

## AI components

ML libraries: MLX, ggml.

| Names the service | Provider | In files |
|---|---|---|
| ai-gateway.vercel.sh | Vercel AI Gateway | Contents/MacOS/Jan-Desktop |
| aihubmix.com | AIHubMix | Contents/MacOS/Jan-Desktop |
| aiplatform.googleapis.com | Google Vertex AI | Contents/MacOS/Jan-Desktop |
| api.anthropic.com | Anthropic | Contents/MacOS/Jan-Desktop |
| api.atlascloud.ai | Atlas Cloud | Contents/MacOS/Jan-Desktop |
| api.cohere.ai | Cohere | Contents/MacOS/Jan-Desktop |
| api.cohere.com | Cohere | Contents/MacOS/Jan-Desktop |
| api.deepseek.com | DeepSeek | Contents/MacOS/Jan-Desktop |
| api.fireworks.ai | Fireworks AI | Contents/MacOS/Jan-Desktop |
| api.groq.com | Groq | Contents/MacOS/Jan-Desktop |
| api.minimax.io | MiniMax | Contents/MacOS/Jan-Desktop |
| api.mistral.ai | Mistral | Contents/MacOS/Jan-Desktop |
| api.moonshot.ai | Moonshot AI | Contents/MacOS/Jan-Desktop |
| api.moonshot.cn | Moonshot AI | Contents/MacOS/Jan-Desktop |
| api.openai.com | OpenAI | Contents/MacOS/Jan-Desktop |
| api.studio.nebius.ai | Nebius AI Studio | Contents/MacOS/Jan-Desktop |
| api.together.xyz | Together | Contents/MacOS/Jan-Desktop |
| api.x.ai | xAI | Contents/MacOS/Jan-Desktop |
| api.z.ai | Z.ai | Contents/MacOS/Jan-Desktop |
| bedrock-runtime | Amazon Bedrock | Contents/MacOS/Jan-Desktop |
| dashscope-intl.aliyuncs.com | Alibaba Cloud Model Studio | Contents/MacOS/Jan-Desktop |
| dashscope.aliyuncs.com | Alibaba Cloud Model Studio | Contents/MacOS/Jan-Desktop |
| generativelanguage.googleapis.com | Google Gemini | Contents/MacOS/Jan-Desktop |
| huggingface.co | Hugging Face (models are downloaded from here) | Contents/MacOS/Jan-Desktop, Contents/MacOS/uv, Contents/Resources/resources/bin/jan-llama-worker, Contents/Resources/resources/bin/mlx-server |
| integrate.api.nvidia.com | NVIDIA NIM | Contents/MacOS/Jan-Desktop |
| localhost:11434 | Ollama on this computer | Contents/MacOS/Jan-Desktop |
| models.github.ai | GitHub Models | Contents/MacOS/Jan-Desktop |
| open.bigmodel.cn | Zhipu AI | Contents/MacOS/Jan-Desktop |
| openai.azure.com | Azure OpenAI | Contents/MacOS/Jan-Desktop |
| openrouter.ai | OpenRouter | Contents/MacOS/Jan-Desktop |
| qianfan.baidubce.com | Baidu Qianfan | Contents/MacOS/Jan-Desktop |
| router.huggingface.co | Hugging Face Inference | Contents/MacOS/Jan-Desktop, Contents/Resources/resources/bin/mlx-server |
