using System.Runtime.InteropServices;

/// <summary>CunCAPU for .NET: the Rust library (cuncapu.dll, libcuncapu.so of the release) beside the program.</summary>
public sealed class Restorer : IDisposable
{
    [DllImport("cuncapu")] static extern IntPtr cuncapu_load([MarshalAs(UnmanagedType.LPUTF8Str)] string path);
    [DllImport("cuncapu")] static extern IntPtr cuncapu_restore(IntPtr model, [MarshalAs(UnmanagedType.LPUTF8Str)] string text, [MarshalAs(UnmanagedType.LPUTF8Str)] string? mode);
    [DllImport("cuncapu")] static extern void cuncapu_free(IntPtr model);
    [DllImport("cuncapu")] static extern void cuncapu_free_text(IntPtr text);

    IntPtr model;

    /// <param name="path">An .onnx file with its vocabulary beside it, or their folder.</param>
    public Restorer(string path)
    {
        model = cuncapu_load(path);
        if (model == IntPtr.Zero) throw new FileNotFoundException("no CunCAPU model", path);
    }

    /// <summary>One thread at a time; make one object per thread.</summary>
    public string Restore(string text, string mode = "restore")
    {
        ObjectDisposedException.ThrowIf(model == IntPtr.Zero, this);
        var result = cuncapu_restore(model, text, mode);
        if (result == IntPtr.Zero) throw new ArgumentException("the text could not be read");
        try { return Marshal.PtrToStringUTF8(result)!; }
        finally { cuncapu_free_text(result); }
    }

    public void Dispose()
    {
        cuncapu_free(model);
        model = IntPtr.Zero;
        GC.SuppressFinalize(this);
    }

    ~Restorer() => cuncapu_free(model);
}
