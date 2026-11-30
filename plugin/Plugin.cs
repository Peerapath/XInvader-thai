using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace XInvaderThai
{
    // Entry points called from the game's Assembly-CSharp.dll, which the installer patches with Mono.Cecil:
    //   Infinity_mode_data_manager.Awake            -> Hooks.Init()
    //   Infinity_mode_data_manager.Get_langage_id   -> Hooks.LanguageColumn(language), used when not null
    //   *.Return_language_code (two classes)        -> Hooks.DialogueCode(language), used when not null
    // Every hook catches its own exceptions and returns null, so the game falls back to its own behaviour.
    public static class Hooks
    {
        public static void Init()
        {
            try
            {
                Plugin.Init();
            }
            catch (Exception e)
            {
                Plugin.Error("Init failed", e);
            }
        }

        private static string _lastLanguage;

        public static string LanguageColumn(string language)
        {
            try
            {
                Plugin.Init();
                if (language != _lastLanguage)
                {
                    _lastLanguage = language;  // the player switched language: swap the hard-coded labels too
                    UiText.Refresh();
                }
                if (!Plugin.Ready || !Plugin.IsThai(language) || ThaiBG.Failed)
                {
                    return null;
                }
                ThaiBG.Ensure();
                return Plugin.ThaiColumn;
            }
            catch (Exception e)
            {
                ThaiBG.Failed = true;
                Plugin.Error("Could not put Thai into the database, showing English", e);
                return Plugin.EnglishColumn;
            }
        }

        public static string DialogueCode(string language)
        {
            try
            {
                Plugin.Init();
                if (!Plugin.Ready || !Plugin.IsThai(language))
                {
                    return null;
                }
                ThaiDialogue.Ensure();
                Plugin.Debug($"DialogueCode({language}) -> {Plugin.DialogueCode}");
                return Plugin.DialogueCode;
            }
            catch (Exception e)
            {
                Plugin.Error("DialogueCode failed", e);
                return null;
            }
        }
    }

    internal static class Plugin
    {
        internal const string Version = "1.0.0";

        // The game's own name for the language (saved by Easy Save as "Language").
        internal const string Language = "Thai";
        // BGDatabase column that holds Thai while the game runs. Russian is in every text table but the game
        // never shows it (it is not in Settings_static_data.support_languages), so the column is free.
        internal const string ThaiColumn = "t_russian";
        internal const string EnglishColumn = "t_english";
        // Dialogue System language code; fields are "th" and "Display Name th".
        internal const string DialogueCode = "th";

        internal static string Dir;
        internal static float FontScale = 1f;
        internal static bool DumpText;
        internal static bool Ready;
        private static bool _started;
        private static StreamWriter _log;

        internal static void Init()
        {
            if (_started)
            {
                return;
            }
            _started = true;
            Dir = Path.Combine(Path.GetDirectoryName(Application.dataPath) ?? ".", "XInvaderThai");
            try
            {
                _log = new StreamWriter(Path.Combine(Dir, "XInvaderThai.log"), false, new UTF8Encoding(false)) { AutoFlush = true };
            }
            catch (Exception e)
            {
                UnityEngine.Debug.LogWarning("[XInvaderThai] no log file: " + e.Message);
            }
            ReadConfig();
            ThaiData.Init();
            AddLanguage();
            SceneManager.sceneLoaded += OnSceneLoaded;
            Ready = ThaiData.Loaded;
            if (Ready)
            {
                FitGuard.Create();
            }
            if (DumpText)
            {
                DebugKeys.Create();
            }
            Info($"XInvaderThai {Version} in {Dir}; build {ThaiData.BuildId}, font scale {FontScale}, dump {DumpText}");
        }

        // config.ini: FontScale = 1.0 / DumpText = false
        private static void ReadConfig()
        {
            string path = Path.Combine(Dir, "config.ini");
            if (!File.Exists(path))
            {
                return;
            }
            foreach (string raw in TextFile.Read(path).Split('\n'))
            {
                string line = raw.Trim();
                int eq = line.IndexOf('=');
                if (line.StartsWith("#") || line.StartsWith(";") || eq < 0)
                {
                    continue;
                }
                string key = line.Substring(0, eq).Trim();
                string value = line.Substring(eq + 1).Trim();
                if (key == "FontScale" && float.TryParse(value, System.Globalization.NumberStyles.Float,
                        System.Globalization.CultureInfo.InvariantCulture, out float scale))
                {
                    FontScale = Mathf.Clamp(scale, 0.5f, 1.5f);
                }
                else if (key == "DumpText")
                {
                    DumpText = value.Equals("true", StringComparison.OrdinalIgnoreCase);
                }
            }
        }

        // The settings screen cycles through this array with the left/right arrows.
        private static void AddLanguage()
        {
            if (!ThaiData.Loaded)
            {
                return;
            }
            string[] langs = Settings_static_data.support_languages;
            if (!langs.Contains(Language))
            {
                Settings_static_data.support_languages = langs.Concat(new[] { Language }).ToArray();
            }
        }

        internal static bool IsThai(string language)
        {
            if (language == Language)
            {
                return true;
            }
            return language == "System" && Application.systemLanguage == SystemLanguage.Thai;
        }

        private static void OnSceneLoaded(Scene scene, LoadSceneMode mode)
        {
            try
            {
                if (DumpText)
                {
                    Dump.Write();
                }
                if (!Ready)
                {
                    return;
                }
                ThaiFont.AttachToAll();
                Debug($"scene {scene.name}: lang {Settings_static_data.lang}, dialogue language {PixelCrushers.DialogueSystem.Localization.language}");
                if (IsThai(Settings_static_data.lang))
                {
                    ThaiDialogue.Ensure();
                    // The game sets the dialogue language only on some screens; keep it on Thai.
                    if (PixelCrushers.DialogueSystem.DialogueManager.hasInstance &&
                        PixelCrushers.DialogueSystem.Localization.language != DialogueCode)
                    {
                        PixelCrushers.DialogueSystem.DialogueManager.SetLanguage(DialogueCode);
                    }
                }
                UiText.Refresh();
                LanguageButton.TryAdd();
            }
            catch (Exception e)
            {
                Error("sceneLoaded failed", e);
            }
        }

        internal static void Info(string message)
        {
            _log?.WriteLine("[Info] " + message);
            UnityEngine.Debug.Log("[XInvaderThai] " + message);
        }

        internal static void Debug(string message)
        {
            if (DumpText)
            {
                _log?.WriteLine("[Debug] " + message);
            }
        }

        internal static void Warn(string message)
        {
            _log?.WriteLine("[Warn] " + message);
            UnityEngine.Debug.LogWarning("[XInvaderThai] " + message);
        }

        internal static void Error(string message, Exception e = null)
        {
            string text = e == null ? message : message + ": " + e;
            _log?.WriteLine("[Error] " + text);
            UnityEngine.Debug.LogError("[XInvaderThai] " + text);
        }
    }
}
