package vn.alobanghe.poc

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.annotation.StringRes
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import vn.alobanghe.poc.core.CaptionSegment
import vn.alobanghe.poc.core.PresentationPolicy
import vn.alobanghe.poc.core.SpeakerLabel
import vn.alobanghe.poc.core.SpeakerRole
import vn.alobanghe.poc.core.TextSizes
import vn.alobanghe.poc.ui.theme.AloBaNgheTheme
import vn.alobanghe.poc.ui.theme.AloTouch
import vn.alobanghe.poc.ui.theme.AloType
import vn.alobanghe.poc.ui.theme.LocalAloColors

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent { AloBaNgheTheme { FixtureApp() } }
    }
}

/** Fixture content. `textRes` is a resource id, not a literal: copy lives in strings.xml. */
private data class SampleSegment(val id: String, @param:StringRes val textRes: Int,
                                 val role: SpeakerRole, val reliableOwnerEvidence: Boolean = false)

private val sampleSegments = listOf(
    SampleSegment("f1", R.string.sample_f1, SpeakerRole.OTHER),
    SampleSegment("f2", R.string.sample_f2, SpeakerRole.OWNER, reliableOwnerEvidence = true),
    SampleSegment("f3", R.string.sample_f3, SpeakerRole.OTHER),
    SampleSegment("f4", R.string.sample_f4, SpeakerRole.UNKNOWN),
)

@StringRes
private fun speakerLabelRes(label: SpeakerLabel): Int = when (label) {
    SpeakerLabel.OWNER_CONFIRMED -> R.string.speaker_owner_confirmed
    SpeakerLabel.OTHER -> R.string.speaker_other
    SpeakerLabel.UNKNOWN -> R.string.speaker_unknown
}

@Composable
private fun FixtureApp() {
    var viewing by rememberSaveable { mutableStateOf(false) }
    var preferred by rememberSaveable { mutableIntStateOf(32) }
    val sizes = TextSizes.fromOther(preferred)
    val colors = LocalAloColors.current

    Surface(modifier = Modifier.fillMaxSize()) {
        // Whole fixture scrolls: at extreme font scale or landscape we stack and scroll
        // rather than shrink content (spec 03 section 3.1).
        LazyColumn(
            modifier = Modifier.fillMaxSize().safeDrawingPadding(),
            contentPadding = PaddingValues(AloTouch.EDGE_DP.dp),
            verticalArrangement = Arrangement.spacedBy(AloTouch.EDGE_DP.dp),
        ) {
            item {
                Text(
                    stringResource(R.string.fixture_title),
                    fontSize = AloType.screenTitle,
                    fontWeight = FontWeight.Bold,
                    color = colors.textPrimary,
                    modifier = Modifier.semantics { heading() },
                )
                Spacer(Modifier.height(AloTouch.SPACING_DP.dp))
                // Honesty banner: one merged node so TalkBack reads it as a single
                // unambiguous statement rather than fragments.
                val bannerDescription = stringResource(R.string.fixture_banner_description)
                Text(
                    stringResource(R.string.fixture_banner),
                    fontSize = AloType.status,
                    color = colors.textOwner,
                    fontWeight = FontWeight.SemiBold,
                    // Static text, so NO liveRegion: spec 03 section 5 wants status announced
                    // once, never re-announced on recomposition.
                    modifier = Modifier.semantics(mergeDescendants = true) {
                        contentDescription = bannerDescription
                    },
                )
            }

            if (!viewing) {
                item {
                    Text(stringResource(R.string.home_intro),
                        fontSize = AloType.primaryAction, color = colors.textPrimary)
                    Spacer(Modifier.height(AloTouch.EDGE_DP.dp))
                    PrimaryAction(R.string.action_open_sample) { viewing = true }
                }
            } else {
                item {
                    SecondaryAction(R.string.action_back_home) { viewing = false }
                    Spacer(Modifier.height(12.dp))
                    // A+/A- carry their own screen-reader labels and announce the
                    // resulting size as state (spec 03 sections 3.3 and 5).
                    SecondaryAction(
                        labelRes = R.string.action_text_smaller,
                        descriptionRes = R.string.action_text_smaller_description,
                        stateText = stringResource(R.string.text_size_state, sizes.otherSp),
                        enabled = preferred > 24,
                    ) { preferred = (preferred - 4).coerceAtLeast(24) }
                    Spacer(Modifier.height(AloTouch.SPACING_DP.dp))
                    SecondaryAction(
                        labelRes = R.string.action_text_larger,
                        descriptionRes = R.string.action_text_larger_description,
                        stateText = stringResource(R.string.text_size_state, sizes.otherSp),
                        enabled = preferred < 64,
                    ) { preferred = (preferred + 4).coerceAtMost(64) }
                    Spacer(Modifier.height(AloTouch.SPACING_DP.dp))
                    Text(stringResource(R.string.heading_conversation),
                        fontSize = AloType.status, color = colors.textOwner,
                        modifier = Modifier.semantics { heading() })
                }
                items(sampleSegments, key = { it.id }) { sample ->
                    CaptionCard(sample, sizes)
                }
                item { PrimaryAction(R.string.action_close_sample) { viewing = false } }
            }
        }
    }
}

