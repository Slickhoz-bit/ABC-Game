package com.brightsteps.app;

import android.Manifest;
import android.app.Activity;
import android.content.pm.PackageManager;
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
        tts.setOnUtteranceProgressListener(new UtteranceProgressListener() {
            @Override public void onStart(String id) { }
            @Override public void onDone(String id) { done(id); }
            @Override public void onError(String id) { done(id); }
            @Override public void onStop(String id, boolean interrupted) { done(id); }
        });
        ready = true;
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
            tts.setPitch(1.1f);
            tts.speak(text, TextToSpeech.QUEUE_FLUSH, new Bundle(), id);
        }

        @JavascriptInterface
        public void stop() {
            if (tts != null) tts.stop();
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
