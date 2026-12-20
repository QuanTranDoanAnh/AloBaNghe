package vn.alobanghe.poc.ui.theme

import androidx.compose.runtime.Immutable
import androidx.compose.ui.graphics.Color

/**
 * Design tokens from AloBaNghe_03 section 3.2, verbatim.
 * Contrast is asserted by `tools/contrast_check.py`; do not edit a value here without
 * re-running it. Spec 03 marks the palette "proposed, not evaluated as rendered app",
 * so token-level contrast passing is NOT the same as UX-G04 on a real device.
 */
@Immutable
data class AloColors(
    val surfaceBase: Color,
    val textPrimary: Color,
    val surfaceOther: Color,
    val textOther: Color,
    val surfaceOwner: Color,
    val textOwner: Color,
    val actionStart: Color,
    val actionStop: Color,
    val actionSecondary: Color,
    val borderFocus: Color,
    val onAction: Color = Color(0xFFFFFFFF),
)

val LightTokens = AloColors(
    surfaceBase     = Color(0xFFFFFFFF),
    textPrimary     = Color(0xFF111827),
    surfaceOther    = Color(0xFFEAF2FF),
    textOther       = Color(0xFF10243D),
    surfaceOwner    = Color(0xFFF1F5F9),
    textOwner       = Color(0xFF263241),
    actionStart     = Color(0xFF075985),
    actionStop      = Color(0xFFB91C1C),
    actionSecondary = Color(0xFF166534),
    borderFocus     = Color(0xFF0369A1),
)

/** Dark doubles as the high-contrast scheme per spec 03 section 3.2. */
val DarkTokens = AloColors(
    surfaceBase     = Color(0xFF111111),
    textPrimary     = Color(0xFFFAFAFA),
    surfaceOther    = Color(0xFF202D43),
    textOther       = Color(0xFFFFFFFF),
    surfaceOwner    = Color(0xFF242424),
    textOwner       = Color(0xFFF5F5F5),
    actionStart     = Color(0xFF075985),
    actionStop      = Color(0xFFB91C1C),
    actionSecondary = Color(0xFF166534),
    borderFocus     = Color(0xFFFDE047),
)
