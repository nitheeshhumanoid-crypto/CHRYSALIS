// ============================================================================
// EmergencyUIFix.cs
// Place inside: Assets/Editor/EmergencyUIFix.cs
//
// Usage: Unity Menu -> Chrysalis -> Emergency UI Fix
// ============================================================================

#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;
using TMPro;

public static class EmergencyUIFix
{
    private static readonly string[] TopNavCandidates =
    {
        "TopNavBar", "TopNav", "TopBar", "Header", "clinical-topbar", "TopNavigation",
        "HeaderBar", "TopContainer", "NavBar", "TopHeader"
    };

    private static readonly string[] LogoCandidates =
    {
        "ChrysalisLogo", "Logo", "LogoImage", "chrysalis-logo-img", "BrandLogo",
        "LogoIcon", "AppLogo", "HeaderLogo"
    };

    private static readonly string[] LeftGroupCandidates =
    {
        "HeaderLeft", "LogoTitleGroup", "TopLeftBox", "header-left", "LogoContainer",
        "TitleContainer", "TopLeft", "LeftTitleGroup", "BrandContainer"
    };

    private static readonly string[] RightGroupCandidates =
    {
        "HeaderRight", "TopRightControls", "TimerControlsBox", "TimerControlsGroup",
        "TimerGroup", "TimerBox", "InputGroup", "TopRightBox", "RecalibrateBox",
        "RightControls", "RightGroup", "HeaderRightControls"
    };

    private static readonly string[] TimerCandidates =
    {
        "TimerText", "Timer", "SimTimer", "SimulationTimer", "chrysalis-sim-timer",
        "SimulationClock", "PerformanceClock", "ClockText", "Clock", "TimeDisplay",
        "SimulationTimeText", "TimerDisplay", "EngineClock", "ClockDisplay"
    };

    private static readonly string[] SafeDoseCandidates =
    {
        "SafeDoseOutputText", "SafeDoseText", "SafeDoseValue", "SafeDoseVal", "SafeDose",
        "top-safe-dose-val", "RecommendedSafeDose", "RecommendedDoseText", "SafeDoseDisplay",
        "DoseOutputText", "SafeDoseNumber", "SafeDoseAmount", "RecommendedSafeDoseText",
        "SafeDoseCardText", "OptimalDoseText"
    };

