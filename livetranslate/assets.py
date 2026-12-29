"""Pinned model and runtime asset metadata."""

from dataclasses import dataclass
import re

# A: minimum supported, B: recommend an update below this, C: pinned download.
MIN_LLAMA_BUILD = 12977
RECOMMENDED_LLAMA_BUILD = 13368
LLAMA_BUILD = 13368
MIN_CRISPASR_VERSION = (0, 8, 61)
RECOMMENDED_CRISPASR_VERSION = (0, 8, 61)
CRISPASR_VERSION = (0, 8, 61)


def version_level(version, minimum, recommended):
    if version < minimum:
        return "old"
    return "update" if version < recommended else "ok"


ASR_DEFAULT = "cohere-transcribe-2"
NANO_ASR_MODEL = "cohere-transcribe-2-nano"
HAAS_ASR_MODEL = "haas-ja-v1.5"
VAD_DEFAULT = "silero+euphon"

# Update tags together with the corresponding package sizes and SHA-256 values.
LLAMA_TAG = f"b{LLAMA_BUILD}"
LLAMA_BASE = "https://github.com/ggml-org/llama.cpp/releases"
LLAMA_RELEASE_URL = f"{LLAMA_BASE}/tag/{LLAMA_TAG}"
LLAMA_EXECUTABLE = "llama.exe"


@dataclass(frozen=True)
class Asset:
    filename: str
    url: str
    size: str
    sha256: str
    runtime_executable: str | None = None

    def __post_init__(self):
        if not re.fullmatch(r"[a-f0-9]{64}", self.sha256):
            raise ValueError(f"Invalid SHA-256 for {self.filename}")


def model_asset(filename, repo, size, *, revision, sha256):
    """Pair an immutable Hugging Face revision with the file's Git LFS SHA-256."""
    url = f"https://huggingface.co/{repo}/resolve/{revision}/{filename}?download=true"
    return Asset(filename, url, size, sha256)


LLAMA_PACKAGES = tuple(
    Asset(
        f"llama-{LLAMA_TAG}-bin-win-{variant}.zip",
        f"{LLAMA_BASE}/download/{LLAMA_TAG}/llama-{LLAMA_TAG}-bin-win-{variant}.zip",
        size,
        sha256,
        runtime_executable=LLAMA_EXECUTABLE,
    )
    for variant, size, sha256 in (
        ("cuda-13.5-x64", "219 MB", "587ec596e095bfdfa796197e47a8cd7116e580bf654d853f46fa5dd6e4efe70e"),
        ("cuda-12.4-x64", "371 MB", "3295675782a69300436556f588fc56c3bd09200c6c9a259aca1114c0bcd56654"),
        ("vulkan-x64", "29.3 MB", "77549767d85ad0fa04d8c5823394baad7b24ee032e2f444b065c65d51e125a07"),
        ("cpu-x64", "26.2 MB", "6ddc1b22f4d41c191097cb1474e6ccc64d76f006c2b178cb04c61e64cddc103f"),
        ("cpu-arm64", "14.6 MB", "657c75770f99e64ad1be8714244af0889e68fa77cb12fc080867e497286c7598"),
        ("cuda-13.5-arm64", "207 MB", "f3c6af15f4eedbeeb960a9c926150a4ef8585be1f25088a3e18315959ecfa53c"),
        ("opencl-adreno-arm64", "15.7 MB", "b49cd8d7382f16c5988591381cb482ed8b04e169b51ce5e25052bd036c607629"),
        ("openvino-2026.5.1-x64", "105 MB", "4ba0fd83d7ba6467a6b99bca5d82e3dbd76eee28f20ae0471cd825f2d1901805"),
        ("rocm-10.0-x64", "425 MB", "9c3ccbb938e3bb9eee8028ca7f5ab635448741ba2a3c0d230cf59dce91a65dcc"),
        ("sycl-x64", "170 MB", "2a6bb583b1aad28df72e6b4dbc4984c7d680685ae02a04103f7d10d91db19bf4"),
        ("vulkan-arm64", "18 MB", "2ec662c8493b390b331fd7ac5162a7841f8c41555422f30767326817c0947400"),
    )
)


