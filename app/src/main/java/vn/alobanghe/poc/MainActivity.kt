package vn.alobanghe.poc

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import vn.alobanghe.poc.core.CaptionSegment
import vn.alobanghe.poc.core.PresentationPolicy
import vn.alobanghe.poc.core.SpeakerRole
import vn.alobanghe.poc.core.TextSizes

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            MaterialTheme(colorScheme = lightColorScheme(
                primary = Color(0xFF075985),
                onPrimary = Color.White,
                background = Color.White,
                onBackground = Color(0xFF111827),
                surface = Color.White,
                onSurface = Color(0xFF111827)
            )) {
                FixtureApp()
            }
        }
    }
}

private val demoSegments = listOf(
    CaptionSegment("f1", "Bà ơi, chiều nay con qua nhà thăm bà nhé.", SpeakerRole.OTHER, true),
    CaptionSegment("f2", "Mấy giờ con qua?", SpeakerRole.OWNER, true, true),
    CaptionSegment("f3", "Khoảng 5 giờ chiều bà nhé. Con mua cơm cho bà luôn.", SpeakerRole.OTHER, true),
    CaptionSegment("f4", "Bà đừng đi chợ nhé.", SpeakerRole.UNKNOWN, true)
)

@Composable
private fun FixtureApp() {
    var viewing by rememberSaveable { mutableStateOf(false) }
    var preferred by rememberSaveable { mutableIntStateOf(32) }
    val sizes = TextSizes.fromOther(preferred)

    Surface(modifier = Modifier.fillMaxSize()) {
        // Scroll entire fixture at extreme font scaling or landscape.
        LazyColumn(
            modifier = Modifier.fillMaxSize().safeDrawingPadding(),
            contentPadding = PaddingValues(horizontal = 16.dp, vertical = 16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            item {
                Text("AloBaNghe", fontSize = 30.sp, fontWeight = FontWeight.Bold)
                Spacer(Modifier.height(8.dp))
                Text("MẪU GIAO DIỆN — Không thu âm", fontSize = 18.sp,
                    color = Color(0xFF263241), fontWeight = FontWeight.SemiBold)
            }
            if (!viewing) {
                item {
                    Text("Xem thử lời nói dạng chữ lớn.", fontSize = 24.sp)
                    Spacer(Modifier.height(16.dp))
                    Button(
                        onClick = { viewing = true },
                        modifier = Modifier.fillMaxWidth().heightIn(min = 80.dp),
                        shape = RoundedCornerShape(16.dp)
                    ) {
                        Text("Xem hội thoại mẫu", fontSize = 24.sp)
                    }
                }
            } else {
                item {
                    // Keep a visible exit before the long sample content.
                    OutlinedButton(onClick = { viewing = false },
                        modifier = Modifier.fillMaxWidth().heightIn(min = 56.dp)) {
                        Text("Về trang chủ", fontSize = 20.sp)
                    }
                    Spacer(Modifier.height(12.dp))
                    // Width adaptive stacked buttons avoid truncation at 200% system font.
                    OutlinedButton(onClick = { preferred = (preferred - 4).coerceAtLeast(24) },
                        modifier = Modifier.fillMaxWidth().heightIn(min = 56.dp),
                        enabled = preferred > 24) {
                        Text("Chữ nhỏ hơn (A−)", fontSize = 20.sp)
                    }
                    Spacer(Modifier.height(8.dp))
                    OutlinedButton(onClick = { preferred = (preferred + 4).coerceAtMost(64) },
                        modifier = Modifier.fillMaxWidth().heightIn(min = 56.dp),
                        enabled = preferred < 64) {
                        Text("Chữ lớn hơn (A+)", fontSize = 20.sp)
                    }
                }
                items(demoSegments, key = { it.id }) { segment ->
                    CaptionCard(segment, sizes)
                }
                item {
                    Button(onClick = { viewing = false },
                        modifier = Modifier.fillMaxWidth().heightIn(min = 80.dp)) {
                        Text("Đóng hội thoại mẫu", fontSize = 24.sp)
                    }
                }
            }
        }
    }
}
@Composable
private fun CaptionCard(segment: CaptionSegment, sizes: TextSizes) {
    val secondary = PresentationPolicy.isSecondary(segment)
    val size = PresentationPolicy.fontSp(segment, sizes)
    Column(modifier = Modifier.fillMaxWidth(),
        horizontalAlignment = if (secondary) Alignment.End else Alignment.Start) {
        Column(modifier = Modifier.fillMaxWidth(if (secondary) 0.90f else 1f)
            .background(if (secondary) Color(0xFFF1F5F9) else Color(0xFFEAF2FF), RoundedCornerShape(12.dp))
            .padding(16.dp)) {
            Text(PresentationPolicy.label(segment), fontSize = 18.sp, color = Color(0xFF263241))
            Spacer(Modifier.height(4.dp))
            Text(segment.text, fontSize = size.sp, lineHeight = (size * 1.4f).sp,
                color = Color(0xFF10243D),
                fontWeight = if (secondary) FontWeight.Normal else FontWeight.Medium)
        }
    }
}
