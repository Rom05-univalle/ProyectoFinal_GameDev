using UnityEngine;

namespace LineaDeRuptura.UI
{
    public enum DisplayModeOption
    {
        ExclusiveFullScreen = 0,
        FullScreenWindow = 1,
        Windowed = 2
    }

    public static class DisplaySettings
    {
        private const string ModeKey = "campaign.options.displayMode";
        public static DisplayModeOption CurrentMode { get; private set; } = DisplayModeOption.FullScreenWindow;

#if !UNITY_EDITOR
        private const string WidthKey = "campaign.options.windowWidth";
        private const string HeightKey = "campaign.options.windowHeight";
        private const double ResizeSettleSeconds = 0.35;
        private static Vector2Int savedWindowSize;
        private static Vector2Int observedWindowSize;
        private static double saveAfter;
        private static double modeDeadline;
        private static bool applyingMode;
#endif

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        private static void Initialize()
        {
            int savedMode = PlayerPrefs.GetInt(ModeKey, (int)DisplayModeOption.FullScreenWindow);
            CurrentMode = savedMode >= (int)DisplayModeOption.ExclusiveFullScreen && savedMode <= (int)DisplayModeOption.Windowed
                ? (DisplayModeOption)savedMode : DisplayModeOption.FullScreenWindow;
#if !UNITY_EDITOR
            savedWindowSize = ClampWindow(new Vector2Int(PlayerPrefs.GetInt(WidthKey, 1280), PlayerPrefs.GetInt(HeightKey, 720)));
            observedWindowSize = savedWindowSize;
            ApplyMode();
            Application.onBeforeRender -= SyncExternalMode;
            Application.onBeforeRender += SyncExternalMode;
            Application.quitting -= SaveWindowSize;
            Application.quitting += SaveWindowSize;
#endif
        }

        public static void SetMode(DisplayModeOption mode)
        {
            SyncExternalMode();
            if (mode == CurrentMode || (int)mode < 0 || (int)mode > (int)DisplayModeOption.Windowed) return;
            SaveWindowSize();
            CurrentMode = mode;
            SaveMode();
#if !UNITY_EDITOR
            ApplyMode();
#endif
        }

        public static string CurrentResolutionLabel() => $"{Screen.width} × {Screen.height}";

        public static void SyncExternalMode()
        {
#if !UNITY_EDITOR
            var actual = Screen.fullScreenMode switch
            {
                FullScreenMode.ExclusiveFullScreen => DisplayModeOption.ExclusiveFullScreen,
                FullScreenMode.Windowed => DisplayModeOption.Windowed,
                _ => DisplayModeOption.FullScreenWindow
            };
            double now = Time.realtimeSinceStartupAsDouble;
            // Unity applies SetResolution at the end of the frame.
            if (applyingMode)
            {
                if (actual != CurrentMode && now < modeDeadline) return;
                applyingMode = false;
            }
            if (actual != CurrentMode)
            {
                PersistWindowSize();
                CurrentMode = actual;
                SaveMode();
            }
            if (CurrentMode != DisplayModeOption.Windowed) return;

            var size = new Vector2Int(Screen.width, Screen.height);
            if (size != observedWindowSize)
            {
                observedWindowSize = size;
                saveAfter = now + ResizeSettleSeconds;
            }
            if (now >= saveAfter) PersistWindowSize();
#endif
        }

        public static void SaveWindowSize()
        {
#if !UNITY_EDITOR
            if (CurrentMode == DisplayModeOption.Windowed && Screen.fullScreenMode == FullScreenMode.Windowed && !applyingMode)
                observedWindowSize = new Vector2Int(Screen.width, Screen.height);
            PersistWindowSize();
#endif
        }

        private static void SaveMode()
        {
            PlayerPrefs.SetInt(ModeKey, (int)CurrentMode);
            PlayerPrefs.Save();
        }

#if !UNITY_EDITOR
        private static void ApplyMode()
        {
            var fullscreen = CurrentMode switch
            {
                DisplayModeOption.ExclusiveFullScreen => FullScreenMode.ExclusiveFullScreen,
                DisplayModeOption.Windowed => FullScreenMode.Windowed,
                _ => FullScreenMode.FullScreenWindow
            };
            var size = fullscreen == FullScreenMode.Windowed ? ClampWindow(savedWindowSize) : NativeSize();
            applyingMode = true;
            modeDeadline = Time.realtimeSinceStartupAsDouble + 1;
            Screen.SetResolution(size.x, size.y, fullscreen);
        }

        private static void PersistWindowSize()
        {
            if (observedWindowSize == savedWindowSize) return;
            var size = ClampWindow(observedWindowSize);
            if (size == savedWindowSize) return;
            savedWindowSize = size;
            PlayerPrefs.SetInt(WidthKey, size.x);
            PlayerPrefs.SetInt(HeightKey, size.y);
            PlayerPrefs.Save();
        }

        private static Vector2Int ClampWindow(Vector2Int size)
        {
            var native = NativeSize();
            return new Vector2Int(Mathf.Clamp(size.x, 800, Mathf.Max(800, native.x - 40)),
                Mathf.Clamp(size.y, 450, Mathf.Max(450, native.y - 80)));
        }

        private static Vector2Int NativeSize()
        {
            var display = Display.main;
            if (display != null && display.systemWidth > 0 && display.systemHeight > 0)
                return new Vector2Int(display.systemWidth, display.systemHeight);
            var resolution = Screen.currentResolution;
            return new Vector2Int(resolution.width, resolution.height);
        }
#endif
    }
}
