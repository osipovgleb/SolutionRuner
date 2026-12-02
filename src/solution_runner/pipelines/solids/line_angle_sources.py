"""Pin the complete line-angle parent and its unlabelled spatial diagram."""

from . import source_assets

RULE = "solid-box-line-sine"
SOURCE = "0b5fae13-db30-4836-b432-228dddd1eb62"
LABELLED_RULE = "solid-box-labelled-line-sine"
LABELLED_CONDITION = "184f9e75-5413-48f8-be41-ad8601b19de5"
LABELLED_SOLUTION = "62d5c6be-aa63-4fda-9e49-fd400310e4d7"
PARENTS = {
    RULE: (
        SOURCE,
        (("image_1", SOURCE),),
        "9abeb55d6c2c0e8f1eb4a2fefbcda4963eb8b07c3ce5740fe4c230b652a290f6",
    ),
    LABELLED_RULE: (
        LABELLED_CONDITION,
        (("image_2", LABELLED_SOLUTION),),
        (
            "fd33e25360953828e80eae66948b9e6c134d85813b10887bc134633ddddd11a4",
            "282b0d732eff53f2a00ebf6e69834561e5df95a9f588b4e3a214e1c047dec62b",
        ),
    ),
}
SOURCES = {
    SOURCE: (
        SOURCE,
        "0e328dcb47b8a9f9c10c93fdc50f60348114235f671fac63ffbba6ef28802817",
    ),
    LABELLED_CONDITION: (
        LABELLED_CONDITION,
        "9ba4f0b8d1cbcb7566b83d1cc4be573de4cc4a51ade9b5a6f0c15ef7907b2c09",
    ),
    LABELLED_SOLUTION: (
        LABELLED_SOLUTION,
        "6ac341c9445355dc4316f8280de2c84c66d4f8f3a78345cc2cffb43dbc17eac4",
    ),
}


def source_bytes(source=SOURCE):
    return source_assets.source_bytes(source, SOURCES)


def review_parent(rule, primary, html, assets):
    return source_assets.review_parent(
        rule, primary, html, assets, parents=PARENTS, sources=SOURCES
    )