    // =========================================================================
    [MenuItem("Chrysalis/Emergency UI Fix")]
    // =========================================================================
    public static void ExecuteEmergencyUIFix()
    {
        Debug.Log("====================================================================");
        Debug.Log("[Chrysalis // Emergency UI Fix] Initiating comprehensive layout repair...");
        Debug.Log("====================================================================");

        int fixesApplied = 0;
        string report = "";

        // ---------------------------------------------------------------------
        // 0. Locate Active ChrysalisDashboard & Canvas
        // ---------------------------------------------------------------------
#if UNITY_2023_1_OR_NEWER
        ChrysalisDashboard dashboard = UnityEngine.Object.FindAnyObjectByType<ChrysalisDashboard>();
        Canvas canvas = UnityEngine.Object.FindAnyObjectByType<Canvas>();
#else
        ChrysalisDashboard dashboard = UnityEngine.Object.FindObjectOfType<ChrysalisDashboard>();
        Canvas canvas = UnityEngine.Object.FindObjectOfType<Canvas>();
#endif

        if (dashboard != null && canvas == null)
        {
            canvas = dashboard.GetComponentInParent<Canvas>();
        }

        if (canvas == null)
        {
            string err = "[EmergencyUIFix] No active Canvas component could be found in the current scene.";
            Debug.LogError(err);
            EditorUtility.DisplayDialog("Chrysalis // Emergency UI Fix", err, "OK");
            return;
        }

        Transform canvasRoot = canvas.transform;

        // ---------------------------------------------------------------------
        // 1. Canvas Scaler (The Root Cause of Windowed Collapsing)
        // ---------------------------------------------------------------------
        CanvasScaler scaler = canvas.GetComponent<CanvasScaler>();
        if (scaler == null)
        {
            scaler = Undo.AddComponent<CanvasScaler>(canvas.gameObject);
        }

        Undo.RecordObject(scaler, "Force CanvasScaler 1920x1080 ScaleWithScreenSize");
        scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        scaler.referenceResolution = new Vector2(1920f, 1080f);
        scaler.screenMatchMode = CanvasScaler.ScreenMatchMode.MatchWidthOrHeight;
        scaler.matchWidthOrHeight = 0.5f;
        EditorUtility.SetDirty(scaler);

        report += "[FIX 1] CanvasScaler Configured:\n" +
                  "   -> uiScaleMode = ScaleWithScreenSize\n" +
                  "   -> referenceResolution = (1920, 1080)\n" +
                  "   -> matchWidthOrHeight = 0.5 (Neutral Aspect Ratio)\n\n";
        fixesApplied++;

        // ---------------------------------------------------------------------
        // 2. Top Bar & Spring Spacer
        // ---------------------------------------------------------------------
        GameObject topNavGO = FindGameObjectByNames(canvasRoot, TopNavCandidates);
        if (topNavGO == null)
        {
            HorizontalLayoutGroup[] hlgs = canvasRoot.GetComponentsInChildren<HorizontalLayoutGroup>(true);
            foreach (var h in hlgs)
            {
                if (h.transform.parent == canvasRoot || h.transform.GetSiblingIndex() == 0)
                {
                    topNavGO = h.gameObject;
                    break;
                }
            }
        }

        if (topNavGO != null)
        {
            Undo.RecordObject(topNavGO, "Configure TopBar HorizontalLayoutGroup");
            HorizontalLayoutGroup navHlg = topNavGO.GetComponent<HorizontalLayoutGroup>();
            if (navHlg == null) navHlg = topNavGO.AddComponent<HorizontalLayoutGroup>();
            
            navHlg.childAlignment = TextAnchor.MiddleLeft;
            navHlg.childControlWidth = true;
            navHlg.childControlHeight = true;
            navHlg.childForceExpandWidth = false;
            navHlg.childForceExpandHeight = false;

            Transform existingSpacer = topNavGO.transform.Find("TopBarSpringSpacer");
            GameObject spacerGO = existingSpacer != null ? existingSpacer.gameObject : null;

            if (spacerGO == null)
            {
                spacerGO = new GameObject("TopBarSpringSpacer");
                Undo.RegisterCreatedObjectUndo(spacerGO, "Create TopBar Spring Spacer");
                spacerGO.transform.SetParent(topNavGO.transform, false);
            }

            Undo.RecordObject(spacerGO, "Configure TopBar Spring Spacer");

            Image spacerImg = spacerGO.GetComponent<Image>();
            if (spacerImg == null) spacerImg = spacerGO.AddComponent<Image>();
            spacerImg.color = new Color(1f, 1f, 1f, 0f);
            spacerImg.raycastTarget = false;

            LayoutElement spacerLe = spacerGO.GetComponent<LayoutElement>();
            if (spacerLe == null) spacerLe = spacerGO.AddComponent<LayoutElement>();
            spacerLe.flexibleWidth = 1f;
            spacerLe.minWidth = 0f;
            spacerLe.preferredWidth = 0f;

            EditorUtility.SetDirty(spacerGO);
            EditorUtility.SetDirty(topNavGO);
            fixesApplied++;
        }

        // ---------------------------------------------------------------------
        // 3. Logo Anti-Squish (minWidth = 80, minHeight = 80)
        // ---------------------------------------------------------------------
        Image logoImg = null;
        GameObject logoGO = FindGameObjectByNames(canvasRoot, LogoCandidates);
        if (logoGO != null) logoImg = logoGO.GetComponent<Image>();
        if (logoImg == null && topNavGO != null)
        {
            logoImg = topNavGO.GetComponentInChildren<Image>(true);
            if (logoImg != null && logoImg.gameObject.name.Contains("Spacer")) logoImg = null;
        }

        if (logoImg != null)
        {
            Undo.RecordObject(logoImg.gameObject, "Logo Anti-Squish Constraints");
            LayoutElement logoLe = logoImg.GetComponent<LayoutElement>();
            if (logoLe == null) logoLe = logoImg.gameObject.AddComponent<LayoutElement>();

            logoLe.minWidth = 80f;
            logoLe.minHeight = 80f;
            logoLe.preferredWidth = 80f;
            logoLe.preferredHeight = 80f;
            logoLe.flexibleWidth = 0f;
            logoLe.flexibleHeight = 0f;

            RectTransform logoRt = logoImg.rectTransform;
            if (logoRt != null)
            {
                Vector2 size = logoRt.sizeDelta;
                if (size.x < 80f) size.x = 80f;
                if (size.y < 80f) size.y = 80f;
                logoRt.sizeDelta = size;
                EditorUtility.SetDirty(logoRt);
            }
            EditorUtility.SetDirty(logoLe);
            fixesApplied++;
        }

        // ---------------------------------------------------------------------
        // 4. Safe Dose Box (Auto-Find OR Auto-Create Dedicated Glass Box)
        // ---------------------------------------------------------------------
        TextMeshProUGUI safeDoseTMP = dashboard != null ? dashboard.safeDoseOutputText : null;
        if (safeDoseTMP == null)
        {
            GameObject doseGO = FindGameObjectByNames(canvasRoot, SafeDoseCandidates);
            if (doseGO != null) safeDoseTMP = doseGO.GetComponent<TextMeshProUGUI>();
        }

        // If Safe Dose Box does NOT exist, PROGRAMMATICALLY CONSTRUCT IT!
        if (safeDoseTMP == null)
        {
            Transform parentT = topNavGO != null ? topNavGO.transform : canvasRoot;
            GameObject boxGO = new GameObject("StandaloneSafeDoseBox");
            Undo.RegisterCreatedObjectUndo(boxGO, "Create Dedicated Safe Dose Box");
            boxGO.transform.SetParent(parentT, false);

            RectTransform boxRt = boxGO.AddComponent<RectTransform>();
            boxRt.sizeDelta = new Vector2(170f, 62f);

            Image boxImg = boxGO.AddComponent<Image>();
            boxImg.color = new Color(0.06f, 0.72f, 0.5f, 0.18f); // Glowing emerald translucent glass

            Outline outline = boxGO.AddComponent<Outline>();
            outline.effectColor = new Color(0.06f, 0.72f, 0.5f, 0.85f);
            outline.effectDistance = new Vector2(1.5f, -1.5f);

            VerticalLayoutGroup vlg = boxGO.AddComponent<VerticalLayoutGroup>();
            vlg.childAlignment = TextAnchor.MiddleCenter;
            vlg.childControlWidth = true;
            vlg.childControlHeight = true;
            vlg.childForceExpandWidth = true;
            vlg.childForceExpandHeight = false;
            vlg.spacing = 1f;
            vlg.padding = new RectOffset(10, 10, 4, 4);

            LayoutElement boxLe = boxGO.AddComponent<LayoutElement>();
            boxLe.minWidth = 160f;
            boxLe.preferredWidth = 170f;
            boxLe.minHeight = 58f;
            boxLe.preferredHeight = 62f;

            // Child 1: Label
            GameObject lblGO = new GameObject("SafeDoseLabel");
            lblGO.transform.SetParent(boxGO.transform, false);
            TextMeshProUGUI lblTMP = lblGO.AddComponent<TextMeshProUGUI>();
            lblTMP.text = "SAFE DOSE";
            lblTMP.fontSize = 10f;
            lblTMP.alignment = TextAlignmentOptions.Center;
            lblTMP.color = new Color(0.43f, 0.9f, 0.72f, 1f); // Mint Green
            lblTMP.overflowMode = TextOverflowModes.Overflow;
            lblTMP.enableWordWrapping = false;

            // Child 2: Value
            GameObject valGO = new GameObject("SafeDoseOutputText");
            valGO.transform.SetParent(boxGO.transform, false);
            safeDoseTMP = valGO.AddComponent<TextMeshProUGUI>();
            safeDoseTMP.text = "16.4 <size=50%><color=#7BE4FF>mg</color></size>";
            safeDoseTMP.fontSize = 22f;
            safeDoseTMP.fontStyle = FontStyles.Bold;
            safeDoseTMP.alignment = TextAlignmentOptions.Center;
            safeDoseTMP.color = Color.white;
            safeDoseTMP.overflowMode = TextOverflowModes.Overflow;
            safeDoseTMP.enableWordWrapping = false;

            // Child 3: Badge
            GameObject badgeGO = new GameObject("SafeDoseBadge");
            badgeGO.transform.SetParent(boxGO.transform, false);
            TextMeshProUGUI badgeTMP = badgeGO.AddComponent<TextMeshProUGUI>();
            badgeTMP.text = "AUTOGRAD OPTIMAL";
            badgeTMP.fontSize = 8f;
            badgeTMP.alignment = TextAlignmentOptions.Center;
            badgeTMP.color = new Color(0.2f, 0.83f, 0.6f, 1f);
            badgeTMP.overflowMode = TextOverflowModes.Overflow;
            badgeTMP.enableWordWrapping = false;

            report += "[FIX 4] Created Dedicated Standalone Safe Dose Box in Hierarchy!\n";
            fixesApplied++;
        }

        // Apply strict rendering guarantees to Safe Dose
        if (safeDoseTMP != null)
        {
            ApplyTextVisibilityOverride(safeDoseTMP, "SafeDose");
            fixesApplied++;
        }

        // ---------------------------------------------------------------------
        // 5. Timer Box (Auto-Find OR Auto-Create Dedicated Clock Box)
        // ---------------------------------------------------------------------
        TextMeshProUGUI timerTMP = dashboard != null ? dashboard.timerText : null;
        if (timerTMP == null)
        {
            GameObject timerGO = FindGameObjectByNames(canvasRoot, TimerCandidates);
            if (timerGO != null) timerTMP = timerGO.GetComponent<TextMeshProUGUI>();
        }

        // If Timer Box does NOT exist, PROGRAMMATICALLY CONSTRUCT IT!
        if (timerTMP == null)
        {
            Transform parentT = topNavGO != null ? topNavGO.transform : canvasRoot;
            GameObject clockGO = new GameObject("SimTimerBox");
            Undo.RegisterCreatedObjectUndo(clockGO, "Create Dedicated Sim Timer Box");
            clockGO.transform.SetParent(parentT, false);

            RectTransform clockRt = clockGO.AddComponent<RectTransform>();
            clockRt.sizeDelta = new Vector2(170f, 46f);

            Image clockImg = clockGO.AddComponent<Image>();
            clockImg.color = new Color(0f, 0.12f, 0.25f, 0.85f); // Deep Cyan Tech Glass

            Outline outline = clockGO.AddComponent<Outline>();
            outline.effectColor = new Color(0f, 0.86f, 1f, 0.8f);
            outline.effectDistance = new Vector2(1.5f, -1.5f);

            HorizontalLayoutGroup hlg = clockGO.AddComponent<HorizontalLayoutGroup>();
            hlg.childAlignment = TextAnchor.MiddleCenter;
            hlg.childControlWidth = true;
            hlg.childControlHeight = true;
            hlg.childForceExpandWidth = false;
            hlg.childForceExpandHeight = false;
            hlg.spacing = 8f;
            hlg.padding = new RectOffset(10, 10, 4, 4);

            LayoutElement clockLe = clockGO.AddComponent<LayoutElement>();
            clockLe.minWidth = 160f;
            clockLe.preferredWidth = 170f;
            clockLe.minHeight = 44f;
            clockLe.preferredHeight = 46f;

            // Child 1: Label
            GameObject lblGO = new GameObject("TimerLabel");
            lblGO.transform.SetParent(clockGO.transform, false);
            TextMeshProUGUI lblTMP = lblGO.AddComponent<TextMeshProUGUI>();
            lblTMP.text = "SIM TIME";
            lblTMP.fontSize = 9f;
            lblTMP.alignment = TextAlignmentOptions.MidlineRight;
            lblTMP.color = new Color(0f, 0.86f, 1f, 0.8f);
            lblTMP.overflowMode = TextOverflowModes.Overflow;
            lblTMP.enableWordWrapping = false;

            // Child 2: Clock Text
            GameObject valGO = new GameObject("TimerText");
            valGO.transform.SetParent(clockGO.transform, false);
            timerTMP = valGO.AddComponent<TextMeshProUGUI>();
            timerTMP.text = "00:00:00.00";
            timerTMP.fontSize = 16f;
            timerTMP.fontStyle = FontStyles.Bold;
            timerTMP.alignment = TextAlignmentOptions.MidlineLeft;
            timerTMP.color = new Color(0f, 1f, 0.8f, 1f); // Neon Cyan/Mint
            timerTMP.overflowMode = TextOverflowModes.Overflow;
            timerTMP.enableWordWrapping = false;

            report += "[FIX 5] Created Dedicated Simulation Timer Box in Hierarchy!\n";
            fixesApplied++;
        }

        // Apply strict rendering guarantees to Timer
        if (timerTMP != null)
        {
            ApplyTextVisibilityOverride(timerTMP, "Timer");
            fixesApplied++;
        }

        // ---------------------------------------------------------------------
        // 6. Bind References to ChrysalisDashboard
        // ---------------------------------------------------------------------
        if (dashboard != null)
        {
            Undo.RecordObject(dashboard, "Assign Safe Dose and Timer references");
            if (timerTMP != null) dashboard.timerText = timerTMP;
            if (safeDoseTMP != null) dashboard.safeDoseOutputText = safeDoseTMP;
            EditorUtility.SetDirty(dashboard);
            if (dashboard.gameObject != null) EditorUtility.SetDirty(dashboard.gameObject);

            report += "\n[FIX 6] ChrysalisDashboard References Bound & Saved:\n" +
                      $"   -> timerText = {(timerTMP != null ? timerTMP.gameObject.name : "NULL")}\n" +
                      $"   -> safeDoseOutputText = {(safeDoseTMP != null ? safeDoseTMP.gameObject.name : "NULL")}\n";
            fixesApplied++;
        }

        // Mark scene dirty to persist in scene file
        UnityEditor.SceneManagement.EditorSceneManager.MarkAllScenesDirty();

        string summary = $"Chrysalis // Emergency UI Fix Completed ({fixesApplied} operations applied)\n" +
                         new string('=', 65) + "\n\n" + report +
                         "\nSave scene (Ctrl+S) and rebuild your player.";

        Debug.Log(summary);
        EditorUtility.DisplayDialog("Chrysalis // Emergency UI Fix", summary, "OK");
    }

