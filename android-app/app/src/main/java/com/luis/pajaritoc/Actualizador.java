package com.luis.pajaritoc;

import android.content.Context;
import android.content.SharedPreferences;
import android.webkit.JavascriptInterface;

import androidx.webkit.WebViewAssetLoader;

import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;

/* Actualiza el contenido de la app (la web) sin reinstalarla: baja el paquete de la última
   publicación, comprueba su huella, lo guarda y lo usa en lugar del que venía instalado.
   Si una versión descargada no llega a arrancar, la próxima vez se vuelve a la instalada. */
final class Actualizador {
    private static final String BASE = "https://github.com/la86926/chess/releases/download/apk-latest/";

    private final MainActivity act;
    private final SharedPreferences prefs;
    private final WebViewAssetLoader.PathHandler instalada;
    private volatile WebViewAssetLoader.PathHandler descargada;
    private volatile String version;
    private volatile JSONObject info;
    private volatile boolean ocupado;

    Actualizador(MainActivity a) {
        act = a;
        prefs = a.getSharedPreferences("contenido", Context.MODE_PRIVATE);
        instalada = new WebViewAssetLoader.AssetsPathHandler(a);
        String base = "0.0.0";
        try (InputStream in = a.getAssets().open("version.json")) {
            base = new JSONObject(texto(in)).getString("v");
        } catch (Exception e) { /* sin dato: cualquier descarga es más nueva */ }
        version = base;
        String v = prefs.getString("version", "");
        boolean sirve = Paquete.esVersion(v) && Paquete.mayor(v, base) && !prefs.getBoolean("sinArrancar", false)
                && new File(carpeta(v), "index.html").isFile();
        if (sirve) {
            version = v;
            descargada = new WebViewAssetLoader.InternalStoragePathHandler(a, carpeta(v));
        } else if (!v.isEmpty()) {
            prefs.edit().clear().apply();
        }
        limpiar(sirve ? v : "");
    }

    private File raiz() { return new File(act.getFilesDir(), "contenido"); }
    private File carpeta(String v) { return new File(raiz(), v); }

    private void limpiar(String conservar) {
        File[] h = raiz().listFiles();
        if (h != null) for (File f : h) if (!f.getName().equals(conservar)) Paquete.borrar(f);
    }

    WebViewAssetLoader.PathHandler archivos() {
        return ruta -> {
            WebViewAssetLoader.PathHandler d = descargada;
            return (d != null ? d : instalada).handle(ruta);
        };
    }

    private void avisa(String estado, String dato) {
        final String js = "window.pcActualizacion&&pcActualizacion(" + JSONObject.quote(estado) + "," + JSONObject.quote(dato) + ")";
        act.runOnUiThread(() -> act.ejecutar(js));
    }

    @JavascriptInterface
    public void buscar() {
        if (ocupado) return;
        new Thread(() -> {
            try {
                HttpURLConnection c = conectar(BASE + "app-version.json");
                JSONObject j;
                try (InputStream in = c.getInputStream()) { j = new JSONObject(texto(in)); } finally { c.disconnect(); }
                String v = j.getString("v");
                if (Paquete.esVersion(v) && Paquete.mayor(v, version)) { info = j; avisa("hay", j.toString()); }
                else avisa("aldia", "");
            } catch (Exception e) { /* sin internet: no se molesta */ }
        }).start();
    }

    @JavascriptInterface
    public void actualizar() {
        final JSONObject j = info;
        if (j == null) return;
        synchronized (this) { if (ocupado) return; ocupado = true; }
        new Thread(() -> {
            File zip = new File(act.getCacheDir(), "contenido.zip");
            try {
                String v = j.getString("v");
                File nueva = carpeta(v);
                Paquete.borrar(nueva);
                HttpURLConnection c = conectar(BASE + "ChessDeL-web.zip");
                try (InputStream in = c.getInputStream()) {
                    Paquete.guardar(in, zip, j.getLong("bytes"), j.getString("sha256"), p -> avisa("baja", String.valueOf(p)));
                } finally { c.disconnect(); }
                Paquete.abrir(zip, nueva);
                if (!prefs.edit().putString("version", v).putBoolean("sinArrancar", true).commit()) throw new IOException("ajustes");
                descargada = new WebViewAssetLoader.InternalStoragePathHandler(act, nueva);
                version = v;
                info = null;
                act.runOnUiThread(act::recargar);
            } catch (Exception e) {
                avisa("error", "");
            } finally {
                zip.delete();
                ocupado = false;
            }
        }).start();
    }

    /* La página terminó de cargar: la versión descargada sirve */
    /* existe desde la 2.1.13: así la web sabe que esta app deja elegir una foto para el fondo */
    @JavascriptInterface
    public boolean fotos() { return true; }

    @JavascriptInterface
    public void listo() { prefs.edit().putBoolean("sinArrancar", false).apply(); }

    private static HttpURLConnection conectar(String u) throws IOException {
        HttpURLConnection c = (HttpURLConnection) new URL(u).openConnection();
        c.setConnectTimeout(15000);
        c.setReadTimeout(30000);
        c.setUseCaches(false);
        if (c.getResponseCode() != 200) { c.disconnect(); throw new IOException("respuesta"); }
        return c;
    }

    private static String texto(InputStream in) throws IOException {
        ByteArrayOutputStream o = new ByteArrayOutputStream();
        byte[] b = new byte[4096];
        int k;
        while ((k = in.read(b)) > 0) { o.write(b, 0, k); if (o.size() > 65536) throw new IOException("largo"); }
        return o.toString("UTF-8");
    }
}