PLAMO_MODEL = "plamo-3-translate-2b-Q4_K_M.gguf"
PLAMO_08B_MODEL = "plamo-3-translate-0.8b-Q4_K_M.gguf"
PLAMO_8B_MODEL = "plamo-3-translate-8b-Q4_K_M.gguf"
PLAMO_MODELS = frozenset((PLAMO_MODEL, PLAMO_08B_MODEL, PLAMO_8B_MODEL))
HYMT_18B_MODELS = ("Hy-MT3-1.8B-Q8_0.gguf", "Hy-MT3-1.8B-Q4_K_M.gguf")
HYMT_7B_MODELS = ("Hy-MT3-7B-Q8_0.gguf", "Hy-MT3-7B-Q4_K_M.gguf")
MODEL_ASSETS = {
    asset.filename: asset for asset in (
        model_asset(
            PLAMO_MODEL, "pfnet/plamo-3-translate-2b-GGUF", "1.81 GB",
            revision="784723518cc5a92bdca184a79b4b9934c9543b2d",
            sha256="1ffd9073afcc70e35ccc942428aa2b73d7aa2b9ea779bf504b775369e0276c13",
        ),
        model_asset(
            PLAMO_08B_MODEL, "pfnet/plamo-3-translate-0.8b-GGUF", "573 MB",
            revision="437115d67f543bcf630eac1cdc0735f8cdee4b2e",
            sha256="70891ec70dc7ab4205745a38307867c2881b99239f20327927633abfe4bc9ec6",
        ),
        model_asset(
            PLAMO_8B_MODEL, "pfnet/plamo-3-translate-8b-GGUF", "5.28 GB",
            revision="ac627e5679d01c716bddea731fa310a1b57f1d43",
            sha256="94e5d3f91b421f7c8900ddaac27b11a19f7441426c954bbb25a2fd60a1640187",
        ),
        model_asset(
            HYMT_18B_MODELS[0], "tencent/Hy-MT3-1.8B-GGUF", "1.91 GB",
            revision="02969629feae5b30a9c084179517a5de188f8862",
            sha256="03e246991a57d31fe01ac203331e032eabd327ffd0098e570411b811f6119af8",
        ),
        model_asset(
            HYMT_18B_MODELS[1], "tencent/Hy-MT3-1.8B-GGUF", "1.35 GB",
            revision="02969629feae5b30a9c084179517a5de188f8862",
            sha256="bae6e591103654ff43ef0de7d1492f6e6df1f955505f6bb2cc52e86fc399a942",
        ),
        model_asset(
            HYMT_7B_MODELS[0], "tencent/Hy-MT3-7B-GGUF", "8.73 GB",
            revision="4447cb3fa166b0a9b7219fe942a7fa979ac46423",
            sha256="f116ef733c802630375183ba5f6c8f92506f2d354ed708f5b2b9efb7cf621849",
        ),
        model_asset(
            HYMT_7B_MODELS[1], "tencent/Hy-MT3-7B-GGUF", "5.15 GB",
            revision="4447cb3fa166b0a9b7219fe942a7fa979ac46423",
            sha256="e08a5098918c6615e1a84fbe714637237bfdc832e17761bdde4bb65878eb17c9",
        ),
    )
}

CRISPASR_EXECUTABLE = "crispasr.exe"
# Required by the desktop Haas v1.5 and dual-VAD integration (see README).
CRISPASR_FEATURE_VERSION = (0, 8, 62)
CRISPASR_TAG = "v" + ".".join(map(str, CRISPASR_VERSION))
CRISPASR_BASE = "https://github.com/CrispStrobe/CrispASR/releases"
CRISPASR_RELEASE_URL = f"{CRISPASR_BASE}/tag/{CRISPASR_TAG}"
CRISPASR_DOWNLOAD_URL = f"{CRISPASR_BASE}/download/{CRISPASR_TAG}"
CRISPASR_PACKAGES = tuple(
    Asset(filename, f"{CRISPASR_DOWNLOAD_URL}/{filename}", size, sha256,
          runtime_executable="crispasr.dll" if filename.endswith(".tar.gz") else CRISPASR_EXECUTABLE)
    for filename, size, sha256 in (
        ("crispasr-windows-x86_64-cuda13.zip", "587 MB", "3de98a08ba70cc2f4ff89faba7c421eda56b12bd042307db2f2483b4cd316009"),
        ("libcrispasr-windows-x86_64-cuda.tar.gz", "1.04 GB", "efffe428d98c290e8883c8ab164d810645530b1c8c43f6f84d4d4eb1484cfb14"),
        ("libcrispasr-windows-x86_64-cuda126.tar.gz", "1.06 GB", "77a5ae548add7baddf44393896db06fe363904e77a01ad7e36a96b5ab8de038c"),
        ("crispasr-windows-x86_64-cuda13-non-cuda.zip", "205 MB", "27aa124af1b98b88d26c113f613f3408b928c3d7b34d874a304303375c5532e1"),
        ("libcrispasr-windows-x86_64-cuda-non-cuda.tar.gz", "510 MB", "c581b0b02af462df06c28ef5c88456b9c17498c8847973d253b580f919a2357f"),
        ("libcrispasr-windows-x86_64-cuda126-non-cuda.tar.gz", "668 MB", "bf5fba4ea3108ba9cff286b1cf296cfda0c1f49e83d155d710047ca45d787d1f"),
        ("libcrispasr-windows-x86_64-vulkan.tar.gz", "89 MB", "da9dfa682e1163e706c651044d3c4651f2d1c4295ceba93062f71529f4dd20c1"),
        ("libcrispasr-windows-x86_64.tar.gz", "62.5 MB", "e68fa09c3864bc9a005b39748c43139d2866a27ff29eb66b2af56b9d5c38e1ff"),
        ("libcrispasr-windows-x86_64-cpu-legacy.tar.gz", "62.3 MB", "2fcdbd49c81b7b7336c8665ec547e25c56f03130f89683db10bdc28ce2b8ec6f"),
    )
)

