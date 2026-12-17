package com.reau.app.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.layout.height
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import com.reau.app.R
import com.reau.app.ui.components.ShortcutTile

/** The shortcuts, in one row that slides left and right. */
@Composable
@Suppress("LongParameterList")
internal fun ShortcutRows(
    extras: MainExtras, say: (String) -> Unit, onOpenAndroidAutoSettings: () -> Unit, onOpenSettings: () -> Unit,
    unavailable: String?, screenTitle: String, permissions: String, wifi: String, aaSub: String, weather: String,
) {
    Row(
        Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).height(IntrinsicSize.Min),
        horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        val tile = Modifier.width(164.dp).fillMaxHeight()
        ShortcutTile(
            R.drawable.ic_ms_fit_screen, screenTitle, stringResource(R.string.tile_aa_screen_sub), extras.onShowAndroidAuto, tile,
            enabled = unavailable == null, reason = unavailable, onUnavailable = { why -> say("$screenTitle: ${why.lowercase()}.") },
            tag = "show_aa_screen",
        )
        ShortcutTile(
            R.drawable.ic_ms_two_wheeler, stringResource(R.string.tile_wifi), wifi,
            extras.onOpenWifi, tile, tag = "tile_wifi",
        )
        ShortcutTile(
            R.drawable.ic_ms_directions_car, stringResource(R.string.tile_aa), aaSub, onOpenAndroidAutoSettings, tile,
            external = true, tag = "aa_settings_shortcut",
        )
        ShortcutTile(
            R.drawable.ic_ms_tune, stringResource(R.string.action_settings), stringResource(R.string.tile_settings_sub), onOpenSettings, tile,
            tag = "open_settings",
        )
        ShortcutTile(R.drawable.ic_ms_shield, stringResource(R.string.tile_permissions), permissions, extras.onOpenPermissions, tile, tag = "open_permissions")
        ShortcutTile(
            R.drawable.ic_ms_lock, stringResource(R.string.tile_data), stringResource(R.string.tile_data_sub), extras.onOpenAboutData, tile,
            tag = "open_about_data",
        )
        ShortcutTile(
            R.drawable.ic_ms_weather, stringResource(R.string.tile_weather), weather, extras.onOpenWeather, tile,
            tag = "tile_weather",
        )
    }
}
