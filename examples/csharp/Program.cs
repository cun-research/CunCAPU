// dotnet run -- <model folder> [text]      with the library on the search path: LD_LIBRARY_PATH, on Windows PATH
Console.OutputEncoding = System.Text.Encoding.UTF8;
using var model = new Restorer(args[0]);
Console.WriteLine(model.Restore(args.Length > 1 ? args[1] : "hà nội là thủ đô của việt nam bạn đã đến đó chưa"));
