"""Reviewed unnumbered source diagrams, their geometry and parent methods."""

import gzip
import hashlib
from importlib.resources import files

from ...core.errors import ContentPlanError
from .midpoint_model import HEIGHT, PERIMETER, TWO_TRAPEZOID, TWO_TRIANGLE, VARIGNON

TRAPEZOID_HEIGHT = "026445da-c5cc-421d-9617-99a9526428a5"
TRAPEZOID_MEDIAN = "66e2ea05-1d95-4964-8611-efc5342d8806"
VARIGNON_FIGURE = "ccc9565b-f51d-483b-8f52-550bae30a7db"
TRIANGLE_HEIGHT = "40db11b0-156b-414f-a046-ca6e41b37516"
HEIGHT_CONDITION = "f751e689-ec08-4bc6-9de7-d55c46285ba8"
PERIMETER_CONDITION = "4a66f017-c295-4d23-83da-a41bb11054dc"
MIDPOINT_G_CONDITION = "2b0373ed-2083-480b-a8d2-9e17d2922f5d"
CONDITION_PAIRED_HEIGHTS = {
    "713b4a24-96b7-4ba8-b8ae-53b27cba1b32",
    "914e6cfe-ca86-4f89-b7ec-9ae690233b2d",
}
PERIMETER_FIGURE = "043c5742-ab3c-47e3-a9d5-d079a318087a"
# Each frame maps the canonical mathematical roles to actual source lettering.
SOURCES = {
    "713b4a24-96b7-4ba8-b8ae-53b27cba1b32": ("trapezoid", "DCBA", "height", "ABDCEh"),
    "c34d5b57-4a26-471c-9ae5-5f7865d8a59b": ("trapezoid", "DCBA", "condition", "ABDCE"),
    "914e6cfe-ca86-4f89-b7ec-9ae690233b2d": ("trapezoid", "DABC", "height", "ABDChG"),
    "2b0373ed-2083-480b-a8d2-9e17d2922f5d": ("trapezoid", "DABC", "condition", "ABDCG"),
    TRAPEZOID_HEIGHT: ("trapezoid", "ABCD", "height", "ABDCEh"),
    TRAPEZOID_MEDIAN: ("trapezoid", "ABCD", "median", "ABDCE"),
    "4ecd1f86-80ad-4742-9661-949724aeaac1": ("trapezoid", "BCDA", "height", "ABDCEh"),
    "17166b67-74e2-4ed6-8e78-201cc0d2152f": ("trapezoid", "DABC", "height", "ABDCEh"),
    "7ea4264e-b440-4b12-b08a-c76ae6052b94": ("trapezoid", "DABC", "median", "ABDCE"),
    VARIGNON_FIGURE: (
        "varignon",
        "ABCD",
        "varignon",
        ("A", "B", "D", "C", "A'", "B'", "C'", "D'"),
    ),
    TRIANGLE_HEIGHT: ("triangle", "ABCD", "height", "ABCDEH"),
    "313e1a07-bef2-45c4-ab67-409bc153050f": ("triangle", "BCDA", "height", "ABCDEH"),
    "b084d4ab-37d1-48f6-87f7-98875970f979": ("triangle", "BCDA", "condition", "ABCDE"),
    HEIGHT_CONDITION: ("trapezoid", "DCBA", "condition", "ABCDE"),
    PERIMETER_CONDITION: ("perimeter", "ABCD", "condition", "ABDC"),
    PERIMETER_FIGURE: ("perimeter", "ABCD", "perimeter", "ABDC"),
}
PARENTS = {
    PERIMETER: (
        PERIMETER_CONDITION,
        (("image_2", PERIMETER_FIGURE),),
        "687b1a8ff34a07b587e68de0901bef6a43db93a09b74d529bed79b72a200642b",
    ),
    TWO_TRAPEZOID: (
        TRAPEZOID_HEIGHT,
        (("image_1", TRAPEZOID_HEIGHT), ("image_2", TRAPEZOID_MEDIAN)),
        "15f2a14ba8c5e212fd1f7f986a57d556d8b72cc474a68f0213afcc63441c2b99",
    ),
    VARIGNON: (
        VARIGNON_FIGURE,
        (("image_1", VARIGNON_FIGURE),),
        "78f8bb5bcc90658105a717aa48c23d737fc836efe8287be92807ef0c444206a5",
    ),
    TWO_TRIANGLE: (
        TRIANGLE_HEIGHT,
        (("image_1", TRIANGLE_HEIGHT),),
        "c03ffc94898f1284fff63f91410c5ca724ff7358315859c5ccc5eb424263d528",
    ),
    HEIGHT: (
        HEIGHT_CONDITION,
        (),
        "a7f5e9a1a3a4e6755a29e3b8f910c96cb02eae76eb224be0b6a8cd5fbd9f96e2",
    ),
}

