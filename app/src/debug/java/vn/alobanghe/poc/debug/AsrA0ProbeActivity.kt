package vn.alobanghe.poc.debug

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.speech.RecognitionSupport
import android.speech.RecognitionSupportCallback
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.util.Log
import androidx.activity.ComponentActivity
import androidx.annotation.RequiresApi
import androidx.core.content.ContextCompat
import java.util.concurrent.Executors

/**
 * ASR-A0 capability probe. DEBUG VARIANT ONLY -- this file lives in `src/debug` and is never
 * compiled into a release build.
 *
 * Implements PoC v1.1 section 3 step 5: "measure on-device speech recognizer available; API31+
 * createOnDeviceSpeechRecognizer only if isOnDeviceRecognitionAvailable; evaluate support vi-VN
 * and downloaded pack via checkRecognitionSupport where API/engine supports, no cloud fallback.
 * For SDK <31 skip A0."
 *
 * WHAT THIS DOES NOT DO:
 *  - It never calls startListening(), so NO AUDIO IS EVER CAPTURED.
 *  - It never uses a networked recognizer: only createOnDeviceSpeechRecognizer().
 *  - It logs capability metadata only -- never audio, transcript text or embeddings.
 *
 * Results go to Logcat under TAG so they can be read with
 * `adb logcat -s AsrA0Probe:* -d`, which keeps them off disk.
 */
class AsrA0ProbeActivity : ComponentActivity() {

    private companion object {
        const val TAG = "AsrA0Probe"
        const val LANG = "vi-VN"
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        Log.i(TAG, "=== ASR-A0 capability probe (debug build) ===")
        Log.i(TAG, "device API level: ${Build.VERSION.SDK_INT}")

        // PoC v1.1: below API 31 ASR-A0 is skipped entirely, not reported as a failure.
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.S) {
            Log.i(TAG, "RESULT: SKIPPED -- API < 31, ASR-A0 is out of scope on this device")
            finish(); return
        }

        Log.i(TAG, "isRecognitionAvailable (any)      : ${SpeechRecognizer.isRecognitionAvailable(this)}")

        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.TIRAMISU) {
            Log.i(TAG, "RESULT: PARTIAL -- isOnDeviceRecognitionAvailable and checkRecognitionSupport " +
                "need API 33; this device is ${Build.VERSION.SDK_INT}")
            finish(); return
        }

        // checkRecognitionSupport needs RECORD_AUDIO GRANTED, not merely declared. The grant is
        // the owner's to give on the device: no pm grant, no auto-tapped dialog.
        val granted = ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO) ==
            PackageManager.PERMISSION_GRANTED
        Log.i(TAG, "RECORD_AUDIO granted              : $granted")
        if (!granted) {
            Log.w(TAG, "RESULT: BLOCKED -- RECORD_AUDIO is declared but not granted. Grant it manually " +
                "in Settings > Apps > AloBaNghe PoC > Permissions, then re-run. The probe does not " +
                "request it automatically and never captures audio.")
            finish(); return
        }
        probe()
    }

    @RequiresApi(Build.VERSION_CODES.TIRAMISU)
    private fun probe() {
        val onDevice = SpeechRecognizer.isOnDeviceRecognitionAvailable(this)
        Log.i(TAG, "isOnDeviceRecognitionAvailable    : $onDevice")
        if (!onDevice) {
            Log.w(TAG, "RESULT: NOT_SUPPORTED -- no on-device recognizer. No cloud fallback is " +
                "attempted (ADR-03, REQ-012).")
            finish(); return
        }

        // On-device recognizer ONLY. A networked SpeechRecognizer is out of Phase A scope.
        val recognizer = SpeechRecognizer.createOnDeviceSpeechRecognizer(this)
        val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE, LANG)
            putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE, true)
        }

        recognizer.checkRecognitionSupport(
            intent,
            Executors.newSingleThreadExecutor(),
            object : RecognitionSupportCallback {
                override fun onSupportResult(support: RecognitionSupport) {
                    val installed = support.installedOnDeviceLanguages
                    val pending = support.pendingOnDeviceLanguages
                    val supported = support.supportedOnDeviceLanguages
                    val online = support.onlineLanguages
                    Log.i(TAG, "installedOnDeviceLanguages       : $installed")
                    Log.i(TAG, "pendingOnDeviceLanguages         : $pending")
                    Log.i(TAG, "supportedOnDeviceLanguages       : $supported")
                    Log.i(TAG, "onlineLanguages                  : $online")

                    fun matches(list: List<String>) =
                        list.any { it.equals(LANG, true) || it.replace('_', '-').startsWith("vi", true) }

                    // The four lists are DISJOINT CATEGORIES, not overlapping sets:
                    //   installed = ready to use offline NOW
                    //   supported = supported on-device but NEEDS DOWNLOADING first
                    //   pending   = download in progress
                    // So vi absent from `supported` while present in `installed` means
                    // "already downloaded", NOT "unsupported". Labelled explicitly here
                    // because the naive reading inverts the result.
                    val viInstalled = matches(installed)
                    val viNeedsDownload = matches(supported)
                    val viPending = matches(pending)
                    Log.i(TAG, "vi READY OFFLINE now (installed)  : $viInstalled")
                    Log.i(TAG, "vi needs download (supported list): $viNeedsDownload")
                    Log.i(TAG, "vi download in progress (pending) : $viPending")
                    Log.i(TAG, when {
                        viInstalled -> "RESULT: vi-VN ON-DEVICE MODEL INSTALLED AND READY OFFLINE -- A0 is a " +
                            "candidate. Accuracy (WER/CER), latency (p50/p95), real airplane-mode behaviour, " +
                            "RTF, memory and thermals all remain UNMEASURED. This is a CAPABILITY result, " +
                            "not a performance result, and not a PASS."
                        viNeedsDownload || viPending -> "RESULT: vi-VN supported on-device but NOT INSTALLED -- " +
                            "a pack download is required, so it is not usable offline as-is (REQ-012)."
                        else -> "RESULT: vi-VN NOT SUPPORTED on-device by this recognizer."
                    })
                    finishProbe(recognizer)
                }

                override fun onError(error: Int) {
                    val name = if (error == SpeechRecognizer.ERROR_CANNOT_CHECK_SUPPORT)
                        "ERROR_CANNOT_CHECK_SUPPORT (the service refuses support checks)" else "code $error"
                    Log.w(TAG, "RESULT: BLOCKED -- checkRecognitionSupport failed: $name")
                    finishProbe(recognizer)
                }
            },
        )
    }

    private fun finishProbe(recognizer: SpeechRecognizer) {
        runOnUiThread { recognizer.destroy(); finish() }
    }
}
