"""Operator type constants and validation for TouchDesigner."""

import click

OP_FAMILIES = {
    "TOP": [
        "noiseTOP", "feedbackTOP", "compositeTOP", "glslTOP",
        "constantTOP", "levelTOP", "transformTOP", "blurTOP",
        "edgeTOP", "displaceTOP", "renderTOP", "outTOP",
        "nullTOP", "switchTOP", "selectTOP", "moviefileinTOP",
        "rampTOP", "cropTOP", "resolutionTOP", "flipTOP",
        "hsvadjustTOP",
    ],
    "CHOP": [
        "noiseCHOP", "lfoCHOP", "mathCHOP", "filterCHOP",
        "audiodevinCHOP", "audiofileinCHOP", "analyzeCHOP",
        "nullCHOP", "selectCHOP", "constantCHOP",
    ],
    "SOP": [
        "sphereSOP", "boxSOP", "gridSOP", "noiseSOP",
        "transformSOP", "nullSOP", "outSOP",
    ],
    "COMP": [
        "geometryCOMP", "baseCOMP", "containerCOMP",
    ],
    "MAT": [
        "phongMAT", "pbrMAT", "wireframeMAT", "glslMAT",
    ],
    "DAT": [
        "textDAT", "tableDAT",
    ],
}

ALL_OP_TYPES = sorted(
    op_type for types in OP_FAMILIES.values() for op_type in types
)

FAMILY_NAMES = sorted(OP_FAMILIES.keys())


def validate_op_type(ctx, param, value):
    """Click callback to validate operator type."""
    if value not in ALL_OP_TYPES:
        raise click.BadParameter(
            f"Unknown operator type: {value}. "
            f"Examples: noiseTOP, feedbackTOP, glslTOP, sphereSOP, noiseCHOP"
        )
    return value
