package vn.alobanghe.poc.ui.theme

import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.sp

/**
 * Typography tokens from AloBaNghe_03 section 3.1. All values are `sp` so system font
 * scaling applies on top of the in-app size control. Transcript sizes are NOT here --
 * they come from `TextSizes` / `PresentationPolicy`, which enforce the other > owner
 * invariant in code rather than leaving it to a caller.
 */
object AloType {
    val primaryAction: TextUnit = 24.sp
    val secondaryAction: TextUnit = 20.sp
    val status: TextUnit = 18.sp
    val help: TextUnit = 18.sp
    val screenTitle: TextUnit = 30.sp

    /** Spec 03 section 3.1: line height ~1.35-1.5x the font size. */
    const val LINE_HEIGHT_RATIO = 1.4f
}

/** Minimum touch targets, spec 03 section 3.3. */
object AloTouch {
    const val PRIMARY_DP = 80
    const val SECONDARY_DP = 56
    const val SPACING_DP = 8
    const val EDGE_DP = 16
}
