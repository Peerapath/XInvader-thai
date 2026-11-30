using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using Mono.Cecil;
using Mono.Cecil.Cil;

namespace XInvaderThaiSetup
{
    // Installs the X Invader Thai mod: adds four calls into the game's Assembly-CSharp.dll (see Hooks in
    // the mod) and copies XInvaderThai.dll next to it. Keeps the original DLL and restores it on uninstall.
    // Writes only inside the game folder. No network, no registry, no admin rights.
    internal static class Program
    {
        private const string ModAssembly = "XInvaderThai";
        private const string HooksType = "XInvaderThai.Hooks";

        private static string _gameDir, _modDir, _managed, _gameDll, _modDll, _backupDir, _backupDll, _backupHash;

        private static int Main(string[] args)
        {
            string command = args.Length > 0 ? args[0].ToLowerInvariant() : null;
            bool interactive = command == null;
            int code;
            try
            {
                Locate(args.Length > 1 ? args[1] : null);
                if (interactive)
                {
                    Console.WriteLine("X Invader Thai mod " + typeof(Program).Assembly.GetName().Version.ToString(3));
                    Console.WriteLine("Game folder: " + _gameDir);
                    Console.WriteLine();
                    Console.WriteLine("  1  Install / update the Thai mod");
                    Console.WriteLine("  2  Uninstall (restore the original game files)");
                    Console.Write("Choose 1 or 2, then press Enter: ");
                    string answer = (Console.ReadLine() ?? "").Trim();
                    command = answer == "1" ? "install" : answer == "2" ? "uninstall" : null;
                }
                switch (command)
                {
                    case "install": Install(); code = 0; break;
                    case "uninstall": Uninstall(); code = 0; break;
                    case "status": code = Status(); break;
                    default: Console.WriteLine("Nothing done. Usage: XInvaderThaiSetup install|uninstall|status [game folder]"); code = 2; break;
                }
            }
            catch (Exception e)
            {
                Console.WriteLine();
                Console.WriteLine("FAILED: " + e.Message);
                Console.WriteLine("The game files were not changed, or were restored. Details:");
                Console.WriteLine(e);
                code = 1;
            }
            if (interactive)
            {
                Console.WriteLine();
                Console.Write("Press Enter to close.");
                Console.ReadLine();
            }
            return code;
        }

        private static void Locate(string gameDir)
        {
            _modDir = Path.GetDirectoryName(typeof(Program).Assembly.Location);
            _gameDir = Path.GetFullPath(gameDir ?? Path.Combine(_modDir, ".."));
            _managed = Path.Combine(_gameDir, "X Invader_Data", "Managed");
            _gameDll = Path.Combine(_managed, "Assembly-CSharp.dll");
            if (!File.Exists(Path.Combine(_gameDir, "X Invader.exe")) || !File.Exists(_gameDll))
            {
                throw new FileNotFoundException(
                    "X Invader was not found. Put the XInvaderThai folder inside the game folder " +
                    "(next to \"X Invader.exe\") and run XInvaderThaiSetup.exe from there.");
            }
            _modDir = Path.Combine(_gameDir, "XInvaderThai");
            _modDll = Path.Combine(_managed, ModAssembly + ".dll");
            _backupDir = Path.Combine(_modDir, "backup");
            _backupDll = Path.Combine(_backupDir, "Assembly-CSharp.dll");
            _backupHash = _backupDll + ".sha256";
        }

        private static string Sha256(string path)
        {
            using (var sha = SHA256.Create())
            using (FileStream stream = File.OpenRead(path))
            {
                return BitConverter.ToString(sha.ComputeHash(stream)).Replace("-", "").ToLowerInvariant();
            }
        }

        private static ModuleDefinition Read(string path, string searchDir)
        {
            var resolver = new DefaultAssemblyResolver();
            resolver.AddSearchDirectory(searchDir);
            return ModuleDefinition.ReadModule(new MemoryStream(File.ReadAllBytes(path)),
                new ReaderParameters { AssemblyResolver = resolver, ReadingMode = ReadingMode.Immediate });
        }

        private static bool IsPatched(string path)
        {
            using (ModuleDefinition module = Read(path, _managed))
            {
                return module.AssemblyReferences.Any(r => r.Name == ModAssembly);
            }
        }

        private static void ReplaceFile(string source, string target)
        {
            string temp = target + ".xinvaderthai-tmp";
            File.Copy(source, temp, true);
            if (File.Exists(target))
            {
                File.Replace(temp, target, null);
            }
            else
            {
                File.Move(temp, target);
            }
        }

        private static int Status()
        {
            bool patched = IsPatched(_gameDll);
            Console.WriteLine("Assembly-CSharp.dll patched: " + patched);
            Console.WriteLine("XInvaderThai.dll in Managed: " + File.Exists(_modDll));
            Console.WriteLine("Backup: " + (File.Exists(_backupDll) ? _backupDll : "none"));
            return patched ? 0 : 3;
        }

