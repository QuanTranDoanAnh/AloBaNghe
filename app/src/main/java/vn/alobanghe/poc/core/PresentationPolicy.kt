package vn.alobanghe.poc.core

/** Fixture policy. Classifier and thresholds are NOT implemented or calibrated. */
enum class SpeakerRole { OWNER, OTHER, UNKNOWN }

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

    fun label(segment: CaptionSegment): String = when {
        isSecondary(segment) -> "Tôi"
        segment.role == SpeakerRole.OTHER -> "Người đối diện"
        else -> "Chưa rõ người nói"
    }
}
