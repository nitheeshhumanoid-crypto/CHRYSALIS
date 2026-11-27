// ============================================================================
// FixTopBarLayout.cs
// Place this file inside: Assets/Editor/FixTopBarLayout.cs
//
// Usage: Top Menu → Chrysalis → Fix Top Bar Layout
//
// Comprehensive 2D Canvas Top-Bar Constraints:
//   1. Top-Right "Recalibrate" Box: Rigid Top-Right anchor (1,1) & (-20,-20)
//   2. Top-Left Logo & Title: HorizontalLayoutGroup (MiddleLeft), Logo LayoutElement
//      (60x60), and Title TMP (24pt, MidlineLeft, Ellipsis)
//   3. Top-Right Timer & Controls: Rigid Top-Right anchor (1,1), HorizontalLayoutGroup
//      (MiddleRight, spacing=15), Timer LayoutElement (minWidth=150), Buttons (40x40)
//   4. Left/Right Spring Spacer: Invisible Image (Alpha 0) with LayoutElement
//      (flexibleWidth=1) between Left Logo and Right Timer groups
// ============================================================================

#if UNITY_EDITOR
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;
using TMPro;

public static class FixTopBarLayout
{
    // -------------------------------------------------------------------------
    // Candidate Name Dictionaries for Scene Traversal
    // -------------------------------------------------------------------------

    private static readonly string[] RecalibrateCandidates =
    {
        "RecalibrateBox",
        "RecalibratePanel",
        "RecalibrateContainer",
        "RecalibrateBtn",
        "RecalibrateButton",
        "Recalibrate",
        "ActiveStatusBox",
        "TopRightBox",
        "HeaderRight",
        "header-right",
        "RightControls",
        "ControlsBox",
        "StatusBox"
    };

    private static readonly string[] TopLeftContainerCandidates =
    {
        "HeaderLeft",
        "LogoTitleGroup",
        "TopLeftBox",
        "header-left",
        "LogoContainer",
        "TitleContainer",
        "BrandContainer",
        "TopLeft",
        "LogoGroup",
        "BrandGroup",
        "TitleGroup"
    };

    private static readonly string[] LogoImageCandidates =
    {
        "ChrysalisLogo",
        "Logo",
        "LogoImage",
        "chrysalis-logo-img",
        "BrandLogo",
        "AppLogo",
        "Icon",
        "LogoImg"
    };

    private static readonly string[] TitleTextCandidates =
    {
        "ChrysalisTitle",
        "TitleText",
        "AppTitle",
        "LogoText",
        "HeaderTitle",
        "BrandTitle",
        "ChrysalisLabel",
        "TitleLabel",
        "Title",
        "Chrysalis"
    };

    private static readonly string[] TopNavCandidates =
    {
        "TopNavBar",
        "TopNav",
        "TopBar",
        "Header",
        "clinical-topbar",
        "TopNavigation",
        "NavigationPanel",
        "HeaderPanel",
        "Navbar",
        "TopPanel"
    };

    private static readonly string[] TimerControlsCandidates =
    {
        "TimerControlsBox",
        "TimerControlsGroup",
        "TimerGroup",
        "TimerBox",
        "TopRightControls",
        "ControlsContainer",
        "TimerAndControls",
        "TimerPanel",
        "ControlsGroup"
    };

    private static readonly string[] TimerTextCandidates =
    {
        "TimerText",
        "Timer",
        "SimTimer",
        "SimulationTimer",
        "Clock",
        "chrysalis-sim-timer",
        "SimulationClock",
        "PerformanceClock"
    };

    private static readonly string[] StopPlayButtonCandidates =
    {
        "Stop",
        "StopBtn",
        "StopButton",
        "Pause",
        "PauseBtn",
        "PauseButton",
        "Play",
        "PlayBtn",
        "PlayButton",
        "btn-stop",
        "btn-pause"
    };

