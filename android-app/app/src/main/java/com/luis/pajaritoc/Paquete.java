package com.luis.pajaritoc;

import java.io.BufferedInputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.security.MessageDigest;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

/* Utilidades sin dependencias de Android: comparar versiones, comprobar y abrir el paquete. */
final class Paquete {
    interface Avance { void va(int porcentaje); }

    private Paquete() { }

    static boolean esVersion(String v) { return v != null && v.matches("\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}"); }

    static boolean mayor(String a, String b) {
        String[] x = a.split("\\."), y = b.split("\\.");
        for (int i = 0; i < 3; i++) {
            int d = Integer.parseInt(x[i]) - Integer.parseInt(y[i]);
            if (d != 0) return d > 0;
        }
        return false;
    }

    /* Copia a un archivo y exige el tamaño y la huella anunciados */
    static void guardar(InputStream in, File f, long bytes, String sha256, Avance avance) throws Exception {
        MessageDigest md = MessageDigest.getInstance("SHA-256");
        long total = 0;
        int ultimo = -1;
        try (OutputStream o = new FileOutputStream(f)) {
            byte[] b = new byte[32768];
            int k;
            while ((k = in.read(b)) > 0) {
                total += k;
                if (total > bytes) throw new IOException("tamaño");
                o.write(b, 0, k);
                md.update(b, 0, k);
                int p = (int) (total * 100 / bytes);
                if (p != ultimo) { ultimo = p; avance.va(p); }
            }
        }
        StringBuilder h = new StringBuilder();
        for (byte x : md.digest()) h.append(String.format("%02x", x & 255));
        if (total != bytes || !h.toString().equalsIgnoreCase(sha256)) { f.delete(); throw new IOException("huella"); }
    }

    static void abrir(File zip, File destino) throws IOException {
        String raiz = destino.getCanonicalPath() + File.separator;
        if (!destino.isDirectory() && !destino.mkdirs()) throw new IOException("carpeta");
        try (ZipInputStream z = new ZipInputStream(new BufferedInputStream(new FileInputStream(zip)))) {
            byte[] b = new byte[32768];
            ZipEntry e;
            while ((e = z.getNextEntry()) != null) {
                File f = new File(destino, e.getName());
                if (!(f.getCanonicalPath() + (e.isDirectory() ? File.separator : "")).startsWith(raiz)) throw new IOException("ruta");
                if (e.isDirectory()) { f.mkdirs(); continue; }
                File p = f.getParentFile();
                if (p != null) p.mkdirs();
                try (OutputStream o = new FileOutputStream(f)) {
                    int k;
                    while ((k = z.read(b)) > 0) o.write(b, 0, k);
                }
            }
        }
        for (String n : new String[]{"index.html", "index1.html", "index2.html", "index3.html", "version.json"})
            if (!new File(destino, n).isFile()) throw new IOException("falta " + n);
    }

    static void borrar(File f) {
        File[] h = f.listFiles();
        if (h != null) for (File x : h) borrar(x);
        f.delete();
    }
}
