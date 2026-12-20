package vn.alobanghe.poc.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.staticCompositionLocalOf

val LocalAloColors = staticCompositionLocalOf { LightTokens }

/**
 * Respects the system dark / high-contrast setting (spec 03 section 5). Dynamic colour is
 * deliberately NOT used: it would override the contrast-verified palette with wallpaper-derived
 * colours that `tools/contrast_check.py` cannot assert.
 */
@Composable
fun AloBaNgheTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit,
) {
    val tokens = if (darkTheme) DarkTokens else LightTokens
    val scheme = if (darkTheme) {
        darkColorScheme(
            primary = tokens.actionStart, onPrimary = tokens.onAction,
            error = tokens.actionStop, onError = tokens.onAction,
            secondary = tokens.actionSecondary, onSecondary = tokens.onAction,
            background = tokens.surfaceBase, onBackground = tokens.textPrimary,
            surface = tokens.surfaceBase, onSurface = tokens.textPrimary,
            outline = tokens.borderFocus,
        )
    } else {
        lightColorScheme(
            primary = tokens.actionStart, onPrimary = tokens.onAction,
            error = tokens.actionStop, onError = tokens.onAction,
            secondary = tokens.actionSecondary, onSecondary = tokens.onAction,
            background = tokens.surfaceBase, onBackground = tokens.textPrimary,
            surface = tokens.surfaceBase, onSurface = tokens.textPrimary,
            outline = tokens.borderFocus,
        )
    }
    CompositionLocalProvider(LocalAloColors provides tokens) {
        MaterialTheme(colorScheme = scheme, content = content)
    }
}
