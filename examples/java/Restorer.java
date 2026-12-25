import com.sun.jna.Library;
import com.sun.jna.Native;
import com.sun.jna.Pointer;
import java.util.Map;

/** CunCAPU for Java 11+ and Android, through JNA (net.java.dev.jna:jna) and the Rust library (libcuncapu.so, cuncapu.dll of the release). */
public final class Restorer implements AutoCloseable {
    interface Lib extends Library {
        Lib IT = Native.load("cuncapu", Lib.class, Map.of(Library.OPTION_STRING_ENCODING, "UTF-8"));
        Pointer cuncapu_load(String path);
        Pointer cuncapu_restore(Pointer model, String text, String mode);
        void cuncapu_free(Pointer model);
        void cuncapu_free_text(Pointer text);
    }

    private Pointer model;

    /** path: an .onnx file with its vocabulary beside it, or their folder. On Android copy the assets to getFilesDir() first. */
    public Restorer(String path) {
        model = Lib.IT.cuncapu_load(path);
        if (model == null) throw new IllegalArgumentException("no CunCAPU model: " + path);
    }

    public synchronized String restore(String text, String mode) {
        if (model == null) throw new IllegalStateException("closed");
        Pointer result = Lib.IT.cuncapu_restore(model, text, mode);
        if (result == null) throw new IllegalArgumentException("the text could not be read");
        try {
            return result.getString(0, "UTF-8");
        } finally {
            Lib.IT.cuncapu_free_text(result);
        }
    }

    @Override
    public synchronized void close() {
        Lib.IT.cuncapu_free(model);
        model = null;
    }

    // java -Djna.library.path=<folder of the library> -cp .:jna.jar Restorer <model folder> [text]
    public static void main(String[] args) throws Exception {
        try (var model = new Restorer(args[0])) {
            new java.io.PrintStream(System.out, true, "UTF-8").println(model.restore(args.length > 1 ? args[1] : "hà nội là thủ đô của việt nam bạn đã đến đó chưa", "restore"));
        }
    }
}
