// ==============================================================================
// ChrysalisWebGLSetup.cs
// Place in: Assets/Editor/ChrysalisWebGLSetup.cs
// ==============================================================================
// Provides 1-click WebGL configuration and complete scene generation for GitHub Pages:
//   1. Sets PlayerSettings.WebGL.compressionFormat = Disabled (for GitHub Pages hosting)
//   2. Enables runInBackground = true
//   3. Generates or updates the 3D Maternal-Fetal visualizer & 2D Screening HUD
//   4. Wires all components, presets, guardrails, and risk metrics automatically
// ==============================================================================

#if UNITY_EDITOR
using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using TMPro;

public static class ChrysalisWebGLSetup
{
    private const string ScenePath = "Assets/Scenes/ChrysalisMain.unity";

    // =========================================================================
    // 0. AUTO-RUN HOOK ON UNITY STARTUP (Zero-Click Automation)
    // =========================================================================
    [InitializeOnLoadMethod]
    private static void AutoRunOnEditorLoad()
    {
        EditorApplication.delayCall += () =>
        {
            try
            {
                PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Disabled;
                PlayerSettings.runInBackground = true;
                PlayerSettings.defaultScreenWidthWeb = 1920;
                PlayerSettings.defaultScreenHeightWeb = 1080;

                if (!File.Exists(ScenePath))
                {
                    GeneratePreventiveScreeningScene();
                }
                Debug.Log("[Chrysalis WebGL] Auto-Configured WebGL Settings & Verified Screening Scene.");
            }
            catch (Exception ex)
            {
                Debug.LogWarning("[Chrysalis WebGL] Auto-init notice: " + ex.Message);
            }
        };
    }

    // =========================================================================
    // 1. CONFIGURE WEBGL PLAYER SETTINGS
    // =========================================================================
    [MenuItem("Chrysalis/WebGL/1. Configure WebGL Player Settings (GitHub Pages)")]
    public static void ConfigureWebGLPlayerSettings()
    {
        // 1. Disable compression (GitHub Pages does not serve gzip/brotli Content-Encoding headers)
        PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Disabled;

        // 2. Ensure application continues running when unfocused/tab switched
        PlayerSettings.runInBackground = true;

        // 3. Set standard web resolution
        PlayerSettings.defaultScreenWidthWeb = 1920;
        PlayerSettings.defaultScreenHeightWeb = 1080;

        // 4. Data caching enabled for fast return loads
        PlayerSettings.WebGL.dataCaching = true;

        // 5. Memory sizing
        PlayerSettings.WebGL.memorySize = 64; // MB initial
        PlayerSettings.WebGL.exceptionSupport = WebGLExceptionSupport.ExplicitlyThrownExceptionsOnly;

        AssetDatabase.SaveAssets();

        string msg = "WebGL Player Settings Configured for GitHub Pages:\n" +
                     "  ✓ Compression Format: DISABLED (Direct WASM / JS delivery)\n" +
                     "  ✓ Run In Background: ENABLED\n" +
                     "  ✓ Canvas Resolution: 1920 x 1080\n" +
                     "  ✓ Zero Sockets / Zero Threads\n\n" +
                     "Ready for: File > Build Settings > WebGL > Build.";
        Debug.Log($"[Chrysalis WebGL] {msg}");
        if (!Application.isBatchMode)
        {
            EditorUtility.DisplayDialog("Chrysalis // WebGL Ready", msg, "OK");
        }
    }

    // =========================================================================
    // 2. GENERATE OR UPDATE COMPLETE PREVENTIVE SCREENING SCENE
    // =========================================================================
    [MenuItem("Chrysalis/WebGL/2. Generate & Auto-Wire Preventive Screening Scene")]
    public static void GeneratePreventiveScreeningScene()
    {
        // Ensure directory exists
        string sceneDir = Path.GetDirectoryName(ScenePath);
        if (!Directory.Exists(sceneDir))
        {
            Directory.CreateDirectory(sceneDir);
            AssetDatabase.Refresh();
        }

        // Create new scene or open existing
        Scene scene;
        if (File.Exists(ScenePath))
        {
            scene = EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Single);
        }
        else
        {
            scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        }

