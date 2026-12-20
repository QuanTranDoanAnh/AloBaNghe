package vn.alobanghe.poc.core

import org.junit.Assert.*
import org.junit.Test

class PresentationPolicyTest {
    @Test fun confirmedOwnerFinalOnlyIsSmaller() {
        val sizes = TextSizes.fromOther(32)
        val owner = CaptionSegment("o", "Tôi đã nghe", SpeakerRole.OWNER, true, true)
        assertEquals(22, PresentationPolicy.fontSp(owner, sizes))
        assertEquals(32, PresentationPolicy.fontSp(owner.copy(isFinal = false), sizes))
        assertEquals(32, PresentationPolicy.fontSp(owner.copy(reliableOwnerEvidence = false), sizes))
    }

    @Test fun otherAndUnknownNeverShrinkEvenWithInconsistentEvidence() {
        for (role in listOf(SpeakerRole.OTHER, SpeakerRole.UNKNOWN)) {
            val segment = CaptionSegment("x", "Không đi", role, true, true)
            assertFalse(PresentationPolicy.isSecondary(segment))
            assertEquals(32, PresentationPolicy.fontSp(segment, TextSizes.fromOther(32)))
        }
    }

    @Test fun labelKeyNeverMislabelsAnUnconfirmedOwnerAsOwner() {
        // An OWNER segment that is not final, or lacks reliable evidence, must NOT be
        // presented as confirmed owner speech -- it falls back to UNKNOWN and renders large.
        val owner = CaptionSegment("o", "Tôi đã nghe", SpeakerRole.OWNER, true, true)
        assertEquals(SpeakerLabel.OWNER_CONFIRMED, PresentationPolicy.labelKey(owner))
        assertEquals(SpeakerLabel.UNKNOWN, PresentationPolicy.labelKey(owner.copy(isFinal = false)))
        assertEquals(SpeakerLabel.UNKNOWN,
            PresentationPolicy.labelKey(owner.copy(reliableOwnerEvidence = false)))
    }

    @Test fun labelKeyAgreesWithSizingForEveryRoleAndEvidenceCombination() {
        // The non-visual label and the visual size must never disagree: anything rendered
        // large must not claim to be confirmed owner speech, and vice versa (AC-004).
        for (role in SpeakerRole.entries) {
            for (isFinal in listOf(true, false)) {
                for (evidence in listOf(true, false)) {
                    val s = CaptionSegment("x", "Không đi", role, isFinal, evidence)
                    val confirmed = PresentationPolicy.labelKey(s) == SpeakerLabel.OWNER_CONFIRMED
                    assertEquals("label/size disagree for $role final=$isFinal ev=$evidence",
                        PresentationPolicy.isSecondary(s), confirmed)
                }
            }
        }
    }

    @Test fun otherIsAlwaysLabelledOtherAndNeverOwner() {
        for (isFinal in listOf(true, false)) {
            for (evidence in listOf(true, false)) {
                val s = CaptionSegment("x", "Không đi", SpeakerRole.OTHER, isFinal, evidence)
                assertEquals(SpeakerLabel.OTHER, PresentationPolicy.labelKey(s))
            }
        }
    }

    @Test fun boundsKeepRelativeSize() {
        for (preferred in -20..100) {
            val sizes = TextSizes.fromOther(preferred)
            assertTrue(sizes.otherSp in 24..64)
            assertTrue(sizes.ownerSp in 20..48)
            assertTrue(sizes.ownerSp <= sizes.otherSp - 4)
        }
    }
}