        private static void Install()
        {
            string payload = Path.Combine(_modDir, ModAssembly + ".dll");
            if (!File.Exists(payload))
            {
                throw new FileNotFoundException("XInvaderThai.dll is missing from the XInvaderThai folder", payload);
            }
            if (!File.Exists(Path.Combine(_modDir, "th.json")))
            {
                throw new FileNotFoundException("th.json is missing from the XInvaderThai folder");
            }

            // The original game DLL: the backup if the game is already patched, otherwise the current file
            // (a game update replaces the DLL, so a fresh unpatched file always becomes the new backup).
            string original;
            if (IsPatched(_gameDll))
            {
                if (!File.Exists(_backupDll) || !File.Exists(_backupHash) || Sha256(_backupDll) != File.ReadAllText(_backupHash).Trim())
                {
                    throw new InvalidOperationException(
                        "Assembly-CSharp.dll is already patched but the original backup is missing or damaged. " +
                        "In Steam use Properties > Installed Files > Verify integrity of game files, then run this again.");
                }
                original = _backupDll;
                Console.WriteLine("Already installed: updating from the original backup.");
            }
            else
            {
                Directory.CreateDirectory(_backupDir);
                ReplaceFile(_gameDll, _backupDll);
                File.WriteAllText(_backupHash, Sha256(_gameDll));
                original = _backupDll;
                Console.WriteLine("Original Assembly-CSharp.dll saved to " + _backupDll);
            }

            string patchedTemp = Path.Combine(_backupDir, "Assembly-CSharp.patched.tmp");
            using (ModuleDefinition hooks = Read(payload, _managed))
            using (ModuleDefinition game = Read(original, _managed))
            {
                TypeDefinition hooksType = hooks.GetType(HooksType) ?? throw new InvalidOperationException("Hooks type missing from XInvaderThai.dll");
                Patch(game, hooksType);
                game.Write(patchedTemp);
            }
            if (!IsPatched(patchedTemp))
            {
                throw new InvalidOperationException("patched DLL failed verification");
            }
            ReplaceFile(payload, _modDll);
            ReplaceFile(patchedTemp, _gameDll);
            File.Delete(patchedTemp);
            Console.WriteLine("Installed. Start the game, open Settings and pick the language \"Thai\" with the arrows.");
        }

        private static void Uninstall()
        {
            if (IsPatched(_gameDll))
            {
                if (!File.Exists(_backupDll))
                {
                    throw new InvalidOperationException(
                        "No backup of the original Assembly-CSharp.dll. In Steam use Verify integrity of game files instead.");
                }
                string expected = File.Exists(_backupHash) ? File.ReadAllText(_backupHash).Trim() : null;
                if (expected != null && Sha256(_backupDll) != expected)
                {
                    throw new InvalidOperationException("The backup is damaged. In Steam use Verify integrity of game files instead.");
                }
                ReplaceFile(_backupDll, _gameDll);
                Console.WriteLine("Original Assembly-CSharp.dll restored (SHA-256 " + Sha256(_gameDll) + ").");
            }
            else
            {
                Console.WriteLine("Assembly-CSharp.dll is not patched; leaving it as it is.");
            }
            if (File.Exists(_modDll))
            {
                File.Delete(_modDll);
                Console.WriteLine("Removed " + _modDll);
            }
            Console.WriteLine("Uninstalled. You can delete the XInvaderThai folder now.");
        }

        private sealed class Hook
        {
            public string Type, Method, HookMethod;
            public bool ReturnsString;
        }

        private static readonly Hook[] Hooks =
        {
            new Hook { Type = "Infinity_mode_data_manager", Method = "Awake", HookMethod = "Init" },
            new Hook { Type = "Infinity_mode_data_manager", Method = "Get_langage_id", HookMethod = "LanguageColumn", ReturnsString = true },
            new Hook { Type = "Infinity_mode_data_manager", Method = "Return_language_code", HookMethod = "DialogueCode", ReturnsString = true },
            new Hook { Type = "Dialogue_localizer", Method = "Return_language_code", HookMethod = "DialogueCode", ReturnsString = true },
        };

        private static void Patch(ModuleDefinition game, TypeDefinition hooksType)
        {
            foreach (Hook hook in Hooks)
            {
                TypeDefinition type = game.GetType(hook.Type) ?? throw new InvalidOperationException("game type not found: " + hook.Type);
                MethodDefinition[] found = type.Methods.Where(m => m.Name == hook.Method && m.HasBody &&
                    (hook.ReturnsString
                        ? m.Parameters.Count == 1 && m.Parameters[0].ParameterType.FullName == "System.String" && m.ReturnType.FullName == "System.String"
                        : m.Parameters.Count == 0)).ToArray();
                if (found.Length != 1)
                {
                    throw new InvalidOperationException($"{hook.Type}.{hook.Method}: expected one method, found {found.Length}. Is this a new game version?");
                }
                MethodDefinition target = found[0];
                MethodDefinition hookDef = hooksType.Methods.Single(m => m.Name == hook.HookMethod);
                MethodReference call = game.ImportReference(hookDef);
                ILProcessor il = target.Body.GetILProcessor();
                Instruction first = target.Body.Instructions[0];
                var added = new List<Instruction>();
                if (hook.ReturnsString)
                {
                    // string r = Hooks.X(language); if (r != null) return r;
                    Instruction pop = il.Create(OpCodes.Pop);
                    added.Add(il.Create(target.IsStatic ? OpCodes.Ldarg_0 : OpCodes.Ldarg_1));
                    added.Add(il.Create(OpCodes.Call, call));
                    added.Add(il.Create(OpCodes.Dup));
                    added.Add(il.Create(OpCodes.Brfalse, pop));
                    added.Add(il.Create(OpCodes.Ret));
                    added.Add(pop);
                }
                else
                {
                    added.Add(il.Create(OpCodes.Call, call));
                }
                foreach (Instruction instruction in added)
                {
                    il.InsertBefore(first, instruction);
                }
                target.Body.MaxStackSize = Math.Max(target.Body.MaxStackSize, 2);
                Console.WriteLine($"  hooked {hook.Type}.{hook.Method}");
            }
        }
    }
}
