using System;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Windows.Forms;

// Метаданные файла установщика — те же, что у основного exe.
[assembly: AssemblyTitle("LlmSpeedTray")]
[assembly: AssemblyDescription("LlmSpeedTray - token generation speed in the system tray")]
[assembly: AssemblyProduct("LlmSpeedTray")]
[assembly: AssemblyCompany("Alexey Kleymenov. Kazan, RU")]
[assembly: AssemblyCopyright("© Alexey Kleymenov. Kazan, RU")]
[assembly: AssemblyVersion("1.0.0.0")]
[assembly: AssemblyFileVersion("1.0.0.0")]

// Самораспаковывающийся архив LlmSpeedTray.
// Zip-архив приклеен к концу этого exe; здесь мы его находим и распаковываем
// в подпапку "LlmSpeedTray" рядом с самим файлом.
static class Sfx
{
    const string FolderName = "LlmSpeedTray";
    const string ZipMark = "SFX_ARCHIVE_START";

    [STAThread]
    static int Main(string[] args)
    {
        try
        {
            string self = Assembly.GetExecutingAssembly().Location;
            string dir = Path.GetDirectoryName(self);
            string target = Path.Combine(dir, FolderName);

            bool silent = false;
            foreach (string a in args)
            {
                if (a == "/S" || a == "/s" || a == "--silent") silent = true;
            }

            byte[] all = File.ReadAllBytes(self);
            byte[] mark = System.Text.Encoding.ASCII.GetBytes(ZipMark);
            int start = FindLast(all, mark);
            if (start < 0)
            {
                MessageBox.Show("Архив повреждён: не найдена метка данных.",
                    "LlmSpeedTray", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return 1;
            }
            start += mark.Length;

            string zipPath = Path.Combine(Path.GetTempPath(),
                "llmspeedtray_" + Guid.NewGuid().ToString("N") + ".zip");
            using (FileStream fs = new FileStream(zipPath, FileMode.Create))
            {
                fs.Write(all, start, all.Length - start);
            }

            Directory.CreateDirectory(target);
            using (ZipArchive zip = ZipFile.OpenRead(zipPath))
            {
                foreach (ZipArchiveEntry e in zip.Entries)
                {
                    string dest = Path.Combine(target, e.FullName.Replace('/', '\\'));
                    if (e.FullName.EndsWith("/"))
                    {
                        Directory.CreateDirectory(dest);
                        continue;
                    }
                    Directory.CreateDirectory(Path.GetDirectoryName(dest));
                    e.ExtractToFile(dest, true);
                }
            }
            File.Delete(zipPath);

            if (!silent)
            {
                MessageBox.Show("Готово. Программа распакована в папку:\n" + target,
                    "LlmSpeedTray", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
            return 0;
        }
        catch (Exception ex)
        {
            MessageBox.Show("Ошибка распаковки: " + ex.Message,
                "LlmSpeedTray", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
    }

    static int FindLast(byte[] data, byte[] pattern)
    {
        for (int i = data.Length - pattern.Length; i >= 0; i--)
        {
            bool ok = true;
            for (int j = 0; j < pattern.Length; j++)
            {
                if (data[i + j] != pattern[j]) { ok = false; break; }
            }
            if (ok) return i;
        }
        return -1;
    }
}
