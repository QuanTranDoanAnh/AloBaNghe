package vn.alobanghe.poc.core

/** Fixture policy. Classifier and thresholds are NOT implemented or calibrated. */
enum class SpeakerRole { OWNER, OTHER, UNKNOWN }

/** Non-visual speaker label, resolved to localized copy in the UI layer. */
enum class SpeakerLabel { OWNER_CONFIRMED, OTHER, UNKNOWN }

data class CaptionSegment(
    val id: String,
    val text: String,
    val role: SpeakerRole,
    val isFinal: Boolean,
    val reliableOwnerEvidence: Boolean = false,
)

data class TextSizes(val otherSp: Int, val ownerSp: Int) {
    companion object {
        fun fromOther(preferred: Int): TextSizes {
            val other = preferred.coerceIn(24, 64)
            return TextSizes(other, (other - 10).coerceIn(20, 48).coerceAtMost(other - 4))
        }
    }
}

object PresentationPolicy {
    fun isSecondary(segment: CaptionSegment): Boolean =
        segment.role == SpeakerRole.OWNER && segment.isFinal && segment.reliableOwnerEvidence

    fun fontSp(segment: CaptionSegment, sizes: TextSizes): Int =
        if (isSecondary(segment)) sizes.ownerSp else sizes.otherSp

    /**
     * Which non-visual speaker label applies. The UI maps this to a localized string;
     * core stays free of Android types and of user-facing copy.
     */
    fun labelKey(segment: CaptionSegment): SpeakerLabel = when {
        isSecondary(segment) -> SpeakerLabel.OWNER_CONFIRMED
        segment.role == SpeakerRole.OTHER -> SpeakerLabel.OTHER
        else -> SpeakerLabel.UNKNOWN
    }
}
