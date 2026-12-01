package com.brightsteps.app;

import android.app.Activity;
import android.app.DownloadManager;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.database.Cursor;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.Settings;
import android.webkit.WebView;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.File;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;

/**
 * In-app updates from this app's GitHub releases.
 *
 * check():   asks GitHub for the latest release ("build-N") and reports it to the page.
 * install(): downloads that release's APK with Android's DownloadManager, then opens
 *            Android's installer. Android only accepts it as an update because every
 *            build is signed with the same key, so progress is kept.
 * Results go to the page as window.__updateInfo({...}) and window.__updateState({...}).
 */
class Updater {
    private static final String API =
            "https://api.github.com/repos/Slickhoz-bit/ABC-Game/releases/latest";
    // Only ever download APKs published from this repository.
    static final String ALLOWED_PREFIX =
            "https://github.com/Slickhoz-bit/ABC-Game/releases/download/";
    static final String RELEASES_PAGE =
            "https://github.com/Slickhoz-bit/ABC-Game/releases/latest";
    private static final String FILE_NAME = "BrightSteps-update.apk";

    private final Activity activity;
    private final WebView web;
    private long downloadId = -1;
    private BroadcastReceiver receiver;

    Updater(Activity activity, WebView web) {
        this.activity = activity;
        this.web = web;
    }

    int currentVersion() {
        try {
            return (int) activity.getPackageManager()
                    .getPackageInfo(activity.getPackageName(), 0).getLongVersionCode();
        } catch (Exception e) {
            return 0;
        }
    }

    private void send(String fn, JSONObject data) {
        final String js = "window." + fn + " && window." + fn + "(" + data.toString() + ")";
        web.post(() -> web.evaluateJavascript(js, null));
    }

    private void state(String s) {
        try { send("__updateState", new JSONObject().put("state", s)); } catch (Exception ignored) { }
    }

    void check() {
        new Thread(() -> {
            JSONObject out = new JSONObject();
            try {
                HttpURLConnection c = (HttpURLConnection) new URL(API).openConnection();
                c.setRequestProperty("Accept", "application/vnd.github+json");
                c.setConnectTimeout(10000);
                c.setReadTimeout(15000);
                if (c.getResponseCode() != 200) throw new Exception("HTTP " + c.getResponseCode());
                StringBuilder sb = new StringBuilder();
                try (BufferedReader r = new BufferedReader(new InputStreamReader(c.getInputStream(), "UTF-8"))) {
                    String line;
                    while ((line = r.readLine()) != null) sb.append(line);
                }
                JSONObject rel = new JSONObject(sb.toString());
                int latest = Integer.parseInt(rel.getString("tag_name").replaceAll("[^0-9]", ""));
                String url = "";
                JSONArray assets = rel.getJSONArray("assets");
                for (int i = 0; i < assets.length(); i++) {
                    JSONObject a = assets.getJSONObject(i);
                    String u = a.optString("browser_download_url", "");
                    if (a.optString("name", "").endsWith(".apk") && u.startsWith(ALLOWED_PREFIX)) { url = u; break; }
                }
                out.put("ok", true).put("latest", latest).put("current", currentVersion()).put("url", url);
            } catch (Exception e) {
                try { out.put("ok", false).put("current", currentVersion()); } catch (Exception ignored) { }
            }
            send("__updateInfo", out);
        }).start();
    }

    void install(String url) {
        if (url == null || !url.startsWith(ALLOWED_PREFIX)) { state("error"); return; }
        // Android asks once for permission to install apps from Bright Steps.
        if (!activity.getPackageManager().canRequestPackageInstalls()) {
            activity.runOnUiThread(() -> {
                try {
                    activity.startActivity(new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                            Uri.parse("package:" + activity.getPackageName())));
                } catch (Exception ignored) { }
            });
            state("needPermission");
            return;
        }
        try {
            File old = new File(activity.getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS), FILE_NAME);
            if (old.exists()) old.delete();
            DownloadManager dm = (DownloadManager) activity.getSystemService(Context.DOWNLOAD_SERVICE);
            DownloadManager.Request rq = new DownloadManager.Request(Uri.parse(url))
                    .setTitle("Bright Steps update")
                    .setMimeType("application/vnd.android.package-archive")
                    .setDestinationInExternalFilesDir(activity, Environment.DIRECTORY_DOWNLOADS, FILE_NAME)
                    .setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE);
            registerReceiver();
            downloadId = dm.enqueue(rq);
            state("downloading");
        } catch (Exception e) {
            state("error");
        }
    }

    /** Percent downloaded, or -1 if unknown. */
    int progress() {
        if (downloadId < 0) return -1;
        DownloadManager dm = (DownloadManager) activity.getSystemService(Context.DOWNLOAD_SERVICE);
        try (Cursor c = dm.query(new DownloadManager.Query().setFilterById(downloadId))) {
            if (c == null || !c.moveToFirst()) return -1;
            long done = c.getLong(c.getColumnIndexOrThrow(DownloadManager.COLUMN_BYTES_DOWNLOADED_SO_FAR));
            long total = c.getLong(c.getColumnIndexOrThrow(DownloadManager.COLUMN_TOTAL_SIZE_BYTES));
            return total > 0 ? (int) (done * 100 / total) : -1;
        } catch (Exception e) {
            return -1;
        }
    }

    void openReleasesPage() {
        activity.runOnUiThread(() -> {
            try {
                activity.startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(RELEASES_PAGE)));
            } catch (Exception ignored) { }
        });
    }

    private void registerReceiver() {
        if (receiver != null) return;
        receiver = new BroadcastReceiver() {
            @Override
            public void onReceive(Context ctx, Intent intent) {
                long id = intent.getLongExtra(DownloadManager.EXTRA_DOWNLOAD_ID, -1);
                if (id != downloadId) return;
                DownloadManager dm = (DownloadManager) activity.getSystemService(Context.DOWNLOAD_SERVICE);
                boolean ok = false;
                try (Cursor c = dm.query(new DownloadManager.Query().setFilterById(id))) {
                    if (c != null && c.moveToFirst()) {
                        ok = c.getInt(c.getColumnIndexOrThrow(DownloadManager.COLUMN_STATUS))
                                == DownloadManager.STATUS_SUCCESSFUL;
                    }
                } catch (Exception ignored) { }
                Uri apk = ok ? dm.getUriForDownloadedFile(id) : null;
                if (apk == null) { state("error"); return; }
                try {
                    Intent in = new Intent(Intent.ACTION_VIEW)
                            .setDataAndType(apk, "application/vnd.android.package-archive")
                            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
                    activity.startActivity(in);
                    state("installing");
                } catch (Exception e) {
                    state("error");
                }
            }
        };
        IntentFilter f = new IntentFilter(DownloadManager.ACTION_DOWNLOAD_COMPLETE);
        if (Build.VERSION.SDK_INT >= 33) {
            activity.registerReceiver(receiver, f, Context.RECEIVER_EXPORTED);
        } else {
            activity.registerReceiver(receiver, f);
        }
    }

    void release() {
        if (receiver != null) {
            try { activity.unregisterReceiver(receiver); } catch (Exception ignored) { }
            receiver = null;
        }
    }
}