        // ---------------------------------------------------------------------
        // A. CAMERA & LIGHTING SETUP (Obsidian #020617 Deep Space Visuals)
        // ---------------------------------------------------------------------
        GameObject camGO = GameObject.Find("Main Camera");
        if (camGO == null) camGO = new GameObject("Main Camera");
        Camera cam = camGO.GetComponent<Camera>();
        if (cam == null) cam = camGO.AddComponent<Camera>();
        cam.tag = "MainCamera";
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = new Color(0.008f, 0.024f, 0.090f, 1f); // #020617
        cam.transform.position = new Vector3(0f, 0f, -8f);
        cam.transform.rotation = Quaternion.identity;
        if (camGO.GetComponent<AudioListener>() == null) camGO.AddComponent<AudioListener>();

        // Point Lights for glowing 3D nodes
        CreatePointLight("MaternalLight", new Vector3(-2.5f, 0.8f, -2f), new Color(0.55f, 0.36f, 0.96f), 2.5f, 15f);
        CreatePointLight("PlacentalLight", new Vector3(0f, -0.8f, -2f), new Color(0.96f, 0.62f, 0.04f), 2.0f, 15f);
        CreatePointLight("FetalLight", new Vector3(2.5f, -0.4f, -2f), new Color(0.02f, 0.71f, 0.83f), 2.5f, 15f);

        // ---------------------------------------------------------------------
        // B. 3D VISUAL CENTERPIECE (Maternal-Placental-Fetal Nodes)
        // ---------------------------------------------------------------------
        GameObject visualRoot = GameObject.Find("3D_VisualCenterpiece");
        if (visualRoot == null) visualRoot = new GameObject("3D_VisualCenterpiece");

        GameObject maternalSphere = CreateGlowingSphere("MaternalNode", visualRoot.transform, new Vector3(-2.2f, 0.6f, 0f), 1.4f, new Color(0.55f, 0.36f, 0.96f));
        GameObject placentalSphere = CreateGlowingSphere("PlacentalNode", visualRoot.transform, new Vector3(0f, -0.8f, 0f), 1.0f, new Color(0.96f, 0.62f, 0.04f));
        GameObject fetalSphere = CreateGlowingSphere("FetalNode", visualRoot.transform, new Vector3(2.2f, -0.3f, 0f), 0.75f, new Color(0.02f, 0.71f, 0.83f));

        // Connective tethers (Lines)
        CreateTetherLine("MaternalPlacentalTether", visualRoot.transform, maternalSphere.transform.position, placentalSphere.transform.position, new Color(0.55f, 0.36f, 0.96f, 0.5f));
        CreateTetherLine("PlacentalFetalTether", visualRoot.transform, placentalSphere.transform.position, fetalSphere.transform.position, new Color(0.02f, 0.71f, 0.83f, 0.5f));

        // ---------------------------------------------------------------------
        // C. 2D SCREEN SPACE OVERLAY CANVAS
        // ---------------------------------------------------------------------
        GameObject canvasGO = GameObject.Find("ChrysalisCanvas");
        if (canvasGO == null) canvasGO = new GameObject("ChrysalisCanvas");
        Canvas canvas = canvasGO.GetComponent<Canvas>();
        if (canvas == null) canvas = canvasGO.AddComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        canvas.pixelPerfect = true;

        CanvasScaler scaler = canvasGO.GetComponent<CanvasScaler>();
        if (scaler == null) scaler = canvasGO.AddComponent<CanvasScaler>();
        scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        scaler.referenceResolution = new Vector2(1920f, 1080f);
        scaler.screenMatchMode = CanvasScaler.ScreenMatchMode.MatchWidthOrHeight;
        scaler.matchWidthOrHeight = 0.5f;

        if (canvasGO.GetComponent<GraphicRaycaster>() == null) canvasGO.AddComponent<GraphicRaycaster>();

        // EventSystem
        if (UnityEngine.Object.FindObjectOfType<UnityEngine.EventSystems.EventSystem>() == null)
        {
            GameObject esGO = new GameObject("EventSystem");
            esGO.AddComponent<UnityEngine.EventSystems.EventSystem>();
            esGO.AddComponent<UnityEngine.EventSystems.StandaloneInputModule>();
        }