_HASHES = {
    "713b4a24-96b7-4ba8-b8ae-53b27cba1b32": "511fe3985192b7a70dd0a4328648c7eab94ec2915a2eeb398ac53e6757def556",
    "c34d5b57-4a26-471c-9ae5-5f7865d8a59b": "3863f7165d93f97b04fd0d23d838a678589a0648ee90a0f5dc80091b73772248",
    "914e6cfe-ca86-4f89-b7ec-9ae690233b2d": "c4fca47cb7e82981a8ef8553bef311733e9c60a6b8d427e11d5f8f241fb2c0f5",
    "2b0373ed-2083-480b-a8d2-9e17d2922f5d": "cc5d64c98a843ae1376a72affd06de479bf941fd05585f84d0a6408456517e1d",
    "043c5742-ab3c-47e3-a9d5-d079a318087a": "4098d9d017952acab51c80baf9cdd0f541c44ab27631cdc725a260fad689d846",
    "4a66f017-c295-4d23-83da-a41bb11054dc": "4679367f266ed109a9d07b5098c52ea7b4efaf67eeb733bd0a4e0b8275aba675",
    "026445da-c5cc-421d-9617-99a9526428a5": "72961d0ea2767f534b601d6c7b414500a037ea8ff8b4cb94920f323a666863c7",
    "17166b67-74e2-4ed6-8e78-201cc0d2152f": "87f407727f29399c2e61bc2849088c50a0ac9841176694038283ddb702fd8c02",
    "313e1a07-bef2-45c4-ab67-409bc153050f": "104c69a59ea3a22a9a123f63c8407ac989783a80b544b6b2ede5b5905541aa88",
    "40db11b0-156b-414f-a046-ca6e41b37516": "8400d4e18910834f252bfaa0784e45c628ec9765ca9beded3fa6e435af07eefc",
    "4ecd1f86-80ad-4742-9661-949724aeaac1": "8483e19b9d3ff232ef5f1c72d01f3823540e4633c9d1a51c85e9b1aaf5f0dc5e",
    "66e2ea05-1d95-4964-8611-efc5342d8806": "95e985b32383f85e08b8579d4c77b2bfe5da8c6fb085f2d59603afe86da8149a",
    "7ea4264e-b440-4b12-b08a-c76ae6052b94": "bbe928f0fcf4a9d211f06f9aa0120fe8792539d3e03cb0e587388440d0957ad8",
    "b084d4ab-37d1-48f6-87f7-98875970f979": "86d0877fad4e3a93cdae12792b0378c23c827f818ec4e51e9c34a8f18090c3a6",
    "ccc9565b-f51d-483b-8f52-550bae30a7db": "bb3d95d8534736618f2d7d5c8e85afc196e49c93bb664d733d63255cce8a507e",
    "f751e689-ec08-4bc6-9de7-d55c46285ba8": "b4187dfc25282363e46482e0c12a0c108db76018f936517ee7e300d3ad0b7a47",
}


def source_bytes(identifier):
    if identifier not in SOURCES:
        raise ContentPlanError("the midpoint figure needs a mathematical audit")
    raw = gzip.decompress(
        files(__package__).joinpath("assets/" + identifier + ".svgz").read_bytes()
    )
    if hashlib.sha256(raw).hexdigest() != _HASHES[identifier]:
        raise ContentPlanError("the reviewed midpoint SVG changed")
    return raw


def review_parent(rule, identifier, html, assets):
    if rule not in PARENTS:
        raise ContentPlanError("unreviewed midpoint parent method")
    primary, figures, digest = PARENTS[rule]
    reviewed_digests = {digest}
    if rule == "parallelogram-midpoint-varignon-area":
        reviewed_digests.add(
            "616df4dc0aea5e23c70d91cc271ab605d3b02933d51fc4ec3091766f94473c5a"
        )
    if rule == "parallelogram-midpoint-trapezoid-two-methods":
        reviewed_digests.add(
            "a130c9cb108eeaf992d98302b02812bc4d624d3f2296efa4658d4be1f99d8015"
        )
    if (
        identifier != primary
        or not isinstance(html, str)
        or hashlib.sha256(html.encode()).hexdigest() not in reviewed_digests
    ):
        raise ContentPlanError("the reviewed midpoint parent method changed")
    expected = list(figures)
    if not isinstance(assets, (list, tuple)) or any(
        not isinstance(a, dict) for a in assets
    ):
        raise ContentPlanError("the parent midpoint figures must be complete")
    if [
        (a.get("asset_key"), a.get("source_asset_id")) for a in assets
    ] != expected or any(
        a.get("url") != "/assets/" + a["source_asset_id"] for a in assets
    ):
        raise ContentPlanError("the reviewed parent midpoint figures changed")
    for source in (primary, *(source for _, source in figures)):
        source_bytes(source)
