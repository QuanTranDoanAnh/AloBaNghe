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

    @Test fun boundsKeepRelativeSize() {
        for (preferred in -20..100) {
            val sizes = TextSizes.fromOther(preferred)
            assertTrue(sizes.otherSp in 24..64)
            assertTrue(sizes.ownerSp in 20..48)
            assertTrue(sizes.ownerSp <= sizes.otherSp - 4)
        }
    }
}