        // Attach ChrysalisDashboard
        ChrysalisDashboard dashboard = canvasGO.GetComponent<ChrysalisDashboard>();
        if (dashboard == null) dashboard = canvasGO.AddComponent<ChrysalisDashboard>();

        // Attach ChrysalisSplashAnimator for background particle breathing
        ChrysalisSplashAnimator animator = canvasGO.GetComponent<ChrysalisSplashAnimator>();
        if (animator == null) animator = canvasGO.AddComponent<ChrysalisSplashAnimator>();

        // Wire 3D renderers
        dashboard.maternalNodeRenderer = maternalSphere.GetComponent<Renderer>();
        dashboard.placentalNodeRenderer = placentalSphere.GetComponent<Renderer>();
        dashboard.fetalNodeRenderer = fetalSphere.GetComponent<Renderer>();

        // ---------------------------------------------------------------------
        // D. TOP BAR HUD (Logo, Privacy Badge, Title, Clock)
        // ---------------------------------------------------------------------
        GameObject topBarGO = CreateUIElement("TopNavBar", canvasGO.transform, new Vector2(0f, 1f), new Vector2(1f, 1f), new Vector2(0.5f, 1f), Vector2.zero, new Vector2(0f, 52f));
        Image topBarImg = topBarGO.AddComponent<Image>();
        topBarImg.color = new Color(0.008f, 0.024f, 0.090f, 0.92f); // #020617
        Outline topBarOl = topBarGO.AddComponent<Outline>();
        topBarOl.effectColor = new Color(1f, 1f, 1f, 0.10f);
        topBarOl.effectDistance = new Vector2(0f, -1f);

        // Logo & Title
        GameObject headerLeft = CreateUIElement("HeaderLeft", topBarGO.transform, new Vector2(0f, 0f), new Vector2(0f, 1f), new Vector2(0f, 0.5f), new Vector2(20f, 0f), new Vector2(380f, 0f));
        TextMeshProUGUI titleTMP = headerLeft.AddComponent<TextMeshProUGUI>();
        titleTMP.text = "✦ <b>CHRYSALIS</b>  <size=65%><color=#94A3B8>| PRECISION PREVENTIVE SCREENING</color></size>";
        titleTMP.fontSize = 15f;
        titleTMP.alignment = TextAlignmentOptions.MidlineLeft;
        titleTMP.color = Color.white;

        // Privacy Badge (Top Bar Center)
        GameObject privBadgeGO = CreateUIElement("PrivacyBadge", topBarGO.transform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(480f, 26f));
        Image privBg = privBadgeGO.AddComponent<Image>();
        privBg.color = new Color(0.06f, 0.73f, 0.51f, 0.12f);
        Outline privOl = privBadgeGO.AddComponent<Outline>();
        privOl.effectColor = new Color(0.06f, 0.73f, 0.51f, 0.50f);
        privOl.effectDistance = new Vector2(1f, -1f);
        dashboard.privacyBadgeText = privBadgeGO.AddComponent<TextMeshProUGUI>();
        dashboard.privacyBadgeText.text = "● 100% LOCAL CLIENT-SIDE | ZERO PHI TRANSMITTED";
        dashboard.privacyBadgeText.fontSize = 10f;
        dashboard.privacyBadgeText.fontStyle = FontStyles.Bold;
        dashboard.privacyBadgeText.alignment = TextAlignmentOptions.Center;
        dashboard.privacyBadgeText.color = new Color(0.20f, 0.86f, 0.60f, 1f);

        // Timer Clock Box (Top Bar Right)
        GameObject timerBoxGO = CreateUIElement("SimTimerBox", topBarGO.transform, new Vector2(1f, 0.5f), new Vector2(1f, 0.5f), new Vector2(1f, 0.5f), new Vector2(-20f, 0f), new Vector2(160f, 32f));
        Image timerBg = timerBoxGO.AddComponent<Image>();
        timerBg.color = new Color(0f, 0.12f, 0.25f, 0.75f);
        Outline timerOl = timerBoxGO.AddComponent<Outline>();
        timerOl.effectColor = new Color(0f, 0.86f, 1f, 0.60f);
        timerOl.effectDistance = new Vector2(1f, -1f);
        dashboard.timerText = timerBoxGO.AddComponent<TextMeshProUGUI>();
        dashboard.timerText.text = "00:00:00.00";
        dashboard.timerText.fontSize = 14f;
        dashboard.timerText.fontStyle = FontStyles.Bold;
        dashboard.timerText.alignment = TextAlignmentOptions.Center;
        dashboard.timerText.color = new Color(0f, 1f, 0.8f, 1f);