    // =========================================================================
    [MenuItem("Chrysalis/Fix Top Bar Layout")]
    // =========================================================================
    public static void ExecuteFix()
    {
        int fixCount = 0;
        string report = "";

        // ---------------------------------------------------------------------
        // 1. Fix Top-Right "Recalibrate" Box (Cut-Off Issue)
        // ---------------------------------------------------------------------
        GameObject recalibrateGO = FindByNames(RecalibrateCandidates);
        if (recalibrateGO != null)
        {
            RectTransform rt = recalibrateGO.GetComponent<RectTransform>();
            if (rt != null)
            {
                Undo.RecordObject(rt, "Fix Recalibrate Box Anchors");

                // Rigid Top-Right anchor & pivot
                rt.anchorMin = new Vector2(1f, 1f);
                rt.anchorMax = new Vector2(1f, 1f);
                rt.pivot = new Vector2(1f, 1f);

                // 20px margin inside the screen boundary
                rt.anchoredPosition = new Vector2(-20f, -20f);

                EditorUtility.SetDirty(rt);
                report += $"[1] Recalibrate Box Fixed: '{recalibrateGO.name}'\n" +
                          "    Anchors=(1,1), Pivot=(1,1), Pos=(-20,-20)\n\n";
                fixCount++;
            }
        }
        else
        {
            report += "[1] Recalibrate Box: Container not found by name.\n\n";
        }

        // ---------------------------------------------------------------------
        // 2. Fix Top-Left Logo & Title (Messy/Squished Text)
        // ---------------------------------------------------------------------
        GameObject topLeftGO = FindByNames(TopLeftContainerCandidates);
        if (topLeftGO != null)
        {
            Undo.RecordObject(topLeftGO, "Fix Top-Left Title Container");

            // Ensure HorizontalLayoutGroup with MiddleLeft alignment
            HorizontalLayoutGroup hlg = topLeftGO.GetComponent<HorizontalLayoutGroup>();
            if (hlg == null)
            {
                hlg = Undo.AddComponent<HorizontalLayoutGroup>(topLeftGO);
                report += $"    Added HorizontalLayoutGroup to '{topLeftGO.name}'\n";
            }
            hlg.childAlignment = TextAnchor.MiddleLeft;
            hlg.childControlWidth = true;
            hlg.childControlHeight = false;
            hlg.childForceExpandWidth = false;
            hlg.childForceExpandHeight = false;
            hlg.spacing = 10f;
            hlg.padding = new RectOffset(8, 8, 0, 0);
            EditorUtility.SetDirty(topLeftGO);

            // Fix Logo Image LayoutElement (minWidth = 60, minHeight = 60)
            GameObject logoGO = FindChildByNames(topLeftGO.transform, LogoImageCandidates);
            if (logoGO == null)
            {
                // Fallback: first Image under TopLeft
                Image img = topLeftGO.GetComponentInChildren<Image>();
                if (img != null) logoGO = img.gameObject;
            }

            if (logoGO != null)
            {
                Undo.RecordObject(logoGO, "Fix Logo LayoutElement");
                LayoutElement le = logoGO.GetComponent<LayoutElement>();
                if (le == null)
                {
                    le = Undo.AddComponent<LayoutElement>(logoGO);
                    report += $"    Added LayoutElement to '{logoGO.name}'\n";
                }
                le.minWidth = 60f;
                le.minHeight = 60f;
                le.preferredWidth = 60f;
                le.preferredHeight = 60f;
                EditorUtility.SetDirty(logoGO);
                report += $"[2a] Logo Image Fixed: '{logoGO.name}' (minWidth=60, minHeight=60)\n";
                fixCount++;
            }
            else
            {
                report += "[2a] Logo Image: Child not found under Top-Left container.\n";
            }

            // Fix "Chrysalis" TextMeshProUGUI
            GameObject titleGO = FindChildByNames(topLeftGO.transform, TitleTextCandidates);
            if (titleGO == null)
            {
                titleGO = FindByNames(TitleTextCandidates);
            }

            TextMeshProUGUI tmp = null;
            if (titleGO != null)
            {
                tmp = titleGO.GetComponent<TextMeshProUGUI>();
            }
            if (tmp == null && topLeftGO != null)
            {
                tmp = topLeftGO.GetComponentInChildren<TextMeshProUGUI>();
            }

            if (tmp != null)
            {
                Undo.RecordObject(tmp, "Fix Chrysalis Title TMP");
                tmp.enableAutoSizing = false;
                tmp.fontSize = 24f;
                tmp.alignment = TextAlignmentOptions.MidlineLeft;
                tmp.overflowMode = TextOverflowModes.Ellipsis;
                EditorUtility.SetDirty(tmp);
                report += $"[2b] Title Text Fixed: '{tmp.gameObject.name}' (24pt, MidlineLeft, Ellipsis)\n\n";
                fixCount++;
            }
            else
            {
                report += "[2b] Title Text: TextMeshProUGUI not found.\n\n";
            }
        }
        else
        {
            report += "[2] Top-Left Container: Not found by candidate names.\n\n";
        }

        // ---------------------------------------------------------------------
        // 3. Separate Top-Right Timer & Controls (Collision Fix)
        // ---------------------------------------------------------------------
        GameObject timerControlsGO = FindByNames(TimerControlsCandidates);
        GameObject topNavGO = FindByNames(TopNavCandidates);

        // If TimerControls container doesn't exist, create it under TopNav or Canvas
        if (timerControlsGO == null)
        {
            timerControlsGO = new GameObject("TimerControlsBox");
            Undo.RegisterCreatedObjectUndo(timerControlsGO, "Create TimerControlsBox");

            Transform parent = (topNavGO != null) ? topNavGO.transform : (recalibrateGO != null ? recalibrateGO.transform.parent : null);
            if (parent != null)
            {
                timerControlsGO.transform.SetParent(parent, false);
            }
            report += "    Created 'TimerControlsBox' container\n";
        }

        RectTransform timerControlsRT = timerControlsGO.GetComponent<RectTransform>();
        if (timerControlsRT == null)
        {
            timerControlsRT = timerControlsGO.AddComponent<RectTransform>();
        }

        Undo.RecordObject(timerControlsRT, "Anchor TimerControlsBox");
        timerControlsRT.anchorMin = new Vector2(1f, 1f);
        timerControlsRT.anchorMax = new Vector2(1f, 1f);
        timerControlsRT.pivot = new Vector2(1f, 1f);
        EditorUtility.SetDirty(timerControlsRT);

        // Apply HorizontalLayoutGroup (MiddleRight, spacing = 15)
        HorizontalLayoutGroup timerHlg = timerControlsGO.GetComponent<HorizontalLayoutGroup>();
        if (timerHlg == null)
        {
            timerHlg = Undo.AddComponent<HorizontalLayoutGroup>(timerControlsGO);
        }
        Undo.RecordObject(timerHlg, "Configure Timer HorizontalLayoutGroup");
        timerHlg.childAlignment = TextAnchor.MiddleRight;
        timerHlg.spacing = 15f;
        timerHlg.childControlWidth = true;
        timerHlg.childControlHeight = false;
        timerHlg.childForceExpandWidth = false;
        timerHlg.childForceExpandHeight = false;
        EditorUtility.SetDirty(timerHlg);
        report += $"[3a] Timer Controls Group Configured: '{timerControlsGO.name}' (MiddleRight, spacing=15)\n";
        fixCount++;

        // Find Timer Text (check ChrysalisDashboard reference first, then hierarchy)
        TextMeshProUGUI timerTMP = null;
#if UNITY_2023_1_OR_NEWER
        ChrysalisDashboard dashboard = Object.FindFirstObjectByType<ChrysalisDashboard>();
#else
        ChrysalisDashboard dashboard = Object.FindObjectOfType<ChrysalisDashboard>();
#endif
        if (dashboard != null && dashboard.timerText != null)
        {
            timerTMP = dashboard.timerText;
        }
        else
        {
            GameObject timerGO = FindChildByNames(timerControlsGO.transform, TimerTextCandidates);
            if (timerGO == null) timerGO = FindByNames(TimerTextCandidates);
            if (timerGO != null) timerTMP = timerGO.GetComponent<TextMeshProUGUI>();
        }

        if (timerTMP != null)
        {
            Undo.RecordObject(timerTMP.gameObject, "Fix Timer LayoutElement");
            LayoutElement le = timerTMP.GetComponent<LayoutElement>();
            if (le == null)
            {
                le = Undo.AddComponent<LayoutElement>(timerTMP.gameObject);
            }
            le.minWidth = 150f;
            le.preferredWidth = 150f;
            EditorUtility.SetDirty(timerTMP.gameObject);
            report += $"[3b] Timer Text LayoutElement: '{timerTMP.gameObject.name}' (minWidth=150)\n";
            fixCount++;
        }
        else
        {
            report += "[3b] Timer Text: TextMeshProUGUI not found.\n";
        }

        // Find and constrain Stop/Play buttons (minWidth = 40, minHeight = 40)
        List<GameObject> foundButtons = new List<GameObject>();
        foreach (string btnName in StopPlayButtonCandidates)
        {
            GameObject btn = FindChildByNames(timerControlsGO.transform, new[] { btnName });
            if (btn == null) btn = FindByNames(new[] { btnName });
            if (btn != null && !foundButtons.Contains(btn))
            {
                foundButtons.Add(btn);
            }
        }

        // Also check any Buttons already inside timerControlsGO
        Button[] childButtons = timerControlsGO.GetComponentsInChildren<Button>(true);
        foreach (Button b in childButtons)
        {
            if (!foundButtons.Contains(b.gameObject))
            {
                foundButtons.Add(b.gameObject);
            }
        }

        foreach (GameObject btnGO in foundButtons)
        {
            Undo.RecordObject(btnGO, "Fix Button LayoutElement");
            LayoutElement le = btnGO.GetComponent<LayoutElement>();
            if (le == null)
            {
                le = Undo.AddComponent<LayoutElement>(btnGO);
            }
            le.minWidth = 40f;
            le.minHeight = 40f;
            le.preferredWidth = 40f;
            le.preferredHeight = 40f;
            EditorUtility.SetDirty(btnGO);
            report += $"[3c] Control Button Fixed: '{btnGO.name}' (40x40)\n";
            fixCount++;
        }
        report += "\n";

        // ---------------------------------------------------------------------
        // 4. Insert Left/Right Spacer (Spring Separation)
        // ---------------------------------------------------------------------
        if (topNavGO != null)
        {
            Undo.RecordObject(topNavGO, "Configure Top Navigation Container");

            // Ensure Top Navigation uses HorizontalLayoutGroup
            HorizontalLayoutGroup navHlg = topNavGO.GetComponent<HorizontalLayoutGroup>();
            if (navHlg == null)
            {
                navHlg = Undo.AddComponent<HorizontalLayoutGroup>(topNavGO);
                report += $"    Added HorizontalLayoutGroup to TopNav '{topNavGO.name}'\n";
            }
            navHlg.childAlignment = TextAnchor.MiddleLeft;
            navHlg.childControlWidth = true;
            navHlg.childControlHeight = true;
            navHlg.childForceExpandWidth = false;
            navHlg.childForceExpandHeight = false;
            EditorUtility.SetDirty(topNavGO);

            // Find or create TopBarSpacer
            Transform existingSpacer = topNavGO.transform.Find("TopBarSpacer");
            GameObject spacerGO;
            if (existingSpacer != null)
            {
                spacerGO = existingSpacer.gameObject;
            }
            else
            {
                spacerGO = new GameObject("TopBarSpacer");
                Undo.RegisterCreatedObjectUndo(spacerGO, "Create TopBarSpacer");
                spacerGO.transform.SetParent(topNavGO.transform, false);
                report += "    Created 'TopBarSpacer' spring GameObject\n";
            }

            // Invisible Image (Alpha 0, raycastTarget = false)
            Image spacerImg = spacerGO.GetComponent<Image>();
            if (spacerImg == null)
            {
                spacerImg = Undo.AddComponent<Image>(spacerGO);
            }
            Undo.RecordObject(spacerImg, "Configure Spacer Image");
            spacerImg.color = new Color(1f, 1f, 1f, 0f);
            spacerImg.raycastTarget = false;
            EditorUtility.SetDirty(spacerImg);

            // LayoutElement with flexibleWidth = 1
            LayoutElement spacerLE = spacerGO.GetComponent<LayoutElement>();
            if (spacerLE == null)
            {
                spacerLE = Undo.AddComponent<LayoutElement>(spacerGO);
            }
            Undo.RecordObject(spacerLE, "Configure Spacer LayoutElement");
            spacerLE.flexibleWidth = 1f;
            spacerLE.minWidth = 0f;
            spacerLE.preferredWidth = 0f;
            spacerLE.flexibleHeight = 0f;
            EditorUtility.SetDirty(spacerLE);

            // Position spacer between Left Logo group and Right Timer group
            int targetIndex = 1;
            if (topLeftGO != null && topLeftGO.transform.parent == topNavGO.transform)
            {
                targetIndex = topLeftGO.transform.GetSiblingIndex() + 1;
            }
            else if (timerControlsGO != null && timerControlsGO.transform.parent == topNavGO.transform)
            {
                targetIndex = Mathf.Max(0, timerControlsGO.transform.GetSiblingIndex());
            }

            spacerGO.transform.SetSiblingIndex(targetIndex);
            report += $"[4] Spring Spacer Configured: '{spacerGO.name}'\n" +
                      $"    flexibleWidth=1, Alpha=0, SiblingIndex={targetIndex}\n\n";
            fixCount++;
        }
        else
        {
            report += "[4] Top Navigation Container: Main container not found.\n\n";
        }

        // ---------------------------------------------------------------------
        // Final Notification & Scene Persistence
        // ---------------------------------------------------------------------
        string summaryHeader = $"Chrysalis // Top Bar Layout Fix — {fixCount} item(s) updated\n" +
                              new string('─', 60) + "\n\n";

        if (fixCount > 0)
        {
            UnityEditor.SceneManagement.EditorSceneManager.MarkAllScenesDirty();
        }

        Debug.Log(summaryHeader + report);
        EditorUtility.DisplayDialog(
            "Chrysalis // Fix Top Bar Layout",
            summaryHeader + report +
            (fixCount > 0 ? "Save the active scene (Ctrl+S) to persist layout changes." : "No matching layout components found."),
            "OK"
        );
    }