CRISPASR_CUDA = tuple(
    Asset(name, f"{CRISPASR_DOWNLOAD_URL}/{name}", size, digest,
          "cudart64_12.dll" if name.endswith(".zip") else None)
    for name, size, digest in (
        ("cublas64_13.dll", "48 MB", "5d083083cdd613577496791dd96d00fe3a78c955684b53ca46a8ffa3e0b1e170"),
        ("cublasLt64_13.dll", "456 MB", "e1c26671801ecd435baf97c6e9cfe28196cf55005c2039356b48030b09ce5dd5"),
        ("cudart64_13.dll", "460 KB", "58c509047f9dd1879cf82c6d5375a95c02c7bd295ae6c8362c745c936e2afc31"),
        ("cuda-runtime.zip", "553 MB", "0149a1f76c585d73c702bd401b7b91824240c85eb75c5f6587bbda67149fa7d6"),
        ("cuda126-runtime.zip", "419 MB", "d2911f5741af1858aa274334a8ac6714e3b72cbcc117ce80007c3579170e656d"),
    )
)
LLAMA_CUDA = tuple(
    Asset(name, f"{LLAMA_BASE}/download/{LLAMA_TAG}/{name}", size, digest,
          "cudart64_13.dll" if "13.5" in name else "cudart64_12.dll")
    for name, size, digest in (
        ("cudart-llama-bin-win-cuda-13.5-x64.zip", "407 MB", "c2bf4cc202bfbaaa7a0b75f5082457c3811326947bb216059b72839d844e9cba"),
        ("cudart-llama-bin-win-cuda-12.4-x64.zip", "373 MB", "8c79a9b226de4b3cacfd1f83d24f962d0773be79f1e7b75c6af4ded7e32ae1d6"),
        ("cudart-llama-bin-win-cuda-13.5-arm64.zip", "266 MB", "f89e7b2457f627d052dd99f42205ddfd01964454809754cdc649cffc74320dca"),
    )
)

ASR_MODELS = {
    ASR_DEFAULT: model_asset(
        "cohere-transcribe-2-q8_0.gguf", "cstr/cohere-transcribe-2.0-GGUF", "2.31 GB",
        revision="22225efed010d41d55c7b6e188111088fab07be4",
        sha256="4f9e7fa9b5af1f4f993d6984f2218ffa38502a8578dc821f99aecefbea561820",
    ),
    NANO_ASR_MODEL: model_asset(
        "cohere-transcribe-2-nano-q8_0.gguf", "cstr/cohere-transcribe-2.0-nano-GGUF", "504 MB",
        revision="e6ea048e799a67d0d41085ccb48d72f34a6aaecb",
        sha256="190d17c4cc5eb57cea55d4b8dae41ec1c033c6f7e8a7bd1efcd526d0cc4e9037",
    ),
    HAAS_ASR_MODEL: model_asset(
        "haas-ja-v1.5-q8_0.gguf", "cstr/Haas-ja-v1.5-GGUF", "656 MB",
        revision="1b39a6ee9d942bb83f61fb3ef2b1a60cc0068005",
        sha256="f28ef2fb29850a0b9994e7dbfecf180b45a44227f48b065db04d9a5669bb1c55",
    ),
}
# The VAD is one fixed ensemble with two independently downloaded files.
# Tuple order matches the native "silero-path+euphon-path" model specification.
VAD_MODELS = {
    VAD_DEFAULT: (
        model_asset(
            "ggml-silero-v6.3.0.bin", "cstr/silero-vad-GGUF", "885 KB",
            revision="baa429e63d02402131ff3ed4369e9b40d4981627",
            sha256="93ecafbf3a42360a17ae2149ed24745587ce599d981c386ea48ab6fabcffdbd1",
        ),
        model_asset(
            "euphon-vad-r-q8_0.gguf", "tetiai/euphon-vad-r-GGUF", "7.17 MB",
            revision="b5aae6f9348292cd5b737601e8eedbc9fb87d5cc",
            sha256="0564bab3fa4b7891fdbd4b91617d9aa85b924e0a0b1cd851e5077b1a20208a59",
        ),
    ),
}

CRISP_BY_VARIANT = {a.filename.removeprefix("lib").removeprefix("crispasr-windows-x86_64-"): a for a in CRISPASR_PACKAGES}
LLAMA_BY_VARIANT = {a.filename.removeprefix(f"llama-{LLAMA_TAG}-bin-win-").removesuffix(".zip"): a
                    for a in LLAMA_PACKAGES}


# Automatic download targets, keyed by the driver capability tier.
QUICK_RUNTIMES = {
    "vulkan": (CRISP_BY_VARIANT["vulkan.tar.gz"], LLAMA_BY_VARIANT["vulkan-x64"]),
    "cuda124": (CRISP_BY_VARIANT["cuda126.tar.gz"], LLAMA_BY_VARIANT["cuda-12.4-x64"]),
    "cuda128": (CRISP_BY_VARIANT["cuda.tar.gz"], LLAMA_BY_VARIANT["cuda-12.4-x64"]),
    "cuda13": (CRISP_BY_VARIANT["cuda13.zip"], LLAMA_BY_VARIANT["cuda-13.5-x64"]),
}