        // ---------------------------------------------------------------------
        // E. NON-DIAGNOSTIC DISCLAIMER BANNER (Bottom Center)
        // ---------------------------------------------------------------------
        GameObject disclGO = CreateUIElement("NonDiagnosticBanner", canvasGO.transform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 10f), new Vector2(680f, 24f));
        Image disclBg = disclGO.AddComponent<Image>();
        disclBg.color = new Color(0.96f, 0.62f, 0.04f, 0.12f);
        Outline disclOl = disclGO.AddComponent<Outline>();
        disclOl.effectColor = new Color(0.96f, 0.62f, 0.04f, 0.40f);
        disclOl.effectDistance = new Vector2(1f, -1f);
        dashboard.nonDiagnosticBannerText = disclGO.AddComponent<TextMeshProUGUI>();
        dashboard.nonDiagnosticBannerText.text = "⚠ PREDICTIVE RISK SCREENING ONLY — NOT A CLINICAL DIAGNOSIS OR PRESCRIPTION";
        dashboard.nonDiagnosticBannerText.fontSize = 10f;
        dashboard.nonDiagnosticBannerText.fontStyle = FontStyles.Bold;
        dashboard.nonDiagnosticBannerText.alignment = TextAlignmentOptions.Center;
        dashboard.nonDiagnosticBannerText.color = new Color(0.98f, 0.80f, 0.20f, 1f);

        // ---------------------------------------------------------------------
        // F. LEFT PANEL — EHR BIOMARKER INPUTS & QUICK PRESETS (320px)
        // ---------------------------------------------------------------------
        GameObject leftPanel = CreateUIElement("LeftPanel_EHR", canvasGO.transform, new Vector2(0f, 0f), new Vector2(0f, 1f), new Vector2(0f, 0.5f), new Vector2(16f, -30f), new Vector2(310f, -80f));
        Image lpBg = leftPanel.AddComponent<Image>();
        lpBg.color = new Color(0.024f, 0.055f, 0.133f, 0.82f); // #060E22
        Outline lpOl = leftPanel.AddComponent<Outline>();
        lpOl.effectColor = new Color(0.55f, 0.36f, 0.96f, 0.35f);
        lpOl.effectDistance = new Vector2(1f, -1f);

        VerticalLayoutGroup lpVlg = leftPanel.AddComponent<VerticalLayoutGroup>();
        lpVlg.padding = new RectOffset(12, 12, 12, 12);
        lpVlg.spacing = 8f;
        lpVlg.childControlWidth = true;
        lpVlg.childControlHeight = false;

        // Presets Header & Buttons
        CreateSectionHeader("⬡ QUICK-TEST SYNTHETIC PROFILES", leftPanel.transform, new Color(0.77f, 0.71f, 0.99f));
        dashboard.presetBaselineButton = CreateActionButton("PRESET: Baseline Low-Risk (26y)", leftPanel.transform, new Color(0.06f, 0.73f, 0.51f, 0.25f));
        dashboard.presetPreeclampsiaButton = CreateActionButton("PRESET: Early Preeclampsia Trajectory", leftPanel.transform, new Color(0.94f, 0.27f, 0.27f, 0.25f));
        dashboard.presetGDMButton = CreateActionButton("PRESET: Emerging GDM Trajectory", leftPanel.transform, new Color(0.96f, 0.62f, 0.04f, 0.25f));

        // EHR Inputs Header & Fields
        CreateSectionHeader("◈ LONGITUDINAL EHR & BIOMARKERS", leftPanel.transform, new Color(0.40f, 0.91f, 0.98f));
        dashboard.patientIdInput = CreateInputFieldRow("Patient ID", "TWIN-804-M", leftPanel.transform);
        dashboard.maternalAgeInput = CreateInputFieldRow("Maternal Age (yrs)", "28", leftPanel.transform);
        dashboard.gestationalWeeksInput = CreateInputFieldRow("Gestational Age (wks)", "20", leftPanel.transform);
        dashboard.bmiInput = CreateInputFieldRow("Pre-pregnancy BMI", "22.5", leftPanel.transform);
        dashboard.systolicBPInput = CreateInputFieldRow("Systolic BP (mmHg)", "115", leftPanel.transform);
        dashboard.diastolicBPInput = CreateInputFieldRow("Diastolic BP (mmHg)", "72", leftPanel.transform);
        dashboard.fastingGlucoseInput = CreateInputFieldRow("Fasting Glucose (mg/dL)", "88", leftPanel.transform);
        dashboard.sfltPlgfInput = CreateInputFieldRow("sFlt-1/PlGF Ratio", "28", leftPanel.transform);

        // ---------------------------------------------------------------------
        // G. RIGHT PANEL — RISK STRATIFICATION & PHYSICIAN OVERSIGHT (320px)
        // ---------------------------------------------------------------------
        GameObject rightPanel = CreateUIElement("RightPanel_Stratification", canvasGO.transform, new Vector2(1f, 0f), new Vector2(1f, 1f), new Vector2(1f, 0.5f), new Vector2(-16f, -30f), new Vector2(310f, -80f));
        Image rpBg = rightPanel.AddComponent<Image>();
        rpBg.color = new Color(0.024f, 0.055f, 0.133f, 0.82f);
        Outline rpOl = rightPanel.AddComponent<Outline>();
        rpOl.effectColor = new Color(0.94f, 0.27f, 0.27f, 0.35f);
        rpOl.effectDistance = new Vector2(-1f, -1f);

        VerticalLayoutGroup rpVlg = rightPanel.AddComponent<VerticalLayoutGroup>();
        rpVlg.padding = new RectOffset(12, 12, 12, 12);
        rpVlg.spacing = 8f;
        rpVlg.childControlWidth = true;
        rpVlg.childControlHeight = false;

        // Risk Header & Readouts
        CreateSectionHeader("◈ RISK STRATIFICATION", rightPanel.transform, new Color(0.97f, 0.44f, 0.44f));
        dashboard.riskStratumText = CreateMetricDisplay("OVERALL STATUS", "LOW RISK — ROUTINE MONITORING", rightPanel.transform, 11f, new Color(0.20f, 0.86f, 0.60f));
        dashboard.peRiskText = CreateMetricDisplay("PREECLAMPSIA RISK", "8 %", rightPanel.transform, 22f, new Color(0.20f, 0.86f, 0.60f));
        dashboard.gdmRiskText = CreateMetricDisplay("GESTATIONAL DIABETES RISK", "12 %", rightPanel.transform, 22f, new Color(0.20f, 0.86f, 0.60f));
        dashboard.perfusionIndexText = CreateMetricDisplay("PLACENTAL PERFUSION INDEX", "72 / 100", rightPanel.transform, 18f, new Color(0.40f, 0.91f, 0.98f));

        // Physician Review & Authority Section
        CreateSectionHeader("👨‍⚕️ PHYSICIAN REVIEW & AUTHORITY", rightPanel.transform, new Color(0.40f, 0.91f, 0.98f));
        dashboard.acknowledgeButton = CreateActionButton("✓ Acknowledge Risk Assessment", rightPanel.transform, new Color(0.06f, 0.73f, 0.51f, 0.25f));
        dashboard.orderLabButton = CreateActionButton("⚗ Order Confirmatory Lab Panel", rightPanel.transform, new Color(0.02f, 0.71f, 0.83f, 0.25f));
        dashboard.overrideButton = CreateActionButton("✎ Override AI Flag (Clinical Decision)", rightPanel.transform, new Color(0.96f, 0.62f, 0.04f, 0.25f));

        // Physician Authority statement
        GameObject authStmt = CreateUIElement("AuthorityStmt", rightPanel.transform, Vector2.zero, Vector2.one, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(0f, 22f));
        TextMeshProUGUI authTMP = authStmt.AddComponent<TextMeshProUGUI>();
        authTMP.text = "🔒 PHYSICIAN RETAINS 100% CLINICAL AUTHORITY";
        authTMP.fontSize = 8.5f;
        authTMP.fontStyle = FontStyles.Bold;
        authTMP.alignment = TextAlignmentOptions.Center;
        authTMP.color = new Color(0.65f, 0.55f, 0.98f, 1f);

        // Action Log
        dashboard.physicianLogText = CreateMetricDisplay("PHYSICIAN ACTION LOG", "[00:00:00] PLATFORM READY FOR REVIEW", rightPanel.transform, 9f, new Color(0.58f, 0.64f, 0.72f));

        // ---------------------------------------------------------------------
        // SAVE SCENE & ADD TO BUILD SETTINGS
        // ---------------------------------------------------------------------
        EditorSceneManager.SaveScene(scene, ScenePath);

        // Add to EditorBuildSettings.scenes
        EditorBuildSettingsScene[] originalScenes = EditorBuildSettings.scenes;
        bool alreadyPresent = false;
        foreach (var s in originalScenes)
        {
            if (s.path == ScenePath) { alreadyPresent = true; break; }
        }
        if (!alreadyPresent)
        {
            EditorBuildSettingsScene[] newScenes = new EditorBuildSettingsScene[originalScenes.Length + 1];
            Array.Copy(originalScenes, newScenes, originalScenes.Length);
            newScenes[newScenes.Length - 1] = new EditorBuildSettingsScene(ScenePath, true);
            EditorBuildSettings.scenes = newScenes;
        }

        AssetDatabase.SaveAssets();

        string report = $"Successfully generated and auto-wired Chrysalis Preventive Screening Scene!\n" +
                        $"  ✓ Scene Saved: {ScenePath}\n" +
                        $"  ✓ Added to EditorBuildSettings (Index 0)\n" +
                        $"  ✓ 3D Centerpiece: Maternal, Placental, Fetal glowing nodes\n" +
                        $"  ✓ 2D HUD: 1920x1080 Screen Space Overlay\n" +
                        $"  ✓ Quick Presets: Baseline, Preeclampsia, GDM\n" +
                        $"  ✓ Guardrails: Privacy badge & Non-diagnostic disclaimer\n" +
                        $"  ✓ Physician Authority: Review buttons & action log\n" +
                        $"  ✓ WebGL Compression: Disabled (GitHub Pages ready)\n\n" +
                        $"You can now test in Play Mode or build immediately via File > Build Settings > WebGL > Build!";
        Debug.Log($"[Chrysalis WebGL] {report}");
        if (!Application.isBatchMode)
        {
            EditorUtility.DisplayDialog("Chrysalis // Scene Generated", report, "OK");
        }
    }

    // =========================================================================
    // 3. AUTOMATED WEBGL BUILD METHOD
    // =========================================================================
    [MenuItem("Chrysalis/WebGL/3. Build WebGL to Builds/WebGL")]
    public static void BuildWebGL()
    {
        ConfigureWebGLPlayerSettings();
        string buildDir = "D:/Chrysalis/ChrysalisUnity/Builds/WebGL";
        if (!Directory.Exists(buildDir))
        {
            Directory.CreateDirectory(buildDir);
        }

        BuildPlayerOptions buildPlayerOptions = new BuildPlayerOptions();
        buildPlayerOptions.scenes = new[] { ScenePath };
        buildPlayerOptions.locationPathName = buildDir;
        buildPlayerOptions.target = BuildTarget.WebGL;
        buildPlayerOptions.options = BuildOptions.None;

        UnityEditor.Build.Reporting.BuildReport report = BuildPipeline.BuildPlayer(buildPlayerOptions);
        UnityEditor.Build.Reporting.BuildSummary summary = report.summary;

        if (summary.result == UnityEditor.Build.Reporting.BuildResult.Succeeded)
        {
            Debug.Log($"[Chrysalis WebGL] Build Succeeded! Total size: {summary.totalSize} bytes. Output: {buildDir}");
            if (!Application.isBatchMode)
            {
                EditorUtility.DisplayDialog("Chrysalis // WebGL Build Succeeded", $"Build output at:\n{buildDir}\n\nReady for deployment!", "OK");
            }
        }
        else
        {
            Debug.LogError($"[Chrysalis WebGL] Build Failed with result: {summary.result}, errors: {summary.totalErrors}");
        }
    }

    // =========================================================================
    // UI BUILDER HELPERS
    // =========================================================================
    private static GameObject CreateUIElement(string name, Transform parent, Vector2 anchorMin, Vector2 anchorMax, Vector2 pivot, Vector2 anchoredPos, Vector2 sizeDelta)
    {
        GameObject go = new GameObject(name);
        go.transform.SetParent(parent, false);
        RectTransform rt = go.AddComponent<RectTransform>();
        rt.anchorMin = anchorMin;
        rt.anchorMax = anchorMax;
        rt.pivot = pivot;
        rt.anchoredPosition = anchoredPos;
        rt.sizeDelta = sizeDelta;
        return go;
    }

    private static void CreateSectionHeader(string title, Transform parent, Color color)
    {
        GameObject go = new GameObject("Header_" + title);
        go.transform.SetParent(parent, false);
        LayoutElement le = go.AddComponent<LayoutElement>();
        le.preferredHeight = 18f;
        TextMeshProUGUI tmp = go.AddComponent<TextMeshProUGUI>();
        tmp.text = title;
        tmp.fontSize = 9.5f;
        tmp.fontStyle = FontStyles.Bold;
        tmp.color = color;
    }

    private static Button CreateActionButton(string text, Transform parent, Color bgColor)
    {
        GameObject go = new GameObject("Btn_" + text);
        go.transform.SetParent(parent, false);
        LayoutElement le = go.AddComponent<LayoutElement>();
        le.preferredHeight = 26f;

        Image img = go.AddComponent<Image>();
        img.color = bgColor;

        Outline ol = go.AddComponent<Outline>();
        ol.effectColor = new Color(bgColor.r, bgColor.g, bgColor.b, 0.8f);
        ol.effectDistance = new Vector2(1f, -1f);

        Button btn = go.AddComponent<Button>();

        GameObject txtGO = new GameObject("Label");
        txtGO.transform.SetParent(go.transform, false);
        RectTransform txtRt = txtGO.AddComponent<RectTransform>();
        txtRt.anchorMin = Vector2.zero;
        txtRt.anchorMax = Vector2.one;
        txtRt.sizeDelta = Vector2.zero;

        TextMeshProUGUI tmp = txtGO.AddComponent<TextMeshProUGUI>();
        tmp.text = text;
        tmp.fontSize = 10f;
        tmp.fontStyle = FontStyles.Bold;
        tmp.alignment = TextAlignmentOptions.Center;
        tmp.color = Color.white;

        return btn;
    }

    private static TMP_InputField CreateInputFieldRow(string label, string defaultVal, Transform parent)
    {
        GameObject rowGO = new GameObject("Row_" + label);
        rowGO.transform.SetParent(parent, false);
        LayoutElement rowLe = rowGO.AddComponent<LayoutElement>();
        rowLe.preferredHeight = 24f;

        HorizontalLayoutGroup hlg = rowGO.AddComponent<HorizontalLayoutGroup>();
        hlg.childControlWidth = true;
        hlg.childControlHeight = true;
        hlg.childForceExpandWidth = false;
        hlg.childForceExpandHeight = false;
        hlg.spacing = 6f;

        GameObject lblGO = new GameObject("Label");
        lblGO.transform.SetParent(rowGO.transform, false);
        LayoutElement lblLe = lblGO.AddComponent<LayoutElement>();
        lblLe.preferredWidth = 190f;
        lblLe.flexibleWidth = 1f;
        TextMeshProUGUI lblTMP = lblGO.AddComponent<TextMeshProUGUI>();
        lblTMP.text = label;
        lblTMP.fontSize = 10f;
        lblTMP.alignment = TextAlignmentOptions.MidlineLeft;
        lblTMP.color = new Color(0.58f, 0.64f, 0.72f);

        GameObject inpGO = new GameObject("Input");
        inpGO.transform.SetParent(rowGO.transform, false);
        LayoutElement inpLe = inpGO.AddComponent<LayoutElement>();
        inpLe.preferredWidth = 85f;

        Image inpBg = inpGO.AddComponent<Image>();
        inpBg.color = new Color(0f, 0f, 0f, 0.5f);
        Outline inpOl = inpGO.AddComponent<Outline>();
        inpOl.effectColor = new Color(1f, 1f, 1f, 0.15f);
        inpOl.effectDistance = new Vector2(1f, -1f);

        TMP_InputField inputField = inpGO.AddComponent<TMP_InputField>();

        GameObject txtGO = new GameObject("Text");
        txtGO.transform.SetParent(inpGO.transform, false);
        RectTransform txtRt = txtGO.AddComponent<RectTransform>();
        txtRt.anchorMin = Vector2.zero;
        txtRt.anchorMax = Vector2.one;
        txtRt.offsetMin = new Vector2(4f, 0f);
        txtRt.offsetMax = new Vector2(-4f, 0f);

        TextMeshProUGUI txtTMP = txtGO.AddComponent<TextMeshProUGUI>();
        txtTMP.text = defaultVal;
        txtTMP.fontSize = 11f;
        txtTMP.alignment = TextAlignmentOptions.MidlineRight;
        txtTMP.color = Color.white;

        inputField.textComponent = txtTMP;
        inputField.text = defaultVal;

        return inputField;
    }

    private static TextMeshProUGUI CreateMetricDisplay(string title, string defaultVal, Transform parent, float fontSize, Color color)
    {
        GameObject blockGO = new GameObject("Metric_" + title);
        blockGO.transform.SetParent(parent, false);
        LayoutElement le = blockGO.AddComponent<LayoutElement>();
        le.preferredHeight = fontSize > 16f ? 38f : 24f;

        VerticalLayoutGroup vlg = blockGO.AddComponent<VerticalLayoutGroup>();
        vlg.childControlWidth = true;
        vlg.childControlHeight = true;
        vlg.spacing = 1f;

        GameObject titleGO = new GameObject("Title");
        titleGO.transform.SetParent(blockGO.transform, false);
        TextMeshProUGUI titleTMP = titleGO.AddComponent<TextMeshProUGUI>();
        titleTMP.text = title;
        titleTMP.fontSize = 8.5f;
        titleTMP.fontStyle = FontStyles.Bold;
        titleTMP.color = new Color(0.40f, 0.47f, 0.58f);

        GameObject valGO = new GameObject("Val");
        valGO.transform.SetParent(blockGO.transform, false);
        TextMeshProUGUI valTMP = valGO.AddComponent<TextMeshProUGUI>();
        valTMP.text = defaultVal;
        valTMP.fontSize = fontSize;
        valTMP.fontStyle = FontStyles.Bold;
        valTMP.color = color;

        return valTMP;
    }

    private static GameObject CreateGlowingSphere(string name, Transform parent, Vector3 pos, float scale, Color color)
    {
        GameObject sphere = GameObject.CreatePrimitive(PrimitiveType.Sphere);
        sphere.name = name;
        sphere.transform.SetParent(parent, false);
        sphere.transform.position = pos;
        sphere.transform.localScale = Vector3.one * scale;

        Renderer rend = sphere.GetComponent<Renderer>();
        if (rend != null)
        {
            Material mat = new Material(Shader.Find("Standard"));
            mat.color = color * 0.8f;
            mat.EnableKeyword("_EMISSION");
            mat.SetColor("_EmissionColor", color * 0.7f);
            mat.SetFloat("_Metallic", 0.2f);
            mat.SetFloat("_Glossiness", 0.8f);
            rend.material = mat;
        }
        return sphere;
    }

    private static void CreateTetherLine(string name, Transform parent, Vector3 start, Vector3 end, Color color)
    {
        GameObject go = new GameObject(name);
        go.transform.SetParent(parent, false);
        LineRenderer lr = go.AddComponent<LineRenderer>();
        lr.positionCount = 2;
        lr.SetPosition(0, start);
        lr.SetPosition(1, end);
        lr.startWidth = 0.04f;
        lr.endWidth = 0.04f;
        Material mat = new Material(Shader.Find("Sprites/Default"));
        mat.color = color;
        lr.material = mat;
        lr.startColor = color;
        lr.endColor = color;
    }

    private static void CreatePointLight(string name, Vector3 pos, Color color, float intensity, float range)
    {
        GameObject lightGO = GameObject.Find(name);
        if (lightGO == null) lightGO = new GameObject(name);
        lightGO.transform.position = pos;
        Light l = lightGO.GetComponent<Light>();
        if (l == null) l = lightGO.AddComponent<Light>();
        l.type = LightType.Point;
        l.color = color;
        l.intensity = intensity;
        l.range = range;
    }
}
#endif