    // =========================================================================
    // Hierarchy Search Utilities (Exact match prioritized, fallback to substring)
    // =========================================================================

    private static GameObject FindByNames(string[] candidates)
    {
#if UNITY_2022_2_OR_NEWER
        GameObject[] all = Object.FindObjectsByType<GameObject>(FindObjectsSortMode.None);
#else
        GameObject[] all = Object.FindObjectsOfType<GameObject>();
#endif
        // 1. Exact match check
        foreach (string candidate in candidates)
        {
            string target = candidate.Trim().ToLowerInvariant();
            foreach (GameObject go in all)
            {
                if (go.name.Trim().ToLowerInvariant() == target)
                    return go;
            }
        }

        // 2. Substring match check
        foreach (string candidate in candidates)
        {
            string lower = candidate.Trim().ToLowerInvariant();
            foreach (GameObject go in all)
            {
                if (go.name.ToLowerInvariant().Contains(lower))
                    return go;
            }
        }
        return null;
    }

    private static GameObject FindChildByNames(Transform parent, string[] candidates)
    {
        Transform[] children = parent.GetComponentsInChildren<Transform>(true);

        // 1. Exact match
        foreach (string candidate in candidates)
        {
            string target = candidate.Trim().ToLowerInvariant();
            foreach (Transform child in children)
            {
                if (child == parent) continue;
                if (child.name.Trim().ToLowerInvariant() == target)
                    return child.gameObject;
            }
        }

        // 2. Substring match
        foreach (string candidate in candidates)
        {
            string lower = candidate.Trim().ToLowerInvariant();
            foreach (Transform child in children)
            {
                if (child == parent) continue;
                if (child.name.ToLowerInvariant().Contains(lower))
                    return child.gameObject;
            }
        }
        return null;
    }
}
#endif
