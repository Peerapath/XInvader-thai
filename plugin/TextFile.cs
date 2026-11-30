using System.IO;
using System.Text;

namespace XInvaderThai
{
    // The game's mscorlib is stripped: File.ReadAllText(path, encoding), ReadAllLines and friends are gone.
    internal static class TextFile
    {
        private static readonly Encoding Utf8 = new UTF8Encoding(false);

        internal static string Read(string path)
        {
            using (var reader = new StreamReader(new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite), Utf8, true))
            {
                return reader.ReadToEnd();
            }
        }

        internal static void Write(string path, string text)
        {
            using (var writer = new StreamWriter(new FileStream(path, FileMode.Create, FileAccess.Write), Utf8))
            {
                writer.Write(text);
            }
        }
    }
}
