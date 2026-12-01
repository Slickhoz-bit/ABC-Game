package com.brightsteps.app;

import android.Manifest;
import android.app.Activity;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.net.ConnectivityManager;
import android.net.NetworkCapabilities;
import android.speech.tts.Voice;
import org.json.JSONArray;
import org.json.JSONObject;
import android.webkit.PermissionRequest;
import android.webkit.WebChromeClient;
import android.os.Bundle;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import android.webkit.JavascriptInterface;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import java.util.Locale;

/**
 * Bright Steps: shows the web app (assets/index.html) full screen and gives it
 * a voice through Android's built-in text-to-speech engine, because Android
 * WebView does not support the browser's speechSynthesis API.
 */
public class MainActivity extends Activity implements TextToSpeech.OnInitListener {
    private WebView web;
    private TextToSpeech tts;
    private volatile boolean ready = false;
    private PermissionRequest pendingMic;
    private static final int MIC_REQUEST = 7;
    private Updater updater;
    private SharedPreferences prefs;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(true);
        web.setWebViewClient(new WebViewClient());
        // Let the page use the microphone (for recording letter sounds) once Android grants it.
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onPermissionRequest(final PermissionRequest request) {
                runOnUiThread(() -> {
                    boolean wantsMic = false;
                    for (String r : request.getResources()) {
                        if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(r)) wantsMic = true;
                    }
                    if (!wantsMic) { request.deny(); return; }
                    if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) {
                        request.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});
                    } else {
                        pendingMic = request;
                        requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, MIC_REQUEST);
                    }
                });
            }
        });
        updater = new Updater(this, web);
        prefs = getSharedPreferences("brightsteps", MODE_PRIVATE);
        web.addJavascriptInterface(new Bridge(), "AndroidTTS");
        setContentView(web);
        tts = new TextToSpeech(this, this);
        web.loadUrl("file:///android_asset/index.html");
    }

    @Override
    public void onRequestPermissionsResult(int code, String[] perms, int[] results) {
        super.onRequestPermissionsResult(code, perms, results);
        if (code != MIC_REQUEST || pendingMic == null) return;
        if (results.length > 0 && results[0] == PackageManager.PERMISSION_GRANTED) {
            pendingMic.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});
        } else {
            pendingMic.deny();
        }
        pendingMic = null;
    }

    @Override
    public void onInit(int status) {
        if (status != TextToSpeech.SUCCESS) return;
        int result = tts.setLanguage(Locale.US);
        if (result == TextToSpeech.LANG_MISSING_DATA || result == TextToSpeech.LANG_NOT_SUPPORTED) {
            tts.setLanguage(Locale.ENGLISH);
        }
        // Use the best installed US English voice (or the one a grown-up picked), at its natural pitch.
        applyVoice(prefs.getString("voice", null));
        tts.setOnUtteranceProgressListener(new UtteranceProgressListener() {
            @Override public void onStart(String id) { }
            @Override public void onDone(String id) { done(id); }
            @Override public void onError(String id) { done(id); }
            @Override public void onError(String id, int code) {
                // A network voice failed (offline): switch to the best voice on the phone.
                if (code == TextToSpeech.ERROR_NETWORK || code == TextToSpeech.ERROR_NETWORK_TIMEOUT) {
                    Voice v = pickVoice(null, false);
                    if (v != null) tts.setVoice(v);
                }
                done(id);
            }
            @Override public void onStop(String id, boolean interrupted) { done(id); }
        });
        ready = true;
    }

    private boolean isOnline() {
        try {
            ConnectivityManager cm = getSystemService(ConnectivityManager.class);
            NetworkCapabilities c = cm.getNetworkCapabilities(cm.getActiveNetwork());
            return c != null && c.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED);
        } catch (Exception e) {
            return false;
        }
    }

    private static boolean usable(Voice v) {
        java.util.Locale l = v.getLocale();
        return "en".equals(l.getLanguage()) && "US".equals(l.getCountry())
                && !v.getFeatures().contains(TextToSpeech.Engine.KEY_FEATURE_NOT_INSTALLED);
    }

    /** The voice a grown-up chose if available; otherwise on-phone voices first, then highest quality. */
    private Voice pickVoice(String preferred, boolean online) {
        Voice best = null;
        java.util.Set<Voice> all;
        try { all = tts.getVoices(); } catch (Exception e) { return null; }
        if (all == null) return null;
        for (Voice v : all) {
            if (!usable(v)) continue;
            if (v.isNetworkConnectionRequired() && !online) continue;
            if (v.getName().equals(preferred)) return v;
            if (best == null || score(v) > score(best)) best = v;
        }
        return best;
    }

    private static int score(Voice v) {
        return (v.isNetworkConnectionRequired() ? 0 : 1000) + v.getQuality() - v.getLatency();
    }

    private void applyVoice(String preferred) {
        Voice v = pickVoice(preferred, isOnline());
        if (v != null) tts.setVoice(v);
        tts.setPitch(1.0f);
    }

    private void done(final String id) {
        if (web == null || id == null) return;
        final String safe = id.replaceAll("[^A-Za-z0-9]", "");
        web.post(() -> web.evaluateJavascript(
                "window.__ttsDone && window.__ttsDone('" + safe + "')", null));
    }

    private class Bridge {
        @JavascriptInterface
        public void speak(String text, float rate, String id) {
            if (!ready) { done(id); return; }
            tts.setSpeechRate(rate);
            tts.setPitch(1.0f);
            tts.speak(text, TextToSpeech.QUEUE_FLUSH, new Bundle(), id);
        }

        @JavascriptInterface
        public void stop() {
            if (tts != null) tts.stop();
        }

        // Voice picker for grown-ups.
        @JavascriptInterface
        public String listVoices() {
            JSONArray a = new JSONArray();
            if (!ready) return a.toString();
            Voice cur = tts.getVoice();
            try {
                for (Voice v : tts.getVoices()) {
                    if (!usable(v)) continue;
                    a.put(new JSONObject().put("name", v.getName()).put("quality", v.getQuality())
                            .put("network", v.isNetworkConnectionRequired())
                            .put("current", cur != null && cur.getName().equals(v.getName())));
                }
            } catch (Exception ignored) { }
            return a.toString();
        }

        @JavascriptInterface
        public void chooseVoice(String name) {
            prefs.edit().putString("voice", name).apply();
            runOnUiThread(() -> { if (ready) applyVoice(name); });
        }

        @JavascriptInterface
        public void getMoreVoices() {
            runOnUiThread(() -> {
                try {
                    startActivity(new Intent(TextToSpeech.Engine.ACTION_INSTALL_TTS_DATA).setPackage("com.google.android.tts"));
                } catch (Exception e) {
                    try { startActivity(new Intent("com.android.settings.TTS_SETTINGS")); } catch (Exception ignored) { }
                }
            });
        }

        // Printable activities: Android's print screen (print, or save as PDF).
        @JavascriptInterface
        public void printPage(String jobName) {
            runOnUiThread(() -> {
                try {
                    android.print.PrintManager pm = (android.print.PrintManager) getSystemService(PRINT_SERVICE);
                    String name = jobName == null ? "Bright Steps" : jobName;
                    pm.print(name, web.createPrintDocumentAdapter(name),
                            new android.print.PrintAttributes.Builder()
                                    .setMediaSize(android.print.PrintAttributes.MediaSize.NA_LETTER).build());
                } catch (Exception ignored) { }
            });
        }

        // In-app updates (see Updater). The page only shows these to grown-ups.
        @JavascriptInterface public int appVersion() { return updater.currentVersion(); }
        @JavascriptInterface public void checkForUpdate() { updater.check(); }
        @JavascriptInterface public void installUpdate(String url) { updater.install(url); }
        @JavascriptInterface public int updateProgress() { return updater.progress(); }
        @JavascriptInterface public void openReleasesPage() { updater.openReleasesPage(); }
    }

    @Override
    public void onBackPressed() {
        // Inside a game, Back returns to the home screen; on the home screen it closes the app.
        if (web == null) { super.onBackPressed(); return; }
        web.evaluateJavascript("(window.__back && window.__back()) ? 'yes' : 'no'", value -> {
            if (value == null || !value.contains("yes")) finish();
        });
    }

    @Override
    protected void onPause() {
        super.onPause();
        if (tts != null) tts.stop();
    }

    @Override
    protected void onDestroy() {
        if (tts != null) tts.shutdown();
        if (updater != null) updater.release();
        if (web != null) web.destroy();
        super.onDestroy();
    }
}