@Composable
private fun PrimaryAction(@StringRes labelRes: Int, onClick: () -> Unit) {
    Button(
        onClick = onClick,
        modifier = Modifier.fillMaxWidth().heightIn(min = AloTouch.PRIMARY_DP.dp),
        shape = RoundedCornerShape(16.dp),
    ) {
        Text(stringResource(labelRes), fontSize = AloType.primaryAction)
    }
}

@Composable
private fun SecondaryAction(
    @StringRes labelRes: Int,
    @StringRes descriptionRes: Int? = null,
    stateText: String? = null,
    enabled: Boolean = true,
    onClick: () -> Unit,
) {
    val description = descriptionRes?.let { stringResource(it) }
    OutlinedButton(
        onClick = onClick,
        enabled = enabled,
        modifier = Modifier
            .fillMaxWidth()
            .heightIn(min = AloTouch.SECONDARY_DP.dp)
            .semantics(mergeDescendants = true) {
                if (description != null) contentDescription = description
                if (stateText != null) stateDescription = stateText
            },
    ) {
        Text(stringResource(labelRes), fontSize = AloType.secondaryAction)
    }
}

@Composable
private fun CaptionCard(sample: SampleSegment, sizes: TextSizes) {
    val colors = LocalAloColors.current
    val text = stringResource(sample.textRes)
    val segment = CaptionSegment(
        id = sample.id, text = text, role = sample.role,
        isFinal = true, reliableOwnerEvidence = sample.reliableOwnerEvidence,
    )
    val secondary = PresentationPolicy.isSecondary(segment)
    val size = PresentationPolicy.fontSp(segment, sizes)
    val speaker = stringResource(speakerLabelRes(PresentationPolicy.labelKey(segment)))

    Column(
        modifier = Modifier.fillMaxWidth(),
        horizontalAlignment = if (secondary) Alignment.End else Alignment.Start,
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth(if (secondary) 0.90f else 1f)
                .background(
                    if (secondary) colors.surfaceOwner else colors.surfaceOther,
                    RoundedCornerShape(12.dp),
                )
                .padding(AloTouch.EDGE_DP.dp)
                // One node per segment: speaker then words, so TalkBack never reads the
                // role label as a separate orphan item. Identity is conveyed in TEXT,
                // not by colour, size or alignment alone (AC-004).
                .semantics(mergeDescendants = true) { contentDescription = "$speaker: $text" },
        ) {
            Text(speaker, fontSize = AloType.status, color = colors.textOwner)
            Spacer(Modifier.height(4.dp))
            Text(
                text,
                fontSize = size.sp,
                lineHeight = (size * AloType.LINE_HEIGHT_RATIO).sp,
                color = if (secondary) colors.textOwner else colors.textOther,
                fontWeight = if (secondary) FontWeight.Normal else FontWeight.Medium,
            )
        }
    }
}