    private static void ApplyTextVisibilityOverride(TextMeshProUGUI tmp, string label)
    {
        Undo.RecordObject(tmp, $"Text Visibility Override ({label})");

        tmp.overflowMode = TextOverflowModes.Overflow;
        tmp.enableWordWrapping = false;
        tmp.enableAutoSizing = false;

        if (tmp.fontSize < 16f) tmp.fontSize = 20f;

        Color c = tmp.color;
        c.a = 1f;
        tmp.color = c;

        tmp.gameObject.SetActive(true);
        tmp.enabled = true;

        CanvasRenderer cr = tmp.GetComponent<CanvasRenderer>();
        if (cr != null) cr.cull = false;

        RectTransform rt = tmp.rectTransform;
        if (rt != null)
        {
            Undo.RecordObject(rt, $"Expand RectTransform ({label})");
            Vector2 size = rt.sizeDelta;
            if (size.x < 140f) size.x = 180f;
            if (size.y < 30f) size.y = 38f;
            rt.sizeDelta = size;
            EditorUtility.SetDirty(rt);
        }

        LayoutElement le = tmp.GetComponent<LayoutElement>();
        if (le != null)
        {
            Undo.RecordObject(le, $"Configure LayoutElement ({label})");
            if (le.minWidth < 140f) le.minWidth = 150f;
            if (le.minHeight < 30f) le.minHeight = 36f;
            EditorUtility.SetDirty(le);
        }

        EditorUtility.SetDirty(tmp);
        EditorUtility.SetDirty(tmp.gameObject);
    }

    private static GameObject FindGameObjectByNames(Transform root, string[] names)
    {
        Transform[] all = root.GetComponentsInChildren<Transform>(true);
        foreach (string n in names)
        {
            string target = n.Trim().ToLowerInvariant();
            foreach (Transform t in all)
            {
                if (t.name.Trim().ToLowerInvariant() == target) return t.gameObject;
            }
        }
        foreach (string n in names)
        {
            string lower = n.Trim().ToLowerInvariant();
            foreach (Transform t in all)
            {
                if (t.name.ToLowerInvariant().Contains(lower)) return t.gameObject;
            }
        }
        return null;
    }
}
#endif
